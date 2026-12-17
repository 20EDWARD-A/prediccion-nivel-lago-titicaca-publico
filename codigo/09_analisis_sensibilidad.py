
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]
RESULTADOS = BASE / "resultados"

df = pd.read_csv(
    RESULTADOS / "predicciones_prueba.csv"
).sort_values("fecha_objetivo").reset_index(drop=True)

modelos = [
    c for c in df.columns
    if c not in ["fecha_objetivo", "nivel_objetivo_m"]
]

assert len(df) > 1
assert not df.isna().any().any()

real = df["nivel_objetivo_m"]

registros = []

# Excluir una observacion por iteracion
for i in range(len(df)):

    muestra = df.drop(index=i)

    for modelo in modelos:

        mae = np.mean(
            abs(
                muestra["nivel_objetivo_m"]
                - muestra[modelo]
            )
        ) * 100

        registros.append({
            "fecha_excluida": df.loc[i, "fecha_objetivo"],
            "modelo": modelo,
            "MAE_cm": mae
        })

detalle = pd.DataFrame(registros)

resumen = detalle.groupby("modelo").agg(
    MAE_minimo_cm=("MAE_cm", "min"),
    MAE_maximo_cm=("MAE_cm", "max"),
    MAE_promedio_cm=("MAE_cm", "mean"),
    desviacion_cm=("MAE_cm", "std")
).reset_index()

resumen["MAE_original_cm"] = resumen["modelo"].map({
    modelo: np.mean(abs(real - df[modelo])) * 100
    for modelo in modelos
})

resumen["rango_sensibilidad_cm"] = (
    resumen["MAE_maximo_cm"]
    - resumen["MAE_minimo_cm"]
)

resumen = resumen.sort_values("MAE_original_cm")

print("\nANALISIS DE SENSIBILIDAD")
print("=" * 100)
print("Observaciones originales:", len(df))
print("Observaciones por iteracion:", len(df) - 1)
print("Iteraciones:", len(df))

print("\nRESULTADOS")
print(resumen.round(4).to_string(index=False))

# Comparar estabilidad frente al baseline
tabla = detalle.pivot(
    index="fecha_excluida",
    columns="modelo",
    values="MAE_cm"
)

print("\nESTABILIDAD FRENTE AL BASELINE")

for modelo in modelos:

    if modelo == "E0_Persistencia":
        continue

    porcentaje = (
        tabla[modelo] < tabla["E0_Persistencia"]
    ).mean() * 100

    print(f"{modelo}: {porcentaje:.2f}%")

# Guardar tablas
detalle.to_csv(
    RESULTADOS / "sensibilidad_detalle.csv",
    index=False
)

resumen.to_csv(
    RESULTADOS / "sensibilidad_resumen.csv",
    index=False
)

# Grafica 20
plt.figure(figsize=(12, 8))

y = np.arange(len(resumen))

centro = resumen["MAE_original_cm"]

inferior = centro - resumen["MAE_minimo_cm"]
superior = resumen["MAE_maximo_cm"] - centro

plt.errorbar(
    centro,
    y,
    xerr=[inferior, superior],
    fmt="o",
    color="steelblue",
    ecolor="black",
    capsize=5
)

plt.yticks(y, resumen["modelo"])
plt.gca().invert_yaxis()
plt.xlabel("Error absoluto medio (cm)")
plt.title("Sensibilidad al excluir una observacion")
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "20_analisis_sensibilidad.png",
    dpi=300
)

plt.close()

# Grafica 21
seleccionados = [
    "E0_Persistencia",
    "E1_Random_Forest",
    "E2_Random_Forest",
    "E3_Random_Forest"
]

plt.figure(figsize=(14, 6))

for modelo in seleccionados:

    datos = detalle[detalle["modelo"] == modelo]

    plt.plot(
        datos["fecha_excluida"],
        datos["MAE_cm"],
        marker="o",
        label=modelo
    )

plt.xticks(rotation=60)
plt.xlabel("Fecha de la observacion excluida")
plt.ylabel("MAE (cm)")
plt.title("Estabilidad del error predictivo")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "21_estabilidad_sensibilidad.png",
    dpi=300
)

plt.close()

print("\nAnalisis de sensibilidad completado.")
print("Tablas y graficas guardadas correctamente.")