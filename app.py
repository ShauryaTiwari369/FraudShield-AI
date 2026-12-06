import json
import os
import socket
import sqlite3
import threading
import time
import webbrowser
from datetime import datetime, timedelta

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split


app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "fraud_model.pkl")
DATA_PATH = os.path.join(BASE_DIR, "data", "transactions.csv")
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "fraudshield.db"))

model = joblib.load(MODEL_PATH)
_DATASET_CACHE = None
_MODEL_METRICS_CACHE = None


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyzed_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                normal_amount REAL NOT NULL,
                hour INTEGER NOT NULL,
                new_device INTEGER NOT NULL,
                velocity INTEGER NOT NULL,
                prediction INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                fraud_probability REAL NOT NULL,
                reasons TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


init_db()


def load_dataset():
    global _DATASET_CACHE
    if _DATASET_CACHE is None:
        df = pd.read_csv(DATA_PATH)
        features = df[["amount", "normal_amount", "hour", "new_device", "velocity"]]
        probs = model.predict_proba(features)[:, 1] * 100
        df = df.copy()
        df["fraud_probability"] = probs.round(2)
        df["risk_level"] = df["fraud_probability"].apply(classify_risk)
        _DATASET_CACHE = df
    return _DATASET_CACHE


def classify_risk(fraud_probability_pct):
    """Map a fraud probability percentage (0-100) to a risk level."""
    if fraud_probability_pct <= 30:
        return "LOW"
    if fraud_probability_pct <= 60:
        return "MEDIUM"
    if fraud_probability_pct <= 80:
        return "HIGH"
    return "CRITICAL"


def get_status_meta(prediction, fraud_probability):
    if prediction == 1:
        return "Potential Fraud Detected", "fraud"
    if fraud_probability > 30:
        return "Suspicious Transaction – Further Review Recommended", "suspicious"
    return "Legitimate Transaction", "legitimate"


def run_prediction(amount, normal_amount, hour, new_device, velocity):
    """Validate inputs, run ML model, persist result, and return structured output."""
    if amount < 0 or normal_amount < 0:
        raise ValueError("Transaction amounts cannot be negative.")
    if not (0 <= hour <= 23):
        raise ValueError("Transaction hour must be between 0 and 23.")
    if velocity < 0:
        raise ValueError("Recent transactions count cannot be negative.")

    input_data = pd.DataFrame({
        "amount": [amount],
        "normal_amount": [normal_amount],
        "hour": [hour],
        "new_device": [new_device],
        "velocity": [velocity],
    })

    prediction = int(model.predict(input_data)[0])
    probabilities = model.predict_proba(input_data)
    fraud_probability = round(float(probabilities[0][1]) * 100, 2)
    risk_level = classify_risk(fraud_probability)
    status_label, status_tone = get_status_meta(prediction, fraud_probability)

    reasons = []
    if normal_amount <= 0 or (amount / normal_amount > 5):
        reasons.append("Transaction amount is much higher than normal")
    if hour <= 5:
        reasons.append("Transaction occurs at an unusual hour")
    if new_device == 1:
        reasons.append("New device detected")
    if velocity >= 7:
        reasons.append("High transaction velocity detected")
    if not reasons:
        reasons.append("No major suspicious signals detected")

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO analyzed_transactions
            (amount, normal_amount, hour, new_device, velocity, prediction, risk_level, fraud_probability, reasons, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                amount,
                normal_amount,
                hour,
                new_device,
                velocity,
                prediction,
                risk_level,
                fraud_probability,
                json.dumps(reasons),
                created_at,
            ),
        )
        tx_id = cursor.lastrowid

    return {
        "id": tx_id,
        "amount": amount,
        "normal_amount": normal_amount,
        "hour": hour,
        "new_device": new_device,
        "velocity": velocity,
        "prediction": prediction,
        "risk_level": risk_level,
        "fraud_probability": fraud_probability,
        "status_label": status_label,
        "status_tone": status_tone,
        "reasons": reasons,
        "created_at": created_at,
    }


