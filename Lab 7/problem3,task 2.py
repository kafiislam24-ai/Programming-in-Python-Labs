import pandas as pd

df = pd.read_csv("student_spending Dataset.csv")

sorted_desc_df = df.sort_values(by="monthly_income", ascending=False)

print("Dataset sorted by monthly_income (Descending Order):")
print(
    sorted_desc_df[
        ["age", "gender", "year_in_school", "major", "monthly_income", "food"]
    ].head(10)
)