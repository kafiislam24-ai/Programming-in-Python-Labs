import pandas as pd

df = pd.read_csv("student_spending_cleaned.csv")

nominal_cols = ["gender", "major", "preferred_payment_method"]  # no order
ordinal_cols = ["year_in_school"]                               # has an order
print("Nominal:", nominal_cols)
print("Ordinal:", ordinal_cols)


year_order = {"Freshman": 1, "Sophomore": 2, "Junior": 3, "Senior": 4}
df["year_in_school"] = df["year_in_school"].map(year_order)


df = pd.get_dummies(df, columns=nominal_cols, dtype=int)


expense_cols = ["housing", "food", "transportation", "books_supplies",
                "entertainment", "personal_care", "technology",
                "health_wellness", "miscellaneous"]
num_cols = ["age", "monthly_income", "financial_aid", "tuition"] + expense_cols

X = df[num_cols]
minmax = (X - X.min()) / (X.max() - X.min())      # range 0 to 1
standard = (X - X.mean()) / X.std(ddof=0)         # mean 0, std 1


df["total_expenses"] = df[expense_cols].sum(axis=1)
df["expense_to_income_ratio"] = df["total_expenses"] / df["monthly_income"]

prepared = df.join(minmax.add_suffix("_minmax")).join(standard.add_suffix("_std"))
prepared.to_csv("student_spending_prepared.csv", index=False)

print(prepared.shape)
print(prepared[["monthly_income", "monthly_income_minmax", "monthly_income_std"]].head())
print(prepared[["total_expenses", "expense_to_income_ratio"]].describe())
print("Expenses higher than income:", (df["expense_to_income_ratio"] > 1).sum())