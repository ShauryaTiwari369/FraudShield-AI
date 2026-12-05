import joblib
import pandas as pd

from sklearn.model_selection import train_test_split

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report
)


# ---------------------------------------
# 1. Load dataset
# ---------------------------------------

data = pd.read_csv(
    "data/transactions.csv"
)


# ---------------------------------------
# 2. Separate features and target
# ---------------------------------------

X = data[
    [
        "amount",
        "normal_amount",
        "hour",
        "new_device",
        "velocity"
    ]
]


y = data["fraud"]


# ---------------------------------------
# 3. Split data
# ---------------------------------------

X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.2,

    random_state=42,

    stratify=y

)


print("Training data:")

print(X_train.shape)


print("\nTesting data:")

print(X_test.shape)


# ---------------------------------------
# 4. Create model
# ---------------------------------------

model = RandomForestClassifier(

    n_estimators=100,

    random_state=42

)


# ---------------------------------------
# 5. Train model
# ---------------------------------------

model.fit(

    X_train,

    y_train

)


print("\nModel training completed!")


# ---------------------------------------
# 6. Make predictions
# ---------------------------------------

y_pred = model.predict(X_test)


# ---------------------------------------
# 7. Accuracy
# ---------------------------------------

accuracy = accuracy_score(

    y_test,

    y_pred

)


print("\nAccuracy:")

print(accuracy)


# ---------------------------------------
# 8. Classification report
# ---------------------------------------

print("\nClassification Report:")

print(

    classification_report(

        y_test,

        y_pred

    )

)

# ---------------------------------------
# 9. Save trained model
# ---------------------------------------

joblib.dump(

    model,

    "fraud_model.pkl"

)


print("\nModel saved successfully!")