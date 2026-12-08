import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("student_spending_Dataset.csv", index_col=0)

# Count the students for each payment method
counts = df["preferred_payment_method"].value_counts()
print(counts)

# Create the pie chart
plt.figure(figsize=(7, 7))
plt.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=90)
plt.title("Proportion of Students by Preferred Payment Method")
plt.show()