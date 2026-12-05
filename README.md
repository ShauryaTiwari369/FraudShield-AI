# FraudShield AI – AI Fraud Detection System

A modern fintech cybersecurity dashboard built with **Flask**, **scikit-learn**, and **Chart.js** for real-time financial fraud detection, risk monitoring, and analytics.

## Features

- **Overview Dashboard**: 4 KPI cards (Total, Fraudulent, Legitimate, High-Risk), interactive hourly trend charts, category comparison bar chart, and live transaction monitoring table.
- **Transaction Detection**: Validated transaction analysis form (`₹` currency formatting, tooltips, presets) with real-time ML prediction, fraud probability, risk tier (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), and behavioral indicators.
- **Transaction History**: SQLite-backed live history with search, prediction/risk/date filters, sorting, pagination, and detail modals.
- **Fraud Analytics**: Interactive trend and amount-bracket analysis with `Last 7 Days`, `Last 30 Days`, `Last 90 Days`, and `All Time` filters.
- **Risk Monitoring**: High, Medium, and Low risk tier views, model feature importances, and recent fraud activity.
- **Model Performance**: Real evaluation metrics (Accuracy, Precision, Recall, F1 Score, ROC-AUC) and Confusion Matrix on the 20% stratified test split.
- **Light & Dark Mode**: Persistent theme toggle and customizable analyst profile settings.

## Tech Stack

- **Backend**: Python, Flask, SQLite, scikit-learn, pandas, joblib
- **Frontend**: HTML5, CSS3, Vanilla JS, Chart.js, Lucide Icons

## Run Locally

```bash
python -m venv venv
# Windows:
.\venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

## Deployment Note

GitHub Pages only serves static websites. To host the live Flask + ML backend from your GitHub repository, connect this repo to a Python host such as **Render**, **Railway**, or **PythonAnywhere** (a `Procfile` and `requirements.txt` are included).
