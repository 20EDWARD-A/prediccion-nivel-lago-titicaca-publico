
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# 1. Definir carpetas
BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"

# 2. Cargar dataset integrado
df = pd.read_csv(
    DATOS / "dataset_titicaca_integrado.csv",
    parse_dates=["fecha"]
)

df = df.set_index("fecha").sort_index()
df = df.asfreq("MS")

# 3. Construir variables acumuladas
for meses in [2, 3]:

    df[f"precipitacion_acum_{meses}m"] = (
        df["precipitacion_mm"]
        .rolling(window=meses, min_periods=meses)
        .sum()
    )

# 4. Definir nivel actual
df["nivel_actual_m"] = df["nivel_lago_m"]

# 5. Definir variable objetivo
# Predecir el nivel del siguiente mes
df["nivel_objetivo_m"] = (
    df["nivel_lago_m"].shift(-1)
)

df["fecha_objetivo"] = (
    df.index + pd.offsets.MonthBegin(1)
)

# 6. Definir variacion futura
df["variacion_objetivo_m"] = (
    df["nivel_objetivo_m"]
    - df["nivel_actual_m"]
)

# 7. Seleccionar variables predictivas
variables = [
    "nivel_actual_m",
    "precipitacion_mm",
    "temperatura_c",
    "humedad_pct",
    "viento_ms",
    "precipitacion_acum_2m",
    "precipitacion_acum_3m",
    "nivel_objetivo_m",
    "variacion_objetivo_m",
    "fecha_objetivo"
]

dataset = df[variables].copy()

# 8. Eliminar filas no utilizables
# No se inventan niveles faltantes
dataset = dataset.dropna()

# 9. Division cronologica
# Se utiliza la fecha del nivel a predecir

dataset["conjunto"] = "entrenamiento"

dataset.loc[
    dataset["fecha_objetivo"].dt.year.between(2019, 2021),
    "conjunto"
] = "validacion"

dataset.loc[
    dataset["fecha_objetivo"].dt.year >= 2022,
    "conjunto"
] = "prueba"

# 10. Guardar dataset predictivo
dataset.to_csv(
    DATOS / "dataset_titicaca_predictivo.csv"
)

# 11. Guardar conjuntos por separado
for conjunto in [
    "entrenamiento",
    "validacion",
    "prueba"
]:

    datos = dataset[
        dataset["conjunto"] == conjunto
    ]

    datos.to_csv(
        DATOS / f"{conjunto}.csv"
    )

# 12. Mostrar resultados
print("\nDATASET PREDICTIVO")
print("=" * 60)

print("Meses originales:", len(df))
print("Registros utilizables:", len(dataset))
print("Registros excluidos:", len(df) - len(dataset))

print("\nDISTRIBUCION DE LOS DATOS")
print(dataset["conjunto"].value_counts())

print("\nPRIMEROS REGISTROS")
print(dataset.head().round(3).to_string())

print("\nVALORES FALTANTES")
print(dataset.isna().sum())

# 13. Grafica de precipitacion acumulada
plt.figure(figsize=(14, 6))

plt.plot(
    df.index,
    df["precipitacion_mm"],
    label="Precipitacion mensual",
    alpha=0.6
)

plt.plot(
    df.index,
    df["precipitacion_acum_2m"],
    label="Acumulada 2 meses"
)

plt.plot(
    df.index,
    df["precipitacion_acum_3m"],
    label="Acumulada 3 meses"
)

plt.title("Precipitacion mensual y acumulada")
plt.xlabel("Año")
plt.ylabel("Precipitacion (mm)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "08_precipitacion_acumulada.png",
    dpi=300
)

plt.close()

# 14. Grafica de division cronologica
plt.figure(figsize=(14, 6))

colores = {
    "entrenamiento": "steelblue",
    "validacion": "darkorange",
    "prueba": "seagreen"
}

for conjunto, color in colores.items():

    datos = dataset[
        dataset["conjunto"] == conjunto
    ]

    plt.scatter(
        datos["fecha_objetivo"],
        datos["nivel_objetivo_m"],
        color=color,
        s=18,
        label=conjunto.capitalize()
    )

plt.title("Division cronologica del dataset predictivo")
plt.xlabel("Año")
plt.ylabel("Nivel del lago (m)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "09_division_cronologica.png",
    dpi=300
)

plt.close()

print("\nVariables predictivas generadas correctamente.")
