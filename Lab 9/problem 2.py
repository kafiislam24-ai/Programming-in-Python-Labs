import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("student_spending_cleaned.csv")

col = "monthly_income"

Q1 = df[col].quantile(0.25)
Q3 = df[col].quantile(0.75)
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR
outliers = df[(df[col] < lower) | (df[col] > upper)]
print("Q1:", Q1, "Q3:", Q3, "IQR:", IQR)
print("Lower:", lower, "Upper:", upper)
print("Number of outliers:", len(outliers))

plt.figure(figsize=(6, 5))
plt.boxplot(df[col])
plt.title("Box Plot of Monthly Income")
plt.ylabel("Monthly Income")
plt.xticks([1], ["Students"])
plt.show()

if len(outliers) > 0:
    df[col] = df[col].clip(lower, upper)
else:
    print("No treatment needed.")