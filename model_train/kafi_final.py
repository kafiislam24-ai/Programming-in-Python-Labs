import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import os

csv_file = "student_spending_Dataset.csv"
df = pd.read_csv(csv_file)
print(f"Dataset loaded: {df.shape[0]} students")

spending_cols = ['housing','food','transportation','books_supplies','entertainment','personal_care','technology','health_wellness','miscellaneous']
df['total_spending'] = df[spending_cols].sum(axis=1)
df['total_available'] = df['monthly_income'] + df['financial_aid']
df['overspend'] = (df['total_spending'] > df['total_available']).astype(int)

feature_cols = ['monthly_income','financial_aid','housing','food','transportation','books_supplies','entertainment','personal_care','technology','health_wellness','miscellaneous','age']
X = df[feature_cols]
y = df['overspend']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("\n=== 4 MODEL TRAINING ===")
lr = LogisticRegression(max_iter=1000, random_state=42)
lr.fit(X_train_scaled, y_train)
print(f"Member 1 - Logistic: {accuracy_score(y_test, lr.predict(X_test_scaled))*100:.2f}%")

dt = DecisionTreeClassifier(max_depth=8, random_state=42)
dt.fit(X_train, y_train)
print(f"Member 2 - Decision Tree: {accuracy_score(y_test, dt.predict(X_test))*100:.2f}%")

rf = RandomForestClassifier(n_estimators=150, max_depth=12, random_state=42)
rf.fit(X_train, y_train)
pred_rf = rf.predict(X_test)
print(f"Member 3 - Random Forest [TUMI]: {accuracy_score(y_test, pred_rf)*100:.2f}%")
print(classification_report(y_test, pred_rf, target_names=["Safe","Risk"]))

knn = KNeighborsClassifier(n_neighbors=7)
knn.fit(X_train_scaled, y_train)
print(f"Member 4 - KNN: {accuracy_score(y_test, knn.predict(X_test_scaled))*100:.2f}%")