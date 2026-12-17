
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Definir carpetas
BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"

RESULTADOS.mkdir(exist_ok=True)

# 2. Cargar dataset integrado
df = pd.read_csv(
    DATOS / "dataset_titicaca_integrado.csv",
    parse_dates=["fecha"]
)

df = df.set_index("fecha").sort_index()
df = df.asfreq("MS")

# 3. Definir variables climaticas
variables = [
    "precipitacion_mm",
    "temperatura_c",
    "humedad_pct",
    "viento_ms"
]

nombres = {
    "nivel_lago_m": "Nivel del lago",
    "precipitacion_mm": "Precipitacion",
    "temperatura_c": "Temperatura",
    "humedad_pct": "Humedad",
    "viento_ms": "Viento"
}

# 4. Calcular variacion mensual del nivel
# Solo se calcula cuando existen dos meses consecutivos
df["variacion_nivel_m"] = df["nivel_lago_m"].diff()

# 5. Matriz de correlacion de Pearson
columnas = ["nivel_lago_m"] + variables
matriz = df[columnas].corr(method="pearson")

print("\nMATRIZ DE CORRELACION")
print(matriz.round(3))

matriz.to_csv(
    RESULTADOS / "matriz_correlacion.csv"
)

# 6. Generar mapa de calor
plt.figure(figsize=(10, 8))

sns.heatmap(
    matriz.rename(index=nombres, columns=nombres),
    annot=True,
    fmt=".3f",
    cmap="RdBu_r",
    center=0,
    vmin=-1,
    vmax=1,
    square=True
)

plt.title("Correlacion de Pearson entre variables")
plt.tight_layout()

plt.savefig(
    RESULTADOS / "05_matriz_correlacion.png",
    dpi=300
)
plt.close()

# 7. Analizar correlaciones con retardos
resultados = []

for variable in variables:
    for retardo in range(4):

        serie = df[variable].shift(retardo)

        pares = pd.concat(
            [serie, df["variacion_nivel_m"]],
            axis=1
        ).dropna()

        correlacion = pares.iloc[:, 0].corr(
            pares.iloc[:, 1]
        )

        resultados.append({
            "variable": variable,
            "retardo_meses": retardo,
            "correlacion": correlacion,
            "observaciones": len(pares)
        })

retardos = pd.DataFrame(resultados)

print("\nCORRELACIONES CON RETARDOS")
print(retardos.round(3).to_string(index=False))

retardos.to_csv(
    RESULTADOS / "correlaciones_retardos.csv",
    index=False
)

# 8. Grafica de correlaciones con retardos
plt.figure(figsize=(11, 6))

for variable in variables:

    datos = retardos[
        retardos["variable"] == variable
    ]

    plt.plot(
        datos["retardo_meses"],
        datos["correlacion"],
        marker="o",
        linewidth=2,
        label=nombres[variable]
    )

plt.axhline(0, color="gray", linestyle="--")
plt.xticks([0, 1, 2, 3])
plt.ylim(-1, 1)
plt.xlabel("Retardo temporal (meses)")
plt.ylabel("Correlacion de Pearson")
plt.title("Variables climaticas y variacion del nivel del lago")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "06_correlaciones_retardos.png",
    dpi=300
)
plt.close()

# 9. Grafica de dispersion
plt.figure(figsize=(9, 6))

sns.regplot(
    x=df["precipitacion_mm"].shift(1),
    y=df["variacion_nivel_m"],
    scatter_kws={"alpha": 0.6},
    line_kws={"color": "red"},
    ci=None
)

plt.xlabel("Precipitacion del mes anterior (mm)")
plt.ylabel("Variacion mensual del nivel (m)")
plt.title("Precipitacion previa y variacion del nivel")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "07_dispersion_precipitacion_nivel.png",
    dpi=300
)
plt.close()

print("\nAnalisis de correlaciones finalizado.")
print("Tablas y graficas guardadas correctamente.")
