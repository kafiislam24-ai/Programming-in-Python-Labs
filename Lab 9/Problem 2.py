import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Use the file saved by Problem 1 (falls back to the raw file if it is missing)
try:
    df = pd.read_csv("student_spending_cleaned.csv")
except FileNotFoundError:
    df = pd.read_csv("student_spending_Dataset.csv").drop(columns=["Unnamed: 0"])

# ------------------------------------------------------------------
# Step 1: Select numerical attributes
# ------------------------------------------------------------------
monthly_cols = ["housing", "food", "transportation", "books_supplies",
                "entertainment", "personal_care", "technology",
                "health_wellness", "miscellaneous"]
df["total_monthly_expenses"] = df[monthly_cols].sum(axis=1)

attributes = ["monthly_income", "tuition", "food", "entertainment",
              "total_monthly_expenses"]
print("Selected attributes:", attributes, "\n")

# ------------------------------------------------------------------
# Step 2: Identify outliers using the IQR method
# ------------------------------------------------------------------
def iqr_bounds(series):
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1, q3, iqr, q1 - 1.5 * iqr, q3 + 1.5 * iqr

rows = []
for col in attributes:
    q1, q3, iqr, lower, upper = iqr_bounds(df[col])
    n_out = ((df[col] < lower) | (df[col] > upper)).sum()
    rows.append([col, q1, q3, iqr, lower, upper, n_out,
                 df[col].min(), df[col].max()])

summary = pd.DataFrame(rows, columns=["attribute", "Q1", "Q3", "IQR",
                                      "lower_fence", "upper_fence",
                                      "n_outliers", "min", "max"])
print(summary.round(2).to_string(index=False), "\n")

col = "total_monthly_expenses"
q1, q3, iqr, lower, upper = iqr_bounds(df[col])
outlier_rows = df[(df[col] < lower) | (df[col] > upper)]
print(f"Outlier rows in {col}:")
print(outlier_rows[monthly_cols + [col]].to_string(), "\n")

# ------------------------------------------------------------------
# Step 3: Box plots (each attribute has its own scale, so one subplot each)
# ------------------------------------------------------------------
fig, axes = plt.subplots(1, len(attributes), figsize=(15, 5))
for ax, c in zip(axes, attributes):
    ax.boxplot(df[c], patch_artist=True,
               boxprops=dict(facecolor="lightsteelblue"),
               flierprops=dict(marker="o", markerfacecolor="red", markersize=6))
    ax.set_title(c)
    ax.set_xticks([])
fig.suptitle("Box plots of selected attributes (red dots = IQR outliers)")
plt.tight_layout()
plt.savefig("problem2_boxplots.png", dpi=150)
plt.show()

# ------------------------------------------------------------------
# Step 4: Treatment (capping / winsorizing at the IQR fences)
# ------------------------------------------------------------------
# Only total_monthly_expenses has an outlier. The original column is kept
# and the capped values go into a new column.
df["total_monthly_expenses_capped"] = df[col].clip(lower=lower, upper=upper)

print("Before vs after capping:")
print(pd.DataFrame({
    "before": df[col].describe(),
    "after": df["total_monthly_expenses_capped"].describe()
}).round(2), "\n")
print("Rows changed:", int((df[col] != df["total_monthly_expenses_capped"]).sum()))

fig, axes = plt.subplots(1, 2, figsize=(9, 5), sharey=True)
axes[0].boxplot(df[col], patch_artist=True,
                boxprops=dict(facecolor="lightsteelblue"),
                flierprops=dict(marker="o", markerfacecolor="red"))
axes[0].set_title("Before treatment")
axes[1].boxplot(df["total_monthly_expenses_capped"], patch_artist=True,
                boxprops=dict(facecolor="lightgreen"),
                flierprops=dict(marker="o", markerfacecolor="red"))
axes[1].set_title("After capping")
for ax in axes:
    ax.set_xticks([])
plt.tight_layout()
plt.savefig("problem2_before_after.png", dpi=150)
plt.show()

# ------------------------------------------------------------------
# Step 5: Justification
# ------------------------------------------------------------------
print("""
Justification:
- monthly_income, tuition, food and entertainment have 0 IQR outliers,
  so no treatment is needed for them.
- total_monthly_expenses has 1 mild low outlier out of 1000 rows (0.1%).
  Every component of that row is inside its own valid range, so the value
  is real, not a data-entry error. Deleting the row would throw away
  valid information, so the row is kept.
- The value is capped at the lower IQR fence in a separate column, which
  changes the mean and standard deviation only slightly and keeps the
  original data intact.
""")