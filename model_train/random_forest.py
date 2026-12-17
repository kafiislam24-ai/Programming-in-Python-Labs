import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

print("Loading dataset...")
df = pd.read_csv("student_spending_Dataset.csv")

spending_cols = ['housing','food','transportation','books_supplies','entertainment','personal_care','technology','health_wellness','miscellaneous']
df['total_spending'] = df[spending_cols].sum(axis=1)
df['total_available'] = df['monthly_income'] + df['financial_aid']
df['overspend'] = (df['total_spending'] > df['total_available']).astype(int)

print(f"Total students: {len(df)}, Overspend rate: {df['overspend'].mean()*100:.1f}%")

feature_cols = ['monthly_income','financial_aid','housing','food','transportation','books_supplies','entertainment','personal_care','technology','health_wellness','miscellaneous','age']
X = df[feature_cols]
y = df['overspend']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
print(f"Train: {len(X_train)}, Test: {len(X_test)}")

print("\n=== Training Random Forest (Member 3 - KAFI) ===")
model = RandomForestClassifier(n_estimators=150, max_depth=12, random_state=42)
model.fit(X_train, y_train)

pred = model.predict(X_test)
acc = accuracy_score(y_test, pred)

print(f"\nAccuracy: {acc*100:.2f}%")
print("\nClassification Report:")
print(classification_report(y_test, pred, target_names=["Safe (No Overspend)", "Risk (Overspend)"]))
print("Confusion Matrix:")
print(confusion_matrix(y_test, pred))

print("\nFeature Importance (Top 5):")
for f, i in sorted(zip(feature_cols, model.feature_importances_), key=lambda x: x[1], reverse=True)[:5]:
    print(f"  {f}: {i:.3f}")

# Live test
print("\n--- Live Test ---")
test_student = [[1000, 500, 700, 300, 100, 150, 50, 50, 100, 100, 50, 20]]
result = model.predict(test_student)[0]
print(f"Test student (1000 income): {'RISK' if result==1 else 'SAFE'}")