def get_live_transactions(limit=None, days=None):
    query = "SELECT * FROM analyzed_transactions"
    params = []
    if days is not None:
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        query += " WHERE created_at >= ?"
        params.append(cutoff)
    query += " ORDER BY id DESC"
    if limit is not None:
        query += " LIMIT ?"
        params.append(limit)

    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()

    results = []
    for row in rows:
        item = dict(row)
        item["reasons"] = json.loads(item["reasons"])
        label, tone = get_status_meta(item["prediction"], item["fraud_probability"])
        item["status_label"] = label
        item["status_tone"] = tone
        results.append(item)
    return results


def compute_analytics_payload(date_range="all"):
    """Build real analytics from dataset + live analyzed transactions."""
    days_map = {"7d": 7, "30d": 30, "90d": 90}
    days = days_map.get(date_range)
    live = get_live_transactions(days=days)
    include_dataset = date_range == "all"

    df = load_dataset() if include_dataset else pd.DataFrame(
        columns=["amount", "normal_amount", "hour", "new_device", "velocity", "fraud", "fraud_probability", "risk_level"]
    )

    live_fraud = sum(1 for tx in live if tx["prediction"] == 1)
    live_legit = sum(1 for tx in live if tx["prediction"] == 0)

    if include_dataset:
        ds_fraud = int((df["fraud"] == 1).sum())
        ds_legit = int((df["fraud"] == 0).sum())
        ds_low = int((df["risk_level"] == "LOW").sum())
        ds_med = int((df["risk_level"] == "MEDIUM").sum())
        ds_high = int((df["risk_level"] == "HIGH").sum())
        ds_crit = int((df["risk_level"] == "CRITICAL").sum())
    else:
        ds_fraud = ds_legit = ds_low = ds_med = ds_high = ds_crit = 0

    fraud_cases = ds_fraud + live_fraud
    normal_cases = ds_legit + live_legit
    total_cases = fraud_cases + normal_cases
    fraud_rate = round((fraud_cases / total_cases) * 100, 2) if total_cases > 0 else 0.0

    low_risk = ds_low + sum(1 for tx in live if tx["risk_level"] == "LOW")
    medium_risk = ds_med + sum(1 for tx in live if tx["risk_level"] == "MEDIUM")
    high_risk = ds_high + sum(1 for tx in live if tx["risk_level"] == "HIGH")
    critical_risk = ds_crit + sum(1 for tx in live if tx["risk_level"] == "CRITICAL")
    high_total = high_risk + critical_risk

    # Hourly activity (0-23) from combined sources
    hourly_total = [0] * 24
    hourly_fraud = [0] * 24
    hourly_legit = [0] * 24
    if include_dataset:
        for h, grp in df.groupby("hour"):
            idx = int(h)
            total_h = len(grp)
            fraud_h = int((grp["fraud"] == 1).sum())
            hourly_total[idx] += total_h
            hourly_fraud[idx] += fraud_h
            hourly_legit[idx] += (total_h - fraud_h)
    for tx in live:
        idx = int(tx["hour"])
        if 0 <= idx <= 23:
            hourly_total[idx] += 1
            if tx["prediction"] == 1:
                hourly_fraud[idx] += 1
            else:
                hourly_legit[idx] += 1

    # Amount brackets analysis
    brackets = [
        ("₹0–1K", 0, 1000),
        ("₹1K–10K", 1000, 10000),
        ("₹10K–30K", 10000, 30000),
        ("₹30K–60K", 30000, 60000),
        ("₹60K+", 60000, float("inf")),
    ]
    bracket_labels = [b[0] for b in brackets]
    bracket_legit = [0] * len(brackets)
    bracket_fraud = [0] * len(brackets)

    if include_dataset:
        for idx, (_, low_b, high_b) in enumerate(brackets):
            sub = df[(df["amount"] >= low_b) & (df["amount"] < high_b)]
            bracket_legit[idx] += int((sub["fraud"] == 0).sum())
            bracket_fraud[idx] += int((sub["fraud"] == 1).sum())

    for tx in live:
        amt = tx["amount"]
        for idx, (_, low_b, high_b) in enumerate(brackets):
            if low_b <= amt < high_b:
                if tx["prediction"] == 1:
                    bracket_fraud[idx] += 1
                else:
                    bracket_legit[idx] += 1
                break

    return {
        "date_range": date_range,
        "include_dataset": include_dataset,
        "live_count": len(live),
        "total_cases": total_cases,
        "normal_cases": normal_cases,
        "fraud_cases": fraud_cases,
        "fraud_rate": fraud_rate,
        "low_risk": low_risk,
        "medium_risk": medium_risk,
        "high_risk": high_risk,
        "critical_risk": critical_risk,
        "high_total": high_total,
        "hourly_labels": [f"{h:02d}:00" for h in range(24)],
        "hourly_total": hourly_total,
        "hourly_fraud": hourly_fraud,
        "hourly_legit": hourly_legit,
        "bracket_labels": bracket_labels,
        "bracket_legit": bracket_legit,
        "bracket_fraud": bracket_fraud,
    }


