import pandas as pd
import numpy as np

DATA_PATH = "student_spending_Dataset.csv"

df = pd.read_csv(DATA_PATH)
print("Shape:", df.shape)
print(df.head(), "\n")

num_cols = df.select_dtypes(include="number").columns.tolist()
cat_cols = df.select_dtypes(exclude="number").columns.tolist()

# ------------------------------------------------------------------
# Task 1: Missing values
# ------------------------------------------------------------------
print("=== Task 1: Missing values ===")
print(df.isnull().sum())
print("Total missing:", df.isnull().sum().sum())

# Blank strings / whitespace-only cells also count as "missing"
for c in cat_cols:
    blanks = df[c].astype(str).str.strip().eq("").sum()
    if blanks:
        df[c] = df[c].replace(r"^\s*$", np.nan, regex=True)

# Handling strategy (does nothing here because nothing is missing,
# but this is the general fix): numeric -> median, categorical -> mode
for c in num_cols:
    if df[c].isnull().any():
        df[c] = df[c].fillna(df[c].median())
for c in cat_cols:
    if df[c].isnull().any():
        df[c] = df[c].fillna(df[c].mode()[0])
print("Missing after handling:", df.isnull().sum().sum(), "\n")

# ------------------------------------------------------------------
# Task 2: Duplicates
# ------------------------------------------------------------------
print("=== Task 2: Duplicates ===")
# 'Unnamed: 0' is just the old row index. It makes every row look unique,
# so drop it BEFORE checking for duplicates.
if "Unnamed: 0" in df.columns:
    df = df.drop(columns=["Unnamed: 0"])

dups = df.duplicated().sum()
print("Duplicate rows:", dups)
df = df.drop_duplicates().reset_index(drop=True)
print("Shape after removing duplicates:", df.shape, "\n")

# ------------------------------------------------------------------
# Task 3: Standardize column names and categorical values
# ------------------------------------------------------------------
print("=== Task 3: Standardize names and categories ===")
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(r"[\s\-]+", "_", regex=True)
)
print("Columns:", df.columns.tolist())

cat_cols = df.select_dtypes(exclude="number").columns.tolist()
for c in cat_cols:
    # trim and collapse extra spaces (casing is kept, so 'Non-binary' stays as is)
    df[c] = df[c].str.strip().str.replace(r"\s+", " ", regex=True)
    # check for the same label written in different cases
    same = df[c].nunique() == df[c].str.lower().nunique()
    print(f"{c}: {df[c].nunique()} unique, consistent casing = {same}")
    print("   ", df[c].value_counts().to_dict())
print()

# ------------------------------------------------------------------
# Task 4: Data types
# ------------------------------------------------------------------
print("=== Task 4: Data types ===")
print("Before:\n", df.dtypes, "\n")

num_cols = [c for c in df.columns if c not in cat_cols]
for c in num_cols:
    converted = pd.to_numeric(df[c], errors="coerce")
    if converted.isnull().sum() > df[c].isnull().sum():
        print(f"WARNING: {c} has non-numeric entries")
    df[c] = converted

# repeated text labels -> category (less memory, correct type)
for c in cat_cols:
    df[c] = df[c].astype("category")

print("After:\n", df.dtypes, "\n")

# ------------------------------------------------------------------
# Task 5: Invalid values
# ------------------------------------------------------------------
print("=== Task 5: Invalid values ===")
print(df[num_cols].describe().T[["min", "max", "mean"]], "\n")

# (a) negative values in money columns
money_cols = [c for c in num_cols if c != "age"]
print("Negative values:", int((df[money_cols] < 0).sum().sum()))

# (b) age outside a sensible student range
print("Age outside 16-60:", int((~df["age"].between(16, 60)).sum()))

# (c) zero values that might be errors
zeros = (df[num_cols] == 0).sum()
print("Zero values:", zeros[zeros > 0].to_dict())
print(df[df["financial_aid"] == 0], "\n")

# (d) outliers with the IQR rule
for c in num_cols:
    q1, q3 = df[c].quantile([0.25, 0.75])
    iqr = q3 - q1
    n = ((df[c] < q1 - 1.5 * iqr) | (df[c] > q3 + 1.5 * iqr)).sum()
    print(f"IQR outliers in {c}: {n}")

# (e) logical consistency
monthly_cols = ["housing", "food", "transportation", "books_supplies",
                "entertainment", "personal_care", "technology",
                "health_wellness", "miscellaneous"]
df["monthly_expenses"] = df[monthly_cols].sum(axis=1)
print("\nFinancial aid > tuition:", int((df["financial_aid"] > df["tuition"]).sum()))
print("Monthly expenses > monthly income:",
      int((df["monthly_expenses"] > df["monthly_income"]).sum()))
print("Monthly expenses > income + aid:",
      int((df["monthly_expenses"] > df["monthly_income"] + df["financial_aid"]).sum()))
df = df.drop(columns="monthly_expenses")

# ------------------------------------------------------------------
# Save the cleaned data for the next problems
# ------------------------------------------------------------------
df.to_csv("student_spending_cleaned.csv", index=False)
print("\nCleaned shape:", df.shape, "-> saved to student_spending_cleaned.csv")