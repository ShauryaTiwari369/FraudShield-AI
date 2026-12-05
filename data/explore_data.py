import pandas as pd


# Load dataset
data = pd.read_csv("data/transactions.csv")


# Show first 5 rows
print("FIRST 5 ROWS")
print(data.head())


print("\n")


# Show dataset shape
print("DATASET SHAPE")
print(data.shape)


print("\n")


# Show column names
print("COLUMN NAMES")
print(data.columns)


print("\n")


# Show basic statistics
print("STATISTICS")
print(data.describe())


print("\n")


# Check fraud counts
print("FRAUD DISTRIBUTION")
print(data["fraud"].value_counts())