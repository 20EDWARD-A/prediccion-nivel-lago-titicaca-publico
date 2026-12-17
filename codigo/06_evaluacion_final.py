
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from sklearn.base import clone
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# 1. Configuracion de carpetas
SEMILLA = 42
np.random.seed(SEMILLA)

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"
MODELOS = BASE / "modelos"

# 2. Cargar dataset predictivo
df = pd.read_csv(
    DATOS / "dataset_titicaca_predictivo.csv",
    parse_dates=["fecha", "fecha_objetivo"]
)

df = df.sort_values("fecha_objetivo")

# 3. Unir entrenamiento y validacion
desarrollo = df[
    df["conjunto"].isin([
        "entrenamiento",
        "validacion"
    ])
].copy()

prueba = df[
    df["conjunto"] == "prueba"
].copy()

assert (
    desarrollo["fecha_objetivo"].max()
    < prueba["fecha_objetivo"].min()
)

print("Registros de desarrollo:", len(desarrollo))
print("Registros de prueba:", len(prueba))

# 4. Cargar resultados de validacion
validacion = pd.read_csv(
    RESULTADOS / "metricas_validacion.csv"
)

mejor = validacion.sort_values("MAE_m").iloc[0]

seleccionado = (
    mejor["experimento"]
    + "_"
    + mejor["modelo"]
)

print("\nModelo seleccionado previamente:")
print(seleccionado)

# 5. Funcion de evaluacion
def evaluar(real, predicho):
    return {
        "MAE_m": mean_absolute_error(
            real, predicho
        ),
        "RMSE_m": np.sqrt(
            mean_squared_error(real, predicho)
        ),
        "R2": r2_score(real, predicho)
    }

resultados = []

predicciones = prueba[
    ["fecha_objetivo", "nivel_objetivo_m"]
].copy()

y_real = prueba["nivel_objetivo_m"]

# 6. Evaluar baseline
baseline = prueba["nivel_actual_m"]

resultados.append({
    "experimento": "E0",
    "modelo": "Persistencia",
    **evaluar(y_real, baseline)
})

predicciones["E0_Persistencia"] = baseline

# 7. Reentrenar modelos con 194 registros
for experimento in ["E1", "E2", "E3"]:

    for nombre in [
        "Regresion_Lineal",
        "Random_Forest",
        "XGBoost"
    ]:

        identificador = f"{experimento}_{nombre}"

        paquete = joblib.load(
            MODELOS / f"{identificador}.joblib"
        )

        variables = paquete["variables"]
        modelo = clone(paquete["modelo"])

        print("Evaluando:", identificador)

        modelo.fit(
            desarrollo[variables],
            desarrollo["variacion_objetivo_m"]
        )

        variacion = modelo.predict(
            prueba[variables]
        )

        nivel_predicho = (
            prueba["nivel_actual_m"].to_numpy()
            + variacion
        )

        resultados.append({
            "experimento": experimento,
            "modelo": nombre,
            **evaluar(y_real, nivel_predicho)
        })

        predicciones[identificador] = nivel_predicho

        joblib.dump(
            {
                "modelo": modelo,
                "variables": variables,
                "semilla": SEMILLA
            },
            MODELOS / f"final_{identificador}.joblib"
        )

# 8. Calcular mejoras respecto al baseline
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
    RESULTADOS / "metricas_prueba.csv",
    index=False
)

predicciones.to_csv(
    RESULTADOS / "predicciones_prueba.csv",
    index=False
)

print("\nRESULTADOS DE PRUEBA")
print("=" * 80)
print(tabla.round(4).to_string(index=False))

# 9. Comparar E2 y E3 por algoritmo
comparacion = []

for nombre in [
    "Regresion_Lineal",
    "Random_Forest",
    "XGBoost"
]:

    mae_e2 = tabla.loc[
        (tabla["experimento"] == "E2")
        & (tabla["modelo"] == nombre),
        "MAE_m"
    ].iloc[0]

    mae_e3 = tabla.loc[
        (tabla["experimento"] == "E3")
        & (tabla["modelo"] == nombre),
        "MAE_m"
    ].iloc[0]

    mejora = (1 - mae_e3 / mae_e2) * 100

    comparacion.append({
        "modelo": nombre,
        "MAE_E2_m": mae_e2,
        "MAE_E3_m": mae_e3,
        "mejora_acumuladas_pct": mejora
    })

comparacion = pd.DataFrame(comparacion)

comparacion.to_csv(
    RESULTADOS / "aporte_precipitacion_acumulada.csv",
    index=False
)

print("\nAPORTE DE LA PRECIPITACION ACUMULADA")
print(comparacion.round(4).to_string(index=False))

# 10. Grafica comparativa de MAE
etiquetas = (
    tabla["experimento"]
    + " - "
    + tabla["modelo"]
)

plt.figure(figsize=(12, 7))

plt.barh(
    etiquetas,
    tabla["MAE_m"] * 100,
    color="steelblue"
)

plt.axvline(
    mae_baseline * 100,
    color="red",
    linestyle="--",
    label="Baseline"
)

plt.gca().invert_yaxis()
plt.xlabel("Error absoluto medio (cm)")
plt.title("Comparacion de modelos en prueba (2022-2025)")
plt.legend()
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "13_mae_prueba.png",
    dpi=300
)

plt.close()

# 11. Grafica del modelo seleccionado
plt.figure(figsize=(14, 6))

plt.scatter(
    predicciones["fecha_objetivo"],
    predicciones["nivel_objetivo_m"],
    color="black",
    s=40,
    label="Nivel observado"
)

plt.scatter(
    predicciones["fecha_objetivo"],
    predicciones[seleccionado],
    color="royalblue",
    marker="x",
    s=50,
    label=seleccionado
)

plt.scatter(
    predicciones["fecha_objetivo"],
    predicciones["E0_Persistencia"],
    color="darkorange",
    marker="^",
    alpha=0.6,
    label="Baseline"
)

plt.xlabel("Fecha")
plt.ylabel("Nivel del lago (m)")
plt.title("Prediccion del nivel del lago Titicaca")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "14_prediccion_final.png",
    dpi=300
)

plt.close()

# 12. Grafica de aporte de variables acumuladas
x = np.arange(len(comparacion))

plt.figure(figsize=(10, 6))

plt.bar(
    x - 0.18,
    comparacion["MAE_E2_m"] * 100,
    width=0.36,
    label="E2 - Clima mensual",
    color="steelblue"
)

plt.bar(
    x + 0.18,
    comparacion["MAE_E3_m"] * 100,
    width=0.36,
    label="E3 - Clima y lluvia acumulada",
    color="seagreen"
)

plt.xticks(x, comparacion["modelo"])
plt.ylabel("MAE (cm)")
plt.title("Aporte de la precipitacion acumulada")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "15_aporte_variables_acumuladas.png",
    dpi=300
)

plt.close()

# 13. Resultado del modelo seleccionado
print("\nMODELO SELECCIONADO EN VALIDACION")

print(
    tabla[
        (tabla["experimento"] == mejor["experimento"])
        & (tabla["modelo"] == mejor["modelo"])
    ].round(4).to_string(index=False)
)

print("\nEvaluacion final completada correctamente.")