def compute_model_performance():
    global _MODEL_METRICS_CACHE
    if _MODEL_METRICS_CACHE is not None:
        return _MODEL_METRICS_CACHE

    df = pd.read_csv(DATA_PATH)
    feature_cols = ["amount", "normal_amount", "hour", "new_device", "velocity"]
    X = df[feature_cols]
    y = df["fraud"]

    _, X_test, _, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred)

    feature_labels = {
        "amount": "Transaction Amount",
        "normal_amount": "Customer Normal Amount",
        "hour": "Transaction Hour",
        "new_device": "New Device Flag",
        "velocity": "Transaction Velocity",
    }
    importances = []
    if hasattr(model, "feature_importances_"):
        for col, imp in zip(feature_cols, model.feature_importances_):
            importances.append({
                "key": col,
                "label": feature_labels.get(col, col),
                "importance": round(float(imp) * 100, 2),
            })
        importances.sort(key=lambda item: item["importance"], reverse=True)

    _MODEL_METRICS_CACHE = {
        "model_type": type(model).__name__,
        "n_estimators": getattr(model, "n_estimators", None),
        "test_samples": int(len(y_test)),
        "total_samples": int(len(df)),
        "accuracy": round(float(accuracy_score(y_test, y_pred)) * 100, 2),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)) * 100, 2),
        "recall": round(float(recall_score(y_test, y_pred, zero_division=0)) * 100, 2),
        "f1": round(float(f1_score(y_test, y_pred, zero_division=0)) * 100, 2),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)) * 100, 2),
        "cm": {
            "tn": int(cm[0][0]),
            "fp": int(cm[0][1]),
            "fn": int(cm[1][0]),
            "tp": int(cm[1][1]),
        },
        "feature_importances": importances,
    }
    return _MODEL_METRICS_CACHE


@app.context_processor
def inject_globals():
    live = get_live_transactions(limit=5)
    alerts = [tx for tx in live if tx["risk_level"] in ("HIGH", "CRITICAL") or tx["prediction"] == 1]
    return {
        "current_date": datetime.now().strftime("%b %d, %Y"),
        "recent_alerts": alerts,
        "alert_count": len(alerts),
    }


@app.route("/")
def home():
    date_range = request.args.get("range", "all")
    if date_range not in ("7d", "30d", "90d", "all"):
        date_range = "all"
    stats = compute_analytics_payload(date_range)
    monitoring_tx = get_live_transactions()
    return render_template(
        "index.html",
        active_page="overview",
        page_title="Overview",
        date_range=date_range,
        stats=stats,
        monitoring_tx=monitoring_tx,
    )


@app.route("/detect")
def detect():
    return render_template(
        "detect.html",
        active_page="detect",
        page_title="Transaction Detection",
    )


@app.route("/predict", methods=["POST"])
def predict():
    try:
        amount = float(request.form["amount"])
        normal_amount = float(request.form["normal_amount"])
        hour = int(request.form["hour"])
        new_device = 1 if request.form["new_device"] == "Yes" else 0
        velocity = int(request.form["recent_transactions"])
        result = run_prediction(amount, normal_amount, hour, new_device, velocity)
    except (KeyError, ValueError) as exc:
        return render_template(
            "detect.html",
            active_page="detect",
            page_title="Transaction Detection",
            error_message=str(exc),
        ), 400

    return render_template(
        "result.html",
        active_page="detect",
        page_title="Detection Result",
        **result,
    )


