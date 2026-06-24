# 🔋 VOLTIQ – EV Battery Intelligence Platform

> Predicting Battery Life, Estimating Value, and Enabling Smarter EV Battery Management.

## 📖 Overview

VOLTIQ is an AI-powered EV Battery Intelligence Platform developed to predict the **Remaining Useful Life (RUL)** and estimate the **resale value** of Electric Vehicle (EV) batteries. The system leverages a LightGBM machine learning model to analyze battery health parameters and provide accurate predictions that support battery maintenance, replacement, and valuation decisions.

The platform features a user-friendly web interface built with Flask, HTML, and CSS, allowing users to monitor battery health, generate predictions, compare battery performance, and access historical records.

---

## ✨ Features

- 🔋 Remaining Useful Life (RUL) Prediction
- 💰 Battery Resale Value Estimation
- 📊 Battery Health Analysis
- 📈 Performance Monitoring Dashboard
- 👤 User Registration and Login System
- 📜 Prediction History Tracking
- ⚖️ Battery Comparison Tool
- 📄 PDF Report Generation
- 🗄️ SQLite Database Integration

---

## 🧠 Machine Learning Model

### Algorithm
- LightGBM Regressor

### Input Parameters
- Cycle Count
- Voltage (V)
- Temperature (°C)
- Capacity (Ah)
- State of Health (SOH)

### Outputs
- Remaining Useful Life (RUL)
- Battery Health Status
- Estimated Resale Value

### Model Performance

| Metric | Value |
|----------|---------|
| Train R² Score | 95.24% |
| Test R² Score | 93.20% |
| MAE | 7.56 |
| RMSE | 11.02 |

---

## 🏗️ Technology Stack

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login

### Machine Learning
- LightGBM
- Scikit-Learn
- Pandas
- NumPy

### Frontend
- HTML
- CSS

### Database
- SQLite

### Reporting
- ReportLab

---

## 📂 Project Structure

```text
VOLTIQ/
│
├── app.py
├── train_model.py
├── battery_data.csv
├── requirements.txt
├── README.md
│
├── models/
│   ├── rul_model.pkl
│   └── rul_model_evaluation.png
│
├── templates/
│   ├── landing.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── history.html
│   └── compare.html
│
├── static/
│   ├── css/
│   └── images/
│
└── instance/
```

---

## 🚀 Installation

### Clone the Repository

```bash
git clone https://github.com/ASWIN404/VOLTIQ-EV-Battery-Intelligence.git
cd VOLTIQ-EV-Battery-Intelligence
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Train the Model

```bash
python train_model.py
```

### Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

---

## 🎯 Project Objectives

- Predict EV battery Remaining Useful Life (RUL).
- Estimate battery resale value based on health and lifespan.
- Provide battery health insights through an interactive dashboard.
- Maintain prediction history for future analysis.
- Support data-driven battery maintenance and replacement decisions.

---

## 🔮 Future Enhancements

- Real-Time Battery Monitoring
- IoT Device Integration
- Advanced Battery Fault Detection
- Deep Learning-Based RUL Prediction
- Mobile Application Support
- Cloud Deployment
- Fleet Battery Management System

---


## 👨‍💻 Author

### ASWIN404

---


### Repository Description

AI-powered EV Battery Intelligence Platform for Remaining Useful Life (RUL) prediction, battery health analysis, and resale value estimation using LightGBM, Flask, HTML, CSS, and SQLite.
