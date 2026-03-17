import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import pickle
import os

print("Loading dataset...")
df = pd.read_csv('demodataset.csv')

# Verify the features
print(f"Columns in dataset: {list(df.columns)}")

X = df[['Study_Hours', 'Sleep_Hours', 'Attendance', 'Phone_Usage_Hours', 'CGPA(Till Sem)']]
y = df['Performance_Label']

# Encode the target variable
le = LabelEncoder()
y_encoded = le.fit_transform(y)

# Save LabelEncoder
with open('label_encoder.pkl', 'wb') as f:
    pickle.dump(le, f)

X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

print("Training Decision Tree...")
dt_model = DecisionTreeClassifier(random_state=42)
dt_model.fit(X_train, y_train)
with open('decision_tree_model.pkl', 'wb') as f:
    pickle.dump(dt_model, f)
print(f"Decision Tree Accuracy: {dt_model.score(X_test, y_test)*100:.2f}%")

print("Training Random Forest...")
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)
with open('random_forest_model.pkl', 'wb') as f:
    pickle.dump(rf_model, f)
print(f"Random Forest Accuracy: {rf_model.score(X_test, y_test)*100:.2f}%")

print("Models saved successfully!")
