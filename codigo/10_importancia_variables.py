
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

BASE = Path(__file__).resolve().parents[1]
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"

SEMILLA = 42

# 1. Cargar datos

train = pd.read_csv(DATOS / "entrenamiento.csv")
val = pd.read_csv(DATOS / "validacion.csv")

variables = [
    "nivel_actual_m",
    "precipitacion_mm",
    "temperatura_c",
    "humedad_pct",
    "viento_ms",
    "precipitacion_acum_2m",
    "precipitacion_acum_3m"
]

X_train = train[variables]
y_train = train["variacion_objetivo_m"]

X_val = val[variables]
y_val = val["variacion_objetivo_m"]

# 2. Entrenar modelo exploratorio

modelo = RandomForestRegressor(
    n_estimators=200,
    max_depth=5,
    min_samples_leaf=3,
    random_state=SEMILLA,
    n_jobs=1
)

modelo.fit(X_train, y_train)

# 3. Importancia por permutacion

importancia = permutation_importance(
    modelo,
    X_val,
    y_val,
    scoring="neg_mean_absolute_error",
    n_repeats=50,
    random_state=SEMILLA,
    n_jobs=-1
)

tabla = pd.DataFrame({
    "variable": variables,
    "importancia_media_cm":
        importancia.importances_mean * 100,
    "desviacion_cm":
        importancia.importances_std * 100
})

tabla = tabla.sort_values(
    "importancia_media_cm",
    ascending=False
)

print("\nIMPORTANCIA DE VARIABLES")
print("=" * 80)
print("Registros de entrenamiento:", len(train))
print("Registros de validacion:", len(val))
print("Permutaciones por variable: 50")
print("\nRESULTADOS")
print(tabla.round(4).to_string(index=False))

# 4. Guardar resultados

tabla.to_csv(
    RESULTADOS / "importancia_variables.csv",
    index=False
)

# 5. Grafica de importancia

nombres = {
    "nivel_actual_m": "Nivel actual del lago",
    "precipitacion_mm": "Precipitacion mensual",
    "temperatura_c": "Temperatura",
    "humedad_pct": "Humedad relativa",
    "viento_ms": "Velocidad del viento",
    "precipitacion_acum_2m": "Precipitacion acumulada 2 meses",
    "precipitacion_acum_3m": "Precipitacion acumulada 3 meses"
}

grafica = tabla.sort_values("importancia_media_cm")

plt.figure(figsize=(12, 7))

plt.barh(
    grafica["variable"].map(nombres),
    grafica["importancia_media_cm"],
    xerr=grafica["desviacion_cm"],
    color="steelblue",
    capsize=5
)

plt.axvline(0, color="black", linestyle="--")
plt.xlabel("Incremento del MAE al permutar (cm)")
plt.title("Importancia de variables predictivas - Random Forest")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "22_importancia_variables.png",
    dpi=300
)

plt.close()

print("\nAnalisis de importancia completado.")
print("Tabla y grafica guardadas correctamente.")
