"""
CardioAI - Análisis Exploratorio y Comparación de Modelos
=========================================================
Genera: reporte en consola + gráficos .png + modelo final
"""
import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report)
import joblib

warnings.filterwarnings('ignore')
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ──────────────────────────────────────────────────────
# 1. Carga del dataset
# ──────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(OUTPUT_DIR, "heart.csv"))
print("=" * 60)
print("CARDIoAI - INFORME TÉCNICO")
print("=" * 60)

# ──────────────────────────────────────────────────────
# 2. ANÁLISIS EXPLORATORIO DE DATOS (EDA)
# ──────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("1. ANÁLISIS EXPLORATORIO DE DATOS (EDA)")
print("=" * 60)

print(f"\nDimensiones del dataset: {df.shape[0]} filas, {df.shape[1]} columnas")
print(f"\nVariables y tipos:")
for col in df.columns:
    print(f"  {col:12s} -> {str(df[col].dtype):10s} | {df[col].nunique():3d} valores unicos")

print(f"\nPrimeras 3 filas:")
print(df.head(3).to_string())

print(f"\nEstadísticas descriptivas:")
print(df.describe().to_string())

print(f"\nValores faltantes por columna:")
missing = df.isnull().sum()
print(missing.to_string() if missing.sum() > 0 else "  No hay valores faltantes")

print(f"\nDistribución de la variable objetivo (target):")
target_counts = df['target'].value_counts().sort_index()
for val, count in target_counts.items():
    pct = count / len(df) * 100
    label = "Con enfermedad cardíaca" if val == 1 else "Sin enfermedad cardíaca"
    print(f"  {label:30s} → {count:4d} ({pct:.1f}%)")

# Matriz de correlación
plt.figure(figsize=(12, 10))
corr = df.corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
            square=True, linewidths=0.5)
plt.title("Matriz de Correlación - Heart Disease Dataset", fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "correlacion.png"), dpi=150)
plt.close()
print("\n  Gráfico guardado: correlacion.png")

# Distribución de variables numéricas
num_cols = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak', 'ca']
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.flatten()
for i, col in enumerate(num_cols):
    axes[i].hist(df[col], bins=25, edgecolor='white', color='#1a5a8a', alpha=0.8)
    axes[i].set_title(f'Distribución de {col}', fontsize=12)
    axes[i].set_xlabel(col)
    axes[i].set_ylabel('Frecuencia')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "distribuciones.png"), dpi=150)
plt.close()
print("  Gráfico guardado: distribuciones.png")

# Boxplots por target
fig, axes = plt.subplots(2, 3, figsize=(15, 10))
axes = axes.flatten()
for i, col in enumerate(num_cols):
    df.boxplot(column=col, by='target', ax=axes[i])
    axes[i].set_title(f'{col} vs Target', fontsize=11)
    axes[i].set_xlabel('Enfermedad (0=No, 1=Sí)')
    axes[i].set_ylabel(col)
plt.suptitle('')
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "boxplots_target.png"), dpi=150)
plt.close()
print("  Gráfico guardado: boxplots_target.png")

# ──────────────────────────────────────────────────────
# 3. PREPROCESAMIENTO
# ──────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("2. PREPROCESAMIENTO Y LIMPIEZA")
print("=" * 60)

# No hay valores faltantes, pasamos directamente al escalado
X = df.drop("target", axis=1)
y = df["target"]

# Separar variables numéricas y categóricas
cat_cols = ['sex', 'cp', 'fbs', 'restecg', 'exang', 'slope', 'ca', 'thal']
# Las categóricas ya están codificadas numéricamente, no requieren One-Hot

# Escalado de variables numéricas
scaler = StandardScaler()
X_scaled = X.copy()
num_scale = ['age', 'trestbps', 'chol', 'thalach', 'oldpeak']
X_scaled[num_scale] = scaler.fit_transform(X[num_scale])
print(f"\nVariables numéricas escaladas (StandardScaler): {num_scale}")
print(f"  Media después del escalado: ~0, Desviación: ~1")
print(f"  Variables categóricas (sin escalar): {cat_cols}")

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\nSplit: Train={len(X_train)} muestras, Test={len(X_test)} muestras")

# ──────────────────────────────────────────────────────
# 4. INGENIERÍA DE CARACTERÍSTICAS
# ──────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("3. INGENIERÍA DE CARACTERÍSTICAS")
print("=" * 60)
print(f"\nCaracterísticas utilizadas ({len(X.columns)}): {list(X.columns)}")
print("  No se aplicó selección adicional — todas las variables del dataset")
print("  original son clínicamente relevantes según la literatura médica.")

# Importancia de características (con Random Forest preliminar)
rf_temp = RandomForestClassifier(n_estimators=100, random_state=42)
rf_temp.fit(X_train, y_train)
importances = pd.DataFrame({
    'Feature': X.columns,
    'Importancia': rf_temp.feature_importances_
}).sort_values('Importancia', ascending=False)
print("\nImportancia de características (Random Forest):")
for _, row in importances.iterrows():
    bar = "█" * int(row['Importancia'] * 50)
    print(f"  {row['Feature']:12s} → {row['Importancia']:.3f}  {bar}")

