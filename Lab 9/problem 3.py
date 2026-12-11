import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler

# Use the file saved by Problem 1 (falls back to the raw file if it is missing)
try:
    df = pd.read_csv("student_spending_cleaned.csv")
except FileNotFoundError:
    df = pd.read_csv("student_spending_Dataset.csv").drop(columns=["Unnamed: 0"])

# ------------------------------------------------------------------
# Step 1: Identify nominal and ordinal attributes
# ------------------------------------------------------------------
nominal_cols = ["gender", "major", "preferred_payment_method"]   # no natural order
ordinal_cols = ["year_in_school"]                                # Freshman < ... < Senior

print("=== Step 1: Attribute types ===")
for c in nominal_cols:
    print(f"Nominal : {c:26s} {sorted(df[c].unique())}")
for c in ordinal_cols:
    print(f"Ordinal : {c:26s} Freshman < Sophomore < Junior < Senior")
print()

# ------------------------------------------------------------------
# Step 4 (done first, because scaling should include the new features):
# Create meaningful features
# ------------------------------------------------------------------
monthly_cols = ["housing", "food", "transportation", "books_supplies",
                "entertainment", "personal_care", "technology",
                "health_wellness", "miscellaneous"]

# total of all monthly expenses (tuition is not monthly, so it is left out)
df["total_monthly_expenses"] = df[monthly_cols].sum(axis=1)

# how much of the income is spent (a value above 1 means spending exceeds income)
df["expense_to_income_ratio"] = df["total_monthly_expenses"] / df["monthly_income"]

# how much of the tuition is covered by financial aid
df["aid_to_tuition_ratio"] = df["financial_aid"] / df["tuition"]

# share of spending that is non-essential
discretionary = ["entertainment", "personal_care", "technology", "miscellaneous"]
df["discretionary_share"] = df[discretionary].sum(axis=1) / df["total_monthly_expenses"]

new_features = ["total_monthly_expenses", "expense_to_income_ratio",
                "aid_to_tuition_ratio", "discretionary_share"]
print("=== Step 4: New features ===")
print(df[new_features].describe().T[["mean", "min", "max"]].round(3), "\n")

# ------------------------------------------------------------------
# Step 2: Categorical encoding
# ------------------------------------------------------------------
# Ordinal -> integer codes that follow the real order
# (sklearn's default OrdinalEncoder sorts alphabetically, which would give
#  Freshman, Junior, Senior, Sophomore, i.e. the wrong order)
year_order = {"Freshman": 1, "Sophomore": 2, "Junior": 3, "Senior": 4}
df["year_in_school_encoded"] = df["year_in_school"].map(year_order)

# Nominal -> one-hot encoding (drop_first avoids the dummy variable trap)
df = pd.get_dummies(df, columns=nominal_cols, drop_first=True, dtype=int)

df = df.drop(columns=["year_in_school"])
dummy_cols = [c for c in df.columns
              if c.startswith(tuple(n + "_" for n in nominal_cols))]
print("=== Step 2: Encoding ===")
print("Ordinal:", df["year_in_school_encoded"].value_counts().sort_index().to_dict())
print("One-hot columns:", dummy_cols, "\n")

# ------------------------------------------------------------------
# Step 3: Min-Max scaling and standardization
# ------------------------------------------------------------------
# Scale only continuous numeric features. One-hot columns are already 0/1
# and the ordinal code is a small integer scale, so they are left as they are.
scale_cols = ["age", "monthly_income", "financial_aid", "tuition"] \
             + monthly_cols + new_features

minmax = MinMaxScaler()
standard = StandardScaler()

df_minmax = pd.DataFrame(minmax.fit_transform(df[scale_cols]),
                         columns=[c + "_minmax" for c in scale_cols],
                         index=df.index)
df_std = pd.DataFrame(standard.fit_transform(df[scale_cols]),
                      columns=[c + "_std" for c in scale_cols],
                      index=df.index)

print("=== Step 3: Scaling check ===")
check = pd.DataFrame({
    "orig_min": df[scale_cols].min(),
    "orig_max": df[scale_cols].max(),
    "minmax_min": df_minmax.min().values,
    "minmax_max": df_minmax.max().values,
    "std_mean": df_std.mean().values,
    "std_std": df_std.std(ddof=0).values,
}, index=scale_cols).round(3)
print(check.to_string(), "\n")

# ------------------------------------------------------------------
# Final prepared dataset
# ------------------------------------------------------------------
prepared = pd.concat([df, df_minmax, df_std], axis=1)
print("Prepared dataset shape:", prepared.shape)
print(prepared.head(3).T.head(30))
prepared.to_csv("student_spending_prepared.csv", index=False)
print("Saved to student_spending_prepared.csv")