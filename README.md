# FraudShield AI – AI Fraud Detection & Risk Analytics Platform

**FraudShield AI** is a full-stack financial fraud detection and risk monitoring SaaS dashboard built with **Flask**, **scikit-learn**, **SQLite**, and **Chart.js**. It evaluates financial transactions in real time using a trained Random Forest classifier and presents behavioral risk signals, analytics, and model evaluation metrics in a clean fintech interface.

- **Live App**: https://fraudshield-ai-a15k.onrender.com/
- **Repository**: https://github.com/ShauryaTiwari369/FraudShield-AI

---

## Key Features

- **Overview Dashboard (`/`)**:
  - 4 KPI cards with tabular numerals: **Total Transactions**, **Fraudulent Transactions**, **Legitimate Transactions**, and **High-Risk Transactions**.
  - Interactive **Transaction Trend** line/area chart (Total, Legitimate, and Fraudulent activity by hour) and **Fraud Category Comparison** horizontal bar chart.
  - Date-range filtering (`Last 7 days`, `Last 30 days`, `Last 90 days`, `All time`).
  - Live **Transaction Monitoring** table with quick filters, search, date filter, sorting, pagination, and detail modals.
- **Transaction Detection (`/detect`)**:
  - Validated two-column analysis form with Rupee (`₹`) currency formatting, field tooltips, sample presets, and loading state.
  - Real-time ML classification (`Legitimate Transaction`, `Suspicious Transaction – Further Review Recommended`, or `Potential Fraud Detected`) with fraud probability, risk tier, and behavioral indicators.
- **Transaction History (`/history`)**:
  - SQLite-backed persistence (`fraudshield.db`) for every analyzed transaction with search, prediction/risk/date filters, sorting, pagination, and a detail inspection modal.
- **Fraud Analytics (`/analytics`, `/dashboard`)**:
  - Hourly activity & fraud trend charts, category comparisons, and transaction amount bracket analysis (`₹0–1K` through `₹60K+`).
- **Risk Monitoring (`/risk-analysis`)**:
  - Risk-tier summary cards, risk distribution chart, model feature importances, tabbed High/Medium/Low live transaction lists, and recent fraud activity.
- **Model Performance (`/model-performance`)**:
  - Live evaluation metrics computed on the 20% stratified test split of `data/transactions.csv`: **Accuracy**, **Precision**, **Recall**, **F1 Score**, **ROC-AUC**, **Confusion Matrix**, and feature importances.
- **Settings & UX (`/settings`, `/help`)**:
  - Light & Dark Mode toggle, collapsible sidebar, notification bell for high-risk alerts, global search, and customizable analyst profile preferences.

---

## Machine Learning Pipeline

- **Dataset (`data/transactions.csv`)**: 5,000 transactions generated via `data/generate_data.py` with 5 input features:
  1. `amount` – Transaction amount (`₹`)
  2. `normal_amount` – Customer's baseline normal transaction amount (`₹`)
  3. `hour` – Transaction hour (`0–23`)
  4. `new_device` – Whether a new device was used (`0` = No, `1` = Yes)
  5. `velocity` – Recent transaction count
- **Model (`fraud_model.pkl`)**: `RandomForestClassifier(n_estimators=100, random_state=42)` trained in `templates/train_model.py` using an 80/20 stratified train-test split.
- **Risk Tier Mapping**:
  - `LOW`: 0% – 30% fraud probability
  - `MEDIUM`: 31% – 60% fraud probability
  - `HIGH`: 61% – 80% fraud probability
  - `CRITICAL`: 81% – 100% fraud probability

---

## Project Structure

```text
FraudShield-AI/
├── app.py                     # Flask backend, ML inference, SQLite storage & API routes
├── fraud_model.pkl            # Trained RandomForestClassifier model
├── requirements.txt           # Python dependencies
├── Procfile                   # Gunicorn production start command
├── render.yaml                # Render Blueprint configuration
├── Start_FraudShield_AI.bat   # One-click Windows launcher
├── data/
│   ├── generate_data.py       # Synthetic transaction dataset generator
│   ├── explore_data.py        # Dataset summary script
│   ├── visualize_data.py      # Dataset bar plot script
│   └── transactions.csv       # Reference dataset (5,000 transactions)
├── static/
│   ├── css/style.css          # Light/Dark fintech design system
│   └── js/app.js              # Theme, sidebar, search, modals & toast utilities
└── templates/
    ├── base.html              # Shared sidebar, topbar & layout shell
    ├── index.html             # Overview dashboard & monitoring table
    ├── detect.html            # Transaction detection interface
    ├── result.html            # Server-rendered prediction result view
    ├── history.html           # Searchable transaction history
    ├── dashboard.html         # Fraud analytics charts
    ├── risk_analysis.html     # Risk monitoring & tier lists
    ├── model_performance.html # Model evaluation metrics & confusion matrix
    ├── settings.html          # Workspace & profile preferences
    ├── help.html              # Field guide & risk thresholds
    └── train_model.py         # Model training script
```

---

## API & Page Routes

| Route | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Overview dashboard with KPIs, charts, and monitoring table |
| `/detect` | `GET` | Transaction detection form and live result panel |
| `/predict` | `POST` | Form submission endpoint returning `result.html` |
| `/api/predict` | `POST` | JSON prediction endpoint (validates inputs & saves to SQLite) |
| `/history` | `GET` | Transaction history table |
| `/api/history` | `GET` | JSON list of analyzed transactions |
| `/api/history/clear` | `POST` | Clears live analyzed transactions from SQLite |
| `/analytics`, `/dashboard` | `GET` | Interactive fraud analytics view |
| `/api/analytics` | `GET` | JSON analytics payload supporting `range` (`7d`, `30d`, `90d`, `all`) |
| `/risk-analysis` | `GET` | Risk monitoring and tier breakdown |
| `/model-performance` | `GET` | ML evaluation metrics and confusion matrix |
| `/settings` | `GET` | Theme, notification, and profile settings |
| `/help` | `GET` | Field descriptions and risk threshold documentation |

---

## Run Locally

```bash
git clone https://github.com/ShauryaTiwari369/FraudShield-AI.git
cd FraudShield-AI

python -m venv venv
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
python app.py
```

On Windows, you can also double-click `Start_FraudShield_AI.bat` to start the server and open `http://127.0.0.1:5000` automatically.

---

## Production Deployment (Render)

The repository includes `render.yaml` and `Procfile` for Render deployment:

- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`
- **Environment Variables**: `PORT` (provided automatically by Render) and optional `DB_PATH` for SQLite storage location.
