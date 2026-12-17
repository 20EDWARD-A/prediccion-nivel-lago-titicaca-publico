
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from xgboost import XGBRegressor

# 1. Configuracion reproducible
SEMILLA = 42
np.random.seed(SEMILLA)

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"
MODELOS = BASE / "modelos"

MODELOS.mkdir(exist_ok=True)
RESULTADOS.mkdir(exist_ok=True)

# 2. Cargar dataset predictivo
df = pd.read_csv(
    DATOS / "dataset_titicaca_predictivo.csv",
    parse_dates=["fecha", "fecha_objetivo"]
)

df = df.sort_values("fecha_objetivo")

entrenamiento = df[
    df["conjunto"] == "entrenamiento"
].copy()

validacion = df[
    df["conjunto"] == "validacion"
].copy()

# La prueba se reserva para el siguiente programa

# 3. Configuraciones experimentales
experimentos = {
    "E1": [
        "nivel_actual_m"
    ],
    "E2": [
        "nivel_actual_m",
        "precipitacion_mm",
        "temperatura_c",
        "humedad_pct",
        "viento_ms"
    ],
    "E3": [
        "nivel_actual_m",
        "precipitacion_mm",
        "temperatura_c",
        "humedad_pct",
        "viento_ms",
        "precipitacion_acum_2m",
        "precipitacion_acum_3m"
    ]
}

# 4. Crear algoritmos
def crear_modelos():
    return {
        "Regresion_Lineal": LinearRegression(),

        "Random_Forest": RandomForestRegressor(
            n_estimators=200,
            max_depth=5,
            min_samples_leaf=3,
            random_state=SEMILLA,
            n_jobs=1
        ),

        "XGBoost": XGBRegressor(
            n_estimators=150,
            max_depth=3,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.8,
            objective="reg:squarederror",
            random_state=SEMILLA,
            n_jobs=1
        )
    }

# 5. Funcion de evaluacion
def evaluar(real, prediccion):
    return {
        "MAE_m": mean_absolute_error(
            real, prediccion
        ),
        "RMSE_m": np.sqrt(
            mean_squared_error(real, prediccion)
        ),
        "R2": r2_score(real, prediccion)
    }

resultados = []

predicciones = validacion[
    ["fecha_objetivo", "nivel_objetivo_m"]
].copy()

y_train = entrenamiento["variacion_objetivo_m"]
y_val = validacion["nivel_objetivo_m"]

# 6. Modelo de referencia: persistencia
pred_baseline = validacion["nivel_actual_m"]

metricas = evaluar(y_val, pred_baseline)

resultados.append({
    "experimento": "E0",
    "modelo": "Persistencia",
    **metricas
})

predicciones["E0_Persistencia"] = pred_baseline

# 7. Entrenar los nueve modelos
for experimento, variables in experimentos.items():

    X_train = entrenamiento[variables]
    X_val = validacion[variables]

    for nombre, modelo in crear_modelos().items():

        print(
            f"Entrenando {experimento} - {nombre}"
        )

        modelo.fit(X_train, y_train)

        variacion_predicha = modelo.predict(X_val)

        nivel_predicho = (
            validacion["nivel_actual_m"].to_numpy()
            + variacion_predicha
        )

        metricas = evaluar(
            y_val,
            nivel_predicho
        )

        resultados.append({
            "experimento": experimento,
            "modelo": nombre,
            **metricas
        })

        identificador = f"{experimento}_{nombre}"

        predicciones[identificador] = nivel_predicho

        # Guardar modelo y variables utilizadas
        joblib.dump(
            {
                "modelo": modelo,
                "variables": variables,
                "semilla": SEMILLA
            },
            MODELOS / f"{identificador}.joblib"
        )

# 8. Crear tabla de resultados
tabla = pd.DataFrame(resultados)

mae_baseline = tabla.loc[
    tabla["experimento"] == "E0",
    "MAE_m"
].iloc[0]

tabla["mejora_MAE_pct"] = (
    1 - tabla["MAE_m"] / mae_baseline
) * 100

tabla = tabla.sort_values("MAE_m")

tabla.to_csv(
    RESULTADOS / "metricas_validacion.csv",
    index=False
)

predicciones.to_csv(
    RESULTADOS / "predicciones_validacion.csv",
    index=False
)

print("\nRESULTADOS DE VALIDACION")
print("=" * 80)
print(tabla.round(4).to_string(index=False))

# 9. Grafica comparativa del MAE
etiquetas = (
    tabla["experimento"]
    + " - "
    + tabla["modelo"]
)

plt.figure(figsize=(12, 7))

plt.barh(
    etiquetas,
    tabla["MAE_m"],
    color="steelblue"
)

plt.axvline(
    mae_baseline,
    color="red",
    linestyle="--",
    label="Baseline"
)

plt.gca().invert_yaxis()
plt.xlabel("Error absoluto medio (m)")
plt.title("Comparacion de modelos - MAE en validacion")
plt.legend()
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "10_comparacion_mae.png",
    dpi=300
)
plt.close()

# 10. Grafica comparativa del RMSE
plt.figure(figsize=(12, 7))

plt.barh(
    etiquetas,
    tabla["RMSE_m"],
    color="darkorange"
)

plt.gca().invert_yaxis()
plt.xlabel("Raiz del error cuadratico medio (m)")
plt.title("Comparacion de modelos - RMSE en validacion")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "11_comparacion_rmse.png",
    dpi=300
)
plt.close()

# 11. Seleccionar mejor modelo en validacion
mejor = tabla.iloc[0]

identificador = (
    mejor["experimento"]
    + "_"
    + mejor["modelo"]
)

print("\nMEJOR CONFIGURACION EN VALIDACION")
print(mejor.to_string())

# 12. Grafica de prediccion
plt.figure(figsize=(13, 6))

plt.scatter(
    predicciones["fecha_objetivo"],
    predicciones["nivel_objetivo_m"],
    label="Nivel real",
    color="black",
    s=35
)

plt.scatter(
    predicciones["fecha_objetivo"],
    predicciones[identificador],
    label=identificador,
    color="royalblue",
    marker="x",
    s=45
)

plt.xlabel("Fecha")
plt.ylabel("Nivel del lago (m)")
plt.title("Nivel real y predicho en validacion")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "12_prediccion_validacion.png",
    dpi=300
)
plt.close()

print("\nEntrenamiento finalizado correctamente.")
print("Modelos, metricas y graficas guardados.")
