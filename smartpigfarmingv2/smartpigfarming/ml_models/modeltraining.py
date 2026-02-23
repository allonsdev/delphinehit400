import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# Load dataset
df = pd.read_csv("pig_health_dataset_balanced.csv")

# Drop pig_id (not useful for prediction)
df = df.drop(columns=["pig_id"])

# Display basic info
print(df.head())
print(df["disease_label"].value_counts())

# Visualize Disease Label Distribution
plt.figure(figsize=(6, 4))
sns.countplot(x="disease_label", data=df, palette="viridis")
plt.title("Distribution of Disease Labels")
plt.xlabel("Disease Label")
plt.ylabel("Count")
plt.show()

# Handle categorical features using Label Encoding
categorical_columns = ["breed_type", "pig_type", "gender", "activity_level", "symptom_1", "symptom_2", "symptom_3"]
df_encoded = df.copy()
label_encoders = {}

for col in categorical_columns:
    le = LabelEncoder()
    df_encoded[col] = le.fit_transform(df_encoded[col])
    label_encoders[col] = le  # Store encoders for future use

# Encode target variable
df_encoded["disease_label"] = df_encoded["disease_label"].map({"Healthy": 0, "Sick": 1})

# Correlation Heatmap
plt.figure(figsize=(12, 6))
sns.heatmap(df_encoded.corr(), annot=True, cmap="coolwarm", fmt=".2f", linewidths=0.5)
plt.title("Feature Correlation Heatmap")
plt.show()

# Boxplot of Temperature by Disease Label
plt.figure(figsize=(8, 5))
sns.boxplot(x="disease_label", y="temperature", data=df, palette="Set2")
plt.title("Temperature vs. Disease Label")
plt.show()

# Pairplot of Important Features
important_features = ["temperature", "heart_rate", "weight", "age", "disease_label"]
sns.pairplot(df[important_features], hue="disease_label", palette="husl")
plt.show()

# Define Features & Target
X = df_encoded.drop(columns=["disease_label"])
y = df_encoded["disease_label"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler()
numeric_columns = ["age", "weight", "temperature", "heart_rate", "duration"]
X_train[numeric_columns] = scaler.fit_transform(X_train[numeric_columns])
X_test[numeric_columns] = scaler.transform(X_test[numeric_columns])

# Train Random Forest Classifier
clf = RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced")  # Balance classes
clf.fit(X_train, y_train)

# Save model and scaler
with open("pig_health_model.pkl", "wb") as model_file:
    pickle.dump(clf, model_file)

with open("scaler.pkl", "wb") as scaler_file:
    pickle.dump(scaler, scaler_file)

# Save label encoders to a file
with open("label_encoders.pkl", "wb") as le_file:
    pickle.dump(label_encoders, le_file)

# Predictions
y_pred = clf.predict(X_test)

# Evaluate Model
accuracy = accuracy_score(y_test, y_pred)
print(f"✅ Accuracy: {accuracy:.4f}")
print("\n🔍 Classification Report:\n", classification_report(y_test, y_pred))
print("\n📊 Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
print(f"Test Data Columns: {X_test.columns}")

# Feature Importance Plot
feature_importance = pd.Series(clf.feature_importances_, index=X.columns).sort_values(ascending=False)

plt.figure(figsize=(10, 5))
sns.barplot(x=feature_importance, y=feature_importance.index, palette="coolwarm")
plt.title("Feature Importance in Disease Prediction")
plt.xlabel("Importance Score")
plt.ylabel("Features")
plt.show()
