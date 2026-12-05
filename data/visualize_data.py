import pandas as pd
import matplotlib.pyplot as plt


# Load dataset
data = pd.read_csv("data/transactions.csv")


# Count fraud and normal transactions
fraud_counts = data["fraud"].value_counts()


# Create chart
fraud_counts.plot(
    kind="bar"
)


# Add title
plt.title("Fraud vs Normal Transactions")


# Add labels
plt.xlabel("Transaction Type")

plt.ylabel("Number of Transactions")


# Show chart
plt.show()