import pandas as pd
import lightgbm as lgb
import pickle
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np
import matplotlib.pyplot as plt

# Load dataset
data = pd.read_csv("battery_data.csv")

# Features
X = data[['cycle', 'voltage', 'temperature', 'capacity', 'soh']]

# Target
y = data['rul']

# Train test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model with regularization to reduce overfitting
model = lgb.LGBMRegressor(
    n_estimators=100,
    max_depth=4,
    num_leaves=15,
    learning_rate=0.05,
    min_child_samples=40,
    subsample=0.65,
    colsample_bytree=0.65,
    reg_alpha=1.0,
    reg_lambda=3.0,
    random_state=42
)

# Train
model.fit(X_train, y_train)

# Predictions
y_train_pred = model.predict(X_train)
y_test_pred  = model.predict(X_test)

# ── Evaluation metrics ────────────────────────────────────────────────────────
train_mae  = mean_absolute_error(y_train, y_train_pred)
test_mae   = mean_absolute_error(y_test,  y_test_pred)

train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
test_rmse  = np.sqrt(mean_squared_error(y_test,  y_test_pred))

train_r2   = r2_score(y_train, y_train_pred) * 100   # as percentage
test_r2    = r2_score(y_test,  y_test_pred)  * 100

print("=" * 45)
print("        Battery RUL Model Performance")
print("=" * 45)
print(f"{'Metric':<18} {'Train':>10} {'Test':>10}")
print("-" * 45)
print(f"{'MAE':<18} {train_mae:>10.4f} {test_mae:>10.4f}")
print(f"{'RMSE':<18} {train_rmse:>10.4f} {test_rmse:>10.4f}")
print(f"{'R² Score (%)':<18} {train_r2:>10.2f} {test_r2:>10.2f}")
print("=" * 45)


# ── Visualization ─────────────────────────────────────────────────────────────
fig, ax1 = plt.subplots(figsize=(7, 6))
fig.patch.set_facecolor('#0f1117')
ax1.set_facecolor('#1a1d27')

COLORS = {
    'train':   '#4fc3f7',
    'test':    '#81c784',
    'text':    '#e0e0e0',
    'grid':    '#2a2d3a',
}

# ── R² bar chart ──────────────────────────────────────────────────────────────
bars = ax1.bar(
    ['Train R²', 'Test R²'],
    [train_r2, test_r2],
    color=[COLORS['train'], COLORS['test']],
    width=0.45,
    zorder=3,
    edgecolor='white',
    linewidth=0.6
)

# Annotate bar values
for bar, val in zip(bars, [train_r2, test_r2]):
    ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.25,
             f'{val:.2f}%', ha='center', va='bottom',
             fontsize=12, fontweight='bold', color=COLORS['text'])

ax1.set_ylim(80, 97)
ax1.set_ylabel('R² Score (%)', color=COLORS['text'], fontsize=11)
ax1.set_title('Train vs Test R² Score',
              color=COLORS['text'], fontsize=13, fontweight='bold', pad=12)
ax1.tick_params(colors=COLORS['text'])
ax1.spines[:].set_color(COLORS['grid'])
ax1.yaxis.grid(True, color=COLORS['grid'], linewidth=0.7, zorder=0)
ax1.set_axisbelow(True)


plt.tight_layout()
plt.savefig('models/rul_model_evaluation.png', dpi=150,
            bbox_inches='tight', facecolor=fig.get_facecolor())
plt.show()
print("\nPlot saved → models/rul_model_evaluation.png")

# ── Save model ────────────────────────────────────────────────────────────────
pickle.dump(model, open("models/rul_model.pkl", "wb"))
print("Model saved → models/rul_model.pkl")