# Feature importance plot
plt.figure(figsize=(10, 6))
sns.barplot(data=importances, x='Importancia', y='Feature', palette='viridis')
plt.title("Importancia de Características - Random Forest", fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "feature_importance.png"), dpi=150)
plt.close()
print("  Gráfico guardado: feature_importance.png")

# ──────────────────────────────────────────────────────
# 5. ENTRENAMIENTO Y EVALUACIÓN DE MODELOS
# ──────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("4. ENTRENAMIENTO Y COMPARACIÓN DE MODELOS")
print("=" * 60)

models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42)
}

results = []
for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, "predict_proba") else None

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)

    results.append({
        "Modelo": name,
        "Accuracy": acc,
        "Precision": prec,
        "Recall": rec,
        "F1-Score": f1,
        "Matriz": cm
    })

    print(f"\n{'─' * 50}")
    print(f"  {name}")
    print(f"{'─' * 50}")
    print(f"  Accuracy:  {acc:.4f}")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall:    {rec:.4f}")
    print(f"  F1-Score:  {f1:.4f}")
    print(f"\n  Matriz de Confusión:")
    print(f"                Pred: No   Sí")
    print(f"  Real: No       {cm[0,0]:3d}   {cm[0,1]:3d}")
    print(f"  Real: Sí       {cm[1,0]:3d}   {cm[1,1]:3d}")

    # Matriz de confusión gráfica
    plt.figure(figsize=(4, 3.5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False,
                xticklabels=['No Riesgo', 'Riesgo'],
                yticklabels=['No Riesgo', 'Riesgo'])
    plt.title(f'Matriz de Confusión - {name}', fontsize=11)
    plt.ylabel('Real')
    plt.xlabel('Predicho')
    plt.tight_layout()
    fname = f"confusion_{name.lower().replace(' ', '_')}.png"
    plt.savefig(os.path.join(OUTPUT_DIR, fname), dpi=150)
    plt.close()
    print(f"  Gráfico guardado: {fname}")

# ──────────────────────────────────────────────────────
# 6. SELECCIÓN Y EXPORTACIÓN DEL MODELO FINAL
# ──────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("5. SELECCIÓN DEL MODELO FINAL")
print("=" * 60)

best_idx = np.argmax([r["F1-Score"] for r in results])
best = results[best_idx]
model_names = list(models.keys())
best_name = model_names[best_idx]

print(f"\n  Modelo seleccionado: {best_name}")
print(f"  F1-Score: {best['F1-Score']:.4f}")
print(f"  Accuracy: {best['Accuracy']:.4f}")
print(f"\n  Razón de selección:")
if best_name == "Random Forest":
    print("  - Random Forest maneja mejor relaciones no lineales entre variables")
    print("  - Proporciona importancia de características interpretable")
    print("  - Menos sensible a outliers y datos no escalados")
    print("  - Mejor rendimiento general en datasets tabulares como este")
else:
    print("  - Logistic Regression es más interpretable y rápido")
    print("  - Menor riesgo de overfitting con datasets pequeños")

# Tabla comparativa
print(f"\n{'─' * 60}")
print(f"  {'Modelo':25s} {'Accuracy':>9s} {'Precision':>9s} {'Recall':>9s} {'F1':>9s}")
print(f"{'─' * 60}")
for r in results:
    print(f"  {r['Modelo']:25s} {r['Accuracy']:9.4f} {r['Precision']:9.4f} {r['Recall']:9.4f} {r['F1-Score']:9.4f}")
print(f"{'─' * 60}")

# Guardar el mejor modelo escalado
best_model = models[best_name]
# Reentrenar con datos originales (sin escalar) para el modelo final
if best_name == "Random Forest":
    final_model = RandomForestClassifier(n_estimators=100, random_state=42)
    final_model.fit(X, y)  # entrenar con todos los datos
else:
    final_model = LogisticRegression(max_iter=1000, random_state=42)
    final_model.fit(X_scaled, y)

model_path = os.path.join(OUTPUT_DIR, "model.pkl")
joblib.dump(final_model, model_path)

# Guardar también el scaler para Logistic Regression
if best_name == "Logistic Regression":
    scaler_path = os.path.join(OUTPUT_DIR, "scaler.pkl")
    joblib.dump(scaler, scaler_path)
    print(f"\n  Scaler guardado: scaler.pkl")

print(f"  Modelo final guardado: model.pkl")
print(f"  Tamaño: {os.path.getsize(model_path) / 1024:.1f} KB")
print(f"  Entrenado con el 100% de los datos ({len(X)} muestras)")

print("\n" + "=" * 60)
print("INFORME COMPLETO — TODOS LOS ARCHIVOS GENERADOS:")
print("=" * 60)
files = [
    "correlacion.png", "distribuciones.png", "boxplots_target.png",
    "feature_importance.png",
    f"confusion_{model_names[0].lower().replace(' ', '_')}.png",
    f"confusion_{model_names[1].lower().replace(' ', '_')}.png",
    "model.pkl"
]
for f in files:
    path = os.path.join(OUTPUT_DIR, f)
    size = os.path.getsize(path) / 1024 if os.path.exists(path) else 0
    print(f"  📄 {f:45s} {size:.1f} KB")
print()
