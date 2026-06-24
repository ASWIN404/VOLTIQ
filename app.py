from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
import pickle, numpy as np, io
from flask import send_file
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "voltiq-secret-2024")
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///voltiq.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

model = pickle.load(open("models/rul_model.pkl", "rb"))

# ── Models ────────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    predictions = db.relationship('Prediction', backref='user', lazy=True)

class Prediction(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    battery_name= db.Column(db.String(100), default='My Battery')
    cycle       = db.Column(db.Float)
    voltage     = db.Column(db.Float)
    temperature = db.Column(db.Float)
    capacity    = db.Column(db.Float)
    input_soh   = db.Column(db.Float)
    soh         = db.Column(db.Float)
    rul         = db.Column(db.Float)
    price       = db.Column(db.Float)
    alert       = db.Column(db.String(200))
    temp_warning= db.Column(db.String(200))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ── Prediction Logic ──────────────────────────────────────────────────────────

def run_prediction(cycle, voltage, temperature, capacity, input_soh):
    errors = []
    if not (0 <= cycle <= 5000):   errors.append("Cycle count must be between 0 and 5000.")
    if not (2.5 <= voltage <= 4.5): errors.append("Voltage must be between 2.5V and 4.5V.")
    if not (-20 <= temperature <= 80): errors.append("Temperature must be between -20°C and 80°C.")
    if not (0.5 <= capacity <= 5.0): errors.append("Capacity must be between 0.5Ah and 5.0Ah.")
    if not (0 <= input_soh <= 100): errors.append("SOH must be between 0% and 100%.")
    if errors:
        return None, errors

    cycle_loss    = cycle * 0.015
    temp_loss     = 5 if temperature > 40 else (2 if temperature > 35 else 0)
    capacity_loss = (2.0 - capacity) * 10
    soh = max(0, min(100, input_soh - cycle_loss - temp_loss - capacity_loss))

    data = np.array([[cycle, voltage, temperature, capacity, soh]])
    rul  = float(model.predict(data)[0]) * 10 * (soh / 100)
    rul  = min(rul, 1500)

    base_price   = 90000
    health_factor = soh / 100
    rul_factor    = rul / 300
    price = max(15000, base_price * (0.7 * health_factor + 0.3 * rul_factor))

    alert        = "Battery Health Normal" if soh > 80 else ("Moderate Degradation Detected" if soh > 60 else "Battery Replacement Recommended")
    temp_warning = "⚠ Critical Temperature! Battery overheating." if temperature >= 45 else ("⚡ High Temperature Warning." if temperature >= 35 else "✅ Temperature Normal.")
    price_change = base_price - price
    rul_trend    = [round(rul * f, 2) for f in [1.3, 1.2, 1.15, 1.1, 1.05, 1.0]]

    return {
        'soh': round(soh, 2), 'rul': round(rul, 2),
        'price': round(price, 2), 'price_change': round(price_change, 2),
        'alert': alert, 'temp_warning': temp_warning,
        'temperature': temperature, 'rul_trend': rul_trend
    }, []

# ── Landing Page ─────────────────────────────────────────────────────────────

@app.route('/landing')
@app.route('/')
def landing():
    return render_template('landing.html')

# ── Auth Routes ───────────────────────────────────────────────────────────────

@app.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'error')
            return render_template('register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register.html')
        user = User(username=username, email=email,
                    password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Welcome to VOLTIQ!', 'success')
        return redirect(url_for('home'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('home'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('login'))

# ── Main Routes ───────────────────────────────────────────────────────────────

@app.route('/home')
@login_required
def home():
    return render_template('home.html')

@app.route('/instructions')
def instructions():
    return render_template('instructions.html')

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    try:
        cycle       = float(request.form['cycle'])
        voltage     = float(request.form['voltage'])
        temperature = float(request.form['temperature'])
        capacity    = float(request.form['capacity'])
        input_soh   = float(request.form['soh'])
        battery_name= request.form.get('battery_name', 'My Battery').strip() or 'My Battery'
    except (ValueError, KeyError):
        flash('Please fill all fields with valid numbers.', 'error')
        return redirect(url_for('home'))

    result, errors = run_prediction(cycle, voltage, temperature, capacity, input_soh)
    if errors:
        for e in errors:
            flash(e, 'error')
        return redirect(url_for('home'))

    pred = Prediction(
        user_id=current_user.id, battery_name=battery_name,
        cycle=cycle, voltage=voltage, temperature=temperature,
        capacity=capacity, input_soh=input_soh,
        soh=result['soh'], rul=result['rul'], price=result['price'],
        alert=result['alert'], temp_warning=result['temp_warning']
    )
    db.session.add(pred)
    db.session.commit()
    session['last_pred_id'] = pred.id

    return render_template('dashboard.html', **result, battery_name=battery_name, pred_id=pred.id)

# ── History Route ─────────────────────────────────────────────────────────────

@app.route('/history')
@login_required
def history():
    preds = Prediction.query.filter_by(user_id=current_user.id)\
                            .order_by(Prediction.created_at.desc()).all()
    return render_template('history.html', predictions=preds)

@app.route('/history/<int:pred_id>')
@login_required
def history_detail(pred_id):
    pred = Prediction.query.filter_by(id=pred_id, user_id=current_user.id).first_or_404()
    result, _ = run_prediction(pred.cycle, pred.voltage, pred.temperature, pred.capacity, pred.input_soh)
    return render_template('dashboard.html', **result,
                           battery_name=pred.battery_name, pred_id=pred.id)

@app.route('/history/delete/<int:pred_id>', methods=['POST'])
@login_required
def delete_prediction(pred_id):
    pred = Prediction.query.filter_by(id=pred_id, user_id=current_user.id).first_or_404()
    db.session.delete(pred)
    db.session.commit()
    flash('Prediction deleted.', 'success')
    return redirect(url_for('history'))

# ── API Route ─────────────────────────────────────────────────────────────────

@app.route('/api/predict', methods=['POST'])
def api_predict():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'JSON body required'}), 400
    try:
        cycle       = float(data['cycle'])
        voltage     = float(data['voltage'])
        temperature = float(data['temperature'])
        capacity    = float(data['capacity'])
        input_soh   = float(data['soh'])
    except (KeyError, ValueError) as e:
        return jsonify({'error': f'Missing or invalid field: {e}'}), 400

    result, errors = run_prediction(cycle, voltage, temperature, capacity, input_soh)
    if errors:
        return jsonify({'errors': errors}), 422
    return jsonify(result)

# ── PDF Report ────────────────────────────────────────────────────────────────

@app.route('/report/<int:pred_id>')
@login_required
def download_report(pred_id):
    pred = Prediction.query.filter_by(id=pred_id, user_id=current_user.id).first_or_404()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story  = []

    title_style = ParagraphStyle('title', parent=styles['Title'],
                                 fontSize=22, textColor=colors.HexColor('#00c6ff'),
                                 spaceAfter=6)
    sub_style   = ParagraphStyle('sub', parent=styles['Normal'],
                                 fontSize=11, textColor=colors.HexColor('#94a3b8'),
                                 spaceAfter=20)
    head_style  = ParagraphStyle('head', parent=styles['Heading2'],
                                 fontSize=13, textColor=colors.HexColor('#22c55e'),
                                 spaceBefore=16, spaceAfter=8)

    story.append(Paragraph("⚡ VOLTIQ Battery Report", title_style))
    story.append(Paragraph(f"Battery: {pred.battery_name}  |  Generated: {pred.created_at.strftime('%d %b %Y, %H:%M')}", sub_style))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("Input Parameters", head_style))
    input_data = [
        ["Parameter", "Value"],
        ["Cycle Count",   f"{pred.cycle:.0f}"],
        ["Cell Voltage",  f"{pred.voltage:.2f} V"],
        ["Temperature",   f"{pred.temperature:.1f} °C"],
        ["Capacity",      f"{pred.capacity:.2f} Ah"],
        ["Initial SOH",   f"{pred.input_soh:.1f} %"],
    ]
    t = Table(input_data, colWidths=[8*cm, 8*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0a1628')),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.HexColor('#00c6ff')),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 11),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#0d1421'), colors.HexColor('#111827')]),
        ('TEXTCOLOR',  (0,1), (-1,-1), colors.HexColor('#e2e8f0')),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#1e3a6e')),
        ('ROWPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t)

    story.append(Paragraph("Prediction Results", head_style))
    soh_color = '#22c55e' if pred.soh > 80 else ('#facc15' if pred.soh > 60 else '#ef4444')
    result_data = [
        ["Metric", "Value", "Status"],
        ["State of Health", f"{pred.soh:.2f} %",
         "Good" if pred.soh > 80 else ("Moderate" if pred.soh > 60 else "Critical")],
        ["Remaining Useful Life", f"{pred.rul:.0f} cycles", "—"],
        ["Estimated Resale Value", f"₹ {pred.price:,.0f}", "—"],
        ["Health Alert", pred.alert, "—"],
        ["Temperature Status", pred.temp_warning, "—"],
    ]
    t2 = Table(result_data, colWidths=[6*cm, 6*cm, 4*cm])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0a1628')),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.HexColor('#00c6ff')),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 10),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#0d1421'), colors.HexColor('#111827')]),
        ('TEXTCOLOR',  (0,1), (-1,-1), colors.HexColor('#e2e8f0')),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#1e3a6e')),
        ('ROWPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t2)

    story.append(Spacer(1, 0.8*cm))
    story.append(Paragraph(
        "This report was generated by VOLTIQ AI Battery Intelligence System. "
        "Results are based on ML predictions and should be used as guidance only.",
        ParagraphStyle('footer', parent=styles['Normal'],
                       fontSize=9, textColor=colors.HexColor('#64748b'))
    ))

    doc.build(story)
    buf.seek(0)
    fname = f"voltiq_report_{pred.battery_name.replace(' ','_')}_{pred.id}.pdf"
    return send_file(buf, as_attachment=True, download_name=fname, mimetype='application/pdf')

# ── Compare Route ─────────────────────────────────────────────────────────────

@app.route('/compare')
@login_required
def compare():
    preds = Prediction.query.filter_by(user_id=current_user.id)\
                            .order_by(Prediction.created_at.desc()).all()
    return render_template('compare.html', predictions=preds)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=8000)