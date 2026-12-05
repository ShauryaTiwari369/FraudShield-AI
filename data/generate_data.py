import pandas as pd
import numpy as np


# Make the random data reproducible
np.random.seed(42)


# Number of transactions
number_of_transactions = 5000


# -----------------------------------------
# Generate transaction amounts
# -----------------------------------------

amount = np.random.randint(
    100,
    100000,
    number_of_transactions
)


# -----------------------------------------
# Generate customer's normal amount
# -----------------------------------------

normal_amount = np.random.randint(
    500,
    10000,
    number_of_transactions
)


# -----------------------------------------
# Generate transaction hour
# -----------------------------------------

hour = np.random.randint(
    0,
    24,
    number_of_transactions
)


# -----------------------------------------
# Generate new device
# 0 = known device
# 1 = new device
# -----------------------------------------

new_device = np.random.choice(
    [0, 1],
    number_of_transactions,
    p=[0.8, 0.2]
)


# -----------------------------------------
# Generate transaction velocity
# -----------------------------------------

velocity = np.random.randint(
    1,
    11,
    number_of_transactions
)


# -----------------------------------------
# Create fraud labels
# -----------------------------------------

fraud = []


for i in range(number_of_transactions):

    risk_points = 0


    # Very large transaction
    if amount[i] / normal_amount[i] > 5:

        risk_points += 1


    # Unusual transaction time
    if hour[i] <= 5:

        risk_points += 1


    # New device
    if new_device[i] == 1:

        risk_points += 1


    # High transaction velocity
    if velocity[i] >= 7:

        risk_points += 1


    # Decide fraud
    if risk_points >= 2:

        fraud.append(1)

    else:

        fraud.append(0)


# -----------------------------------------
# Create DataFrame
# -----------------------------------------

data = pd.DataFrame({

    "amount": amount,

    "normal_amount": normal_amount,

    "hour": hour,

    "new_device": new_device,

    "velocity": velocity,

    "fraud": fraud

})


# -----------------------------------------
# Save dataset
# -----------------------------------------

data.to_csv(
    "data/transactions.csv",
    index=False
)


print("Dataset created successfully!")

print()

print("Number of transactions:")

print(len(data))

print()

print("First 10 transactions:")

print(data.head(10))

print()

print("Fraud distribution:")

print(data["fraud"].value_counts())