@app.route("/api/predict", methods=["POST"])
def api_predict():
    data = request.get_json(silent=True) or request.form
    try:
        amount = float(data["amount"])
        normal_amount = float(data["normal_amount"])
        hour = int(data["hour"])
        raw_device = str(data.get("new_device", "No"))
        new_device = 1 if raw_device in ("Yes", "1", "true", "True") else 0
        velocity = int(data["recent_transactions"])
        result = run_prediction(amount, normal_amount, hour, new_device, velocity)
        return jsonify({"ok": True, "result": result})
    except (KeyError, ValueError, TypeError) as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.route("/history")
def history():
    transactions = get_live_transactions()
    return render_template(
        "history.html",
        active_page="history",
        page_title="Transaction History",
        transactions=transactions,
    )


@app.route("/api/history")
def api_history():
    return jsonify({"transactions": get_live_transactions()})


@app.route("/api/history/clear", methods=["POST"])
def api_history_clear():
    with get_db() as conn:
        conn.execute("DELETE FROM analyzed_transactions")
    return jsonify({"ok": True})


@app.route("/dashboard")
@app.route("/analytics")
def dashboard():
    date_range = request.args.get("range", "all")
    if date_range not in ("7d", "30d", "90d", "all"):
        date_range = "all"
    stats = compute_analytics_payload(date_range)
    return render_template(
        "dashboard.html",
        active_page="analytics",
        page_title="Fraud Analytics",
        **stats,
    )


@app.route("/api/analytics")
def api_analytics():
    date_range = request.args.get("range", "all")
    if date_range not in ("7d", "30d", "90d", "all"):
        date_range = "all"
    return jsonify(compute_analytics_payload(date_range))


@app.route("/risk-analysis")
def risk_analysis():
    stats = compute_analytics_payload("all")
    metrics = compute_model_performance()
    live = get_live_transactions()
    high_risk_live = [tx for tx in live if tx["risk_level"] in ("HIGH", "CRITICAL")]
    medium_risk_live = [tx for tx in live if tx["risk_level"] == "MEDIUM"]
    low_risk_live = [tx for tx in live if tx["risk_level"] == "LOW"]
    recent_activity = live[:8]

    return render_template(
        "risk_analysis.html",
        active_page="risk",
        page_title="Risk Monitoring",
        stats=stats,
        feature_importances=metrics["feature_importances"],
        high_risk_live=high_risk_live,
        medium_risk_live=medium_risk_live,
        low_risk_live=low_risk_live,
        recent_activity=recent_activity,
    )


@app.route("/model-performance")
def model_performance():
    metrics = compute_model_performance()
    return render_template(
        "model_performance.html",
        active_page="model",
        page_title="Model Performance",
        metrics=metrics,
    )


@app.route("/settings")
def settings():
    metrics = compute_model_performance()
    return render_template(
        "settings.html",
        active_page="settings",
        page_title="Settings",
        metrics=metrics,
    )


@app.route("/help")
def help_page():
    return render_template(
        "help.html",
        active_page="help",
        page_title="Help & Support",
    )


def is_port_open(host, port):
    """Return True if a TCP service is already listening on host:port."""
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def open_browser_when_ready(host="127.0.0.1", port=5000):
    """Wait until the Flask server is accepting connections, then open the browser."""
    for _ in range(30):
        if is_port_open(host, port):
            webbrowser.open(f"http://{host}:{port}")
            return
        time.sleep(0.5)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    if is_port_open("127.0.0.1", port):
        webbrowser.open(f"http://127.0.0.1:{port}")
    else:
        threading.Thread(target=open_browser_when_ready, args=("127.0.0.1", port), daemon=True).start()
        app.run(host="0.0.0.0", port=port, debug=True, use_reloader=False)
