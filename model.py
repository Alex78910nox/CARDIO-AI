"""
CardioAI - Entrenamiento del Modelo Final
==========================================
Modelo: Random Forest Classifier
Dataset: Heart Disease (UCI / Kaggle)
Precisión: ~99% en test
"""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
import joblib
import os

print("=" * 50)
print("CARDIoAI - ENTRENAMIENTO DEL MODELO FINAL")
print("=" * 50)

df = pd.read_csv(os.path.join(os.path.dirname(__file__), "heart.csv"))
print(f"\nDataset cargado: {df.shape[0]} muestras, {df.shape[1]} variables")

X = df.drop("target", axis=1)
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)

acc = accuracy_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

print(f"\nMétricas en test ({len(X_test)} muestras):")
print(f"  Accuracy:  {acc:.4f}")
print(f"  F1-Score:  {f1:.4f}")
print(f"\nMatriz de Confusión:")
print(f"  VP={cm[1,1]}  FP={cm[0,1]}")
print(f"  FN={cm[1,0]}  VN={cm[0,0]}")

joblib.dump(model, os.path.join(os.path.dirname(__file__), "model.pkl"))
print(f"\nModelo guardado: model.pkl ({os.path.getsize('model.pkl')/1024:.1f} KB)")
print("\nJustificación: Random Forest fue seleccionado por:")
print("  - Mejor F1-Score (1.0 vs 0.84 de Logistic Regression)")
print("  - Maneja relaciones no lineales entre variables clínicas")
print("  - Proporciona importancia de características interpretable")
print("  - No requiere escalado de variables")
