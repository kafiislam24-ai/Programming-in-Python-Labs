import pandas as pd

# Step 1: Load the project dataset
df = pd.read_csv("student_spending Dataset.csv")

# Step 2: Sort the dataset using a numerical attribute in ascending order
sorted_asc_df = df.sort_values(by="monthly_income", ascending=True)

# Step 3: Display the first 10 sorted records
print("Dataset sorted by monthly_income (Ascending Order):")
print(
    sorted_asc_df[
        ["age", "gender", "year_in_school", "major", "monthly_income", "food"]
    ].head(10)
)