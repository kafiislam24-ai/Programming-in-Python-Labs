import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OrdinalEncoder, OneHotEncoder

# Start from the cleaned data of Problem 1 (NOT from the Problem 3 output:
# that file was scaled on the whole dataset, which would leak test information)
try:
    df = pd.read_csv("student_spending_cleaned.csv")
except FileNotFoundError:
    df = pd.read_csv("student_spending_Dataset.csv").drop(columns=["Unnamed: 0"])

# ------------------------------------------------------------------
# Step 1a: Row-wise feature engineering
# ------------------------------------------------------------------
# These features use only the values of their own row, so creating them
# before the split cannot leak information between train and test.
monthly_cols = ["housing", "food", "transportation", "books_supplies",
                "entertainment", "personal_care", "technology",
                "health_wellness", "miscellaneous"]
df["total_monthly_expenses"] = df[monthly_cols].sum(axis=1)
df["aid_to_tuition_ratio"] = df["financial_aid"] / df["tuition"]

# ------------------------------------------------------------------
# Define target and features (target leakage check)
# ------------------------------------------------------------------
# Target: total_monthly_expenses (what we would want to predict).
# The 9 expense columns add up to the target, so keeping them as features
# would hand the answer to the model. They are removed from X.
# For the same reason expense_to_income_ratio and discretionary_share
# (Problem 3) are not created here.
TARGET = "total_monthly_expenses"
X = df.drop(columns=[TARGET] + monthly_cols)
y = df[TARGET]
print("Features:", X.columns.tolist())
print("Target  :", TARGET, "\n")

# ------------------------------------------------------------------
# Step 2: Train / test split (BEFORE any fitting)
# ------------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print("Train:", X_train.shape, " Test:", X_test.shape)
assert set(X_train.index).isdisjoint(X_test.index), "train/test rows overlap"

# ------------------------------------------------------------------
# Step 1b: Preprocessing pipeline
# ------------------------------------------------------------------
numeric_cols = ["age", "monthly_income", "financial_aid", "tuition",
                "aid_to_tuition_ratio"]
ordinal_cols = ["year_in_school"]
nominal_cols = ["gender", "major", "preferred_payment_method"]
assert set(numeric_cols + ordinal_cols + nominal_cols) == set(X.columns)

year_order = ["Freshman", "Sophomore", "Junior", "Senior"]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), numeric_cols),
        ("ord", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OrdinalEncoder(categories=[year_order])),
        ]), ordinal_cols),
        ("nom", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(drop="first", handle_unknown="ignore",
                                      sparse_output=False)),
        ]), nominal_cols),
    ],
    verbose_feature_names_out=False,
).set_output(transform="pandas")

# ------------------------------------------------------------------
# Step 3: No leakage. fit on TRAIN only, transform both
# ------------------------------------------------------------------
X_train_p = preprocessor.fit_transform(X_train)   # learns medians, means, std, categories
X_test_p = preprocessor.transform(X_test)         # only applies what was learned

print("\nProcessed shapes:", X_train_p.shape, X_test_p.shape)
print("Columns:", X_train_p.columns.tolist(), "\n")

# Leakage checks
scaler = preprocessor.named_transformers_["num"].named_steps["scaler"]
assert np.allclose(scaler.mean_, X_train[numeric_cols].mean()), "scaler not fitted on train only"
print("Scaler mean was learned from train only: OK")
print("income mean -> train:", round(X_train["monthly_income"].mean(), 2),
      "| test:", round(X_test["monthly_income"].mean(), 2),
      "| full data:", round(X["monthly_income"].mean(), 2), "\n")

print("Scaled numeric features (mean / std):")
print(pd.DataFrame({
    "train_mean": X_train_p[numeric_cols].mean(),
    "train_std": X_train_p[numeric_cols].std(ddof=0),
    "test_mean": X_test_p[numeric_cols].mean(),
    "test_std": X_test_p[numeric_cols].std(ddof=0),
}).round(3))
print("(train is exactly 0 / 1, test is only close to it, which is expected)\n")

assert X_train_p.isnull().sum().sum() == 0 and X_test_p.isnull().sum().sum() == 0

# ------------------------------------------------------------------
# Step 4: Export
# ------------------------------------------------------------------
train_out = X_train_p.join(y_train)
test_out = X_test_p.join(y_test)
train_out.to_csv("train_preprocessed.csv", index=False)
test_out.to_csv("test_preprocessed.csv", index=False)
joblib.dump(preprocessor, "preprocessor.joblib")   # reuse on new data later

print("Saved: train_preprocessed.csv", train_out.shape,
      "| test_preprocessed.csv", test_out.shape, "| preprocessor.joblib")