import pandas as pd 
df=pd.read_csv(" student_spending Dataset.csv")

cs_students_df= df[df["mejor"] == "Computer Science"]
print("Total records in dataset:", len(df))
print("Records with major == 'Computer Science':",len (cs_students_df))
print("\nFirst 10 matching records:")
print(cs_students_df[["age", "gender"," year_in_school","major"," monthly_income"," preferred_payment_method"]].head(10))
