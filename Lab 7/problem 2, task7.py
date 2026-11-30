import pandas as pd

df = pd.read_csv("student_spending Dataset.csv")


cs_high_income_df = df[
    (df["monthly_income"] > 800) & (df["major"] == "Computer Science")
]

print("Total records in dataset:", len(df))
print("Records with monthly_income > 800 AND major == 'Computer Science':", len(cs_high_income_df))
print("\nFirst 10 matching records:")
print(
    cs_high_income_df[
        ["age", "gender", "year_in_school", "major", "monthly_income", "food"]
    ].head(10)
)