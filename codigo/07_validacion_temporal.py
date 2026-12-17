
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib

from sklearn.base import clone
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# 1. Configuracion
BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"
MODELOS = BASE / "modelos"

np.random.seed(42)

# 2. Cargar datos
df = pd.read_csv(
    DATOS / "dataset_titicaca_predictivo.csv",
    parse_dates=["fecha", "fecha_objetivo"]
)

df = df.sort_values("fecha_objetivo")

desarrollo = df[
    df["conjunto"].isin([
        "entrenamiento",
        "validacion"
    ])
].reset_index(drop=True)

print("Registros de desarrollo:", len(desarrollo))

# 3. Configurar validacion temporal
tscv = TimeSeriesSplit(n_splits=5)

resultados = []

# 4. Evaluar cada ronda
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

for ronda, (idx_train, idx_val) in enumerate(
    tscv.split(desarrollo), start=1
):

    train = desarrollo.iloc[idx_train]
    val = desarrollo.iloc[idx_val]

    assert (
        train["fecha_objetivo"].max()
        < val["fecha_objetivo"].min()
    )

    print("\nRONDA", ronda)
    print("Entrenamiento:", len(train))
    print("Validacion:", len(val))
    print(
        "Periodo validado:",
        val["fecha_objetivo"].min().date(),
        "-",
        val["fecha_objetivo"].max().date()
    )

    y_real = val["nivel_objetivo_m"]

    # Modelo de referencia
    resultados.append({
        "ronda": ronda,
        "experimento": "E0",
        "modelo": "Persistencia",
        **evaluar(
            y_real,
            val["nivel_actual_m"]
        )
    })

    # Evaluar nueve configuraciones
    for experimento in ["E1", "E2", "E3"]:

        for nombre in [
            "Regresion_Lineal",
            "Random_Forest",
            "XGBoost"
        ]:

            identificador = (
                f"{experimento}_{nombre}"
            )

            paquete = joblib.load(
                MODELOS /
                f"{identificador}.joblib"
            )

            variables = paquete["variables"]
            modelo = clone(paquete["modelo"])

            modelo.fit(
                train[variables],
                train["variacion_objetivo_m"]
            )

            prediccion = (
                val["nivel_actual_m"].to_numpy()
                + modelo.predict(val[variables])
            )

            resultados.append({
                "ronda": ronda,
                "experimento": experimento,
                "modelo": nombre,
                **evaluar(y_real, prediccion)
            })

# 5. Guardar resultados detallados
tabla = pd.DataFrame(resultados)

tabla.to_csv(
    RESULTADOS / "validacion_temporal_detalle.csv",
    index=False
)

# 6. Calcular resumen
resumen = tabla.groupby(
    ["experimento", "modelo"]
).agg(
    MAE_promedio_m=("MAE_m", "mean"),
    MAE_desviacion_m=("MAE_m", "std"),
    RMSE_promedio_m=("RMSE_m", "mean"),
    R2_promedio=("R2", "mean")
).reset_index()

resumen = resumen.sort_values(
    "MAE_promedio_m"
)

resumen.to_csv(
    RESULTADOS / "validacion_temporal_resumen.csv",
    index=False
)

print("\nRESUMEN DE VALIDACION TEMPORAL")
print("=" * 90)
print(resumen.round(4).to_string(index=False))

# 7. Grafica de estabilidad
etiquetas = (
    resumen["experimento"]
    + " - "
    + resumen["modelo"]
)

plt.figure(figsize=(12, 7))

plt.barh(
    etiquetas,
    resumen["MAE_promedio_m"] * 100,
    xerr=resumen["MAE_desviacion_m"] * 100,
    color="steelblue",
    capsize=4
)

plt.gca().invert_yaxis()
plt.xlabel("MAE promedio (cm)")
plt.title("Validacion temporal de los modelos")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "16_validacion_temporal.png",
    dpi=300
)

plt.close()

# 8. Evolucion del error por ronda
plt.figure(figsize=(11, 6))

for experimento in ["E0", "E1", "E2", "E3"]:

    nombre = (
        "Persistencia"
        if experimento == "E0"
        else "Random_Forest"
    )

    grupo = tabla[
        (tabla["experimento"] == experimento)
        & (tabla["modelo"] == nombre)
    ]

    plt.plot(
        grupo["ronda"],
        grupo["MAE_m"] * 100,
        marker="o",
        label=f"{experimento} - {nombre}"
    )

plt.xlabel("Ronda de validacion")
plt.ylabel("MAE (cm)")
plt.title("Estabilidad temporal de las predicciones")
plt.xticks(range(1, 6))
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "17_estabilidad_modelos.png",
    dpi=300
)

plt.close()

print("\nValidacion temporal completada.")
