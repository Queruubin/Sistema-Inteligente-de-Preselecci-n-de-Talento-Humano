"""
Script de entrenamiento offline del modelo de Regresión Logística (Datos Reales).
Lee un dataset real desde un archivo CSV con las 4 variables normalizadas,
entrena un clasificador y lo exporta como logistic_model.pkl.
"""

import os
import numpy as np
import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score

def entrenar_y_exportar_real():
    """Entrena el modelo de Regresión Logística y lo exporta a disco."""
    print("=" * 60)
    print("ENTRENAMIENTO DEL MODELO DE PRESELECCIÓN (DATOS REALES)")
    print("Modelo: Regresión Logística (LogisticRegression)")
    print("=" * 60)

    # 1. Cargar el dataset real
    csv_path = "dataset_entrenamiento.csv"
    print(f"\n[1/4] Cargando dataset real desde '{csv_path}'...")
    
    if not os.path.exists(csv_path):
        print(f"ERROR: No se encontró el archivo '{csv_path}'.")
        print("Asegúrate de crear el archivo con los datos procesados en la misma carpeta.")
        return

    # Leer datos usando Pandas
    df = pd.read_csv(csv_path)
    feature_names = ["tech_principal", "herramientas_sec", "experiencia", "soft_skills"]
    
    # Separar variables de entrada (X) y la etiqueta (y)
    X = df[feature_names]
    y = df["apto"]

    print(f"  - Muestras totales: {len(X)}")
    print(f"  - Clase positiva (apto): {y.sum()} ({(y.mean()*100):.1f}%)")
    print(f"  - Clase negativa (no apto): {(len(y)-y.sum())} ({((1-y.mean())*100):.1f}%)")

    # 2. Split train/test
    print("\n[2/4] Dividiendo en train/test (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    print(f"  - Train: {len(X_train)} muestras")
    print(f"  - Test:  {len(X_test)} muestras")

    # 3. Entrenar modelo
    print("\n[3/4] Entrenando LogisticRegression...")
    model = LogisticRegression(
        C=1.0,                  # Inverso de la fuerza de regularización
        solver="lbfgs",         # Algoritmo eficiente para datasets pequeños
        max_iter=1000,          # Iteraciones máximas
        random_state=42,
        class_weight="balanced" # Importante: balancea automáticamente si hay más 0s que 1s
    )
    model.fit(X_train, y_train)
    print("  Modelo entrenado correctamente.")
    print(f"  Coeficientes: {dict(zip(feature_names, model.coef_[0]))}")
    print(f"  Intercepto: {model.intercept_[0]:.4f}")

    # 4. Evaluar y exportar
    print("\n[4/4] Evaluando y exportando modelo...")
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    print("\n--- Métricas de Evaluación ---")
    print(classification_report(y_test, y_pred, target_names=["No apto", "Apto"]))
    
    # Manejo de error por si el set de prueba queda con una sola clase al ser pequeño
    try:
        print(f"ROC AUC Score: {roc_auc_score(y_test, y_proba):.4f}")
    except ValueError:
        print("ROC AUC Score: No se puede calcular (solo hay una clase en el set de prueba por el tamaño reducido).")

    # Exportar
    output_path = "logistic_model.pkl"
    joblib.dump(model, output_path)
    print(f"\n[OK] Modelo exportado correctamente a: {output_path}")
    print(f"     Tamaño del archivo: {os.path.getsize(output_path):,} bytes")

    # Mostrar ejemplos de inferencia para probar que funciona
    print("\n--- Ejemplos de Inferencia Rápida ---")
    # Pasamos un DataFrame en lugar de un numpy array para evitar warnings de Scikit-Learn
    ejemplos_df = pd.DataFrame([
        [1.0, 0.9, 5, 0.85],   # Candidato Python fuerte
        [0.8, 0.5, 3, 0.70],   # Candidato moderado
        [0.0, 0.2, 0, 0.50],   # Candidato de otro rol (ej. Frontend sin Python)
    ], columns=feature_names)
    
    probas = model.predict_proba(ejemplos_df)[:, 1]
    for i, (idx, row) in enumerate(ejemplos_df.iterrows()):
        print(f"  Caso {i+1}: {row.to_dict()} => Score Predicho: {(probas[i]*100):.1f}%")

    print("\n¡Entrenamiento con datos reales completado exitosamente!")
    return model

if __name__ == "__main__":
    entrenar_y_exportar_real()