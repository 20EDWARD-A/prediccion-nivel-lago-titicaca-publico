
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon

# Rutas del proyecto
BASE = Path(__file__).resolve().parents[1]
RESULTADOS = BASE / "resultados"

# Cargar predicciones
df = pd.read_csv(
    RESULTADOS / "predicciones_prueba.csv",
    parse_dates=["fecha_objetivo"]
)

df = df.sort_values("fecha_objetivo")

assert not df.isna().any().any(), "Existen datos faltantes"
assert not df["fecha_objetivo"].duplicated().any()

real = df["nivel_objetivo_m"]

# Calcular errores absolutos en centimetros
modelos = [
    c for c in df.columns
    if c not in ["fecha_objetivo", "nivel_objetivo_m"]
]

errores = pd.DataFrame()
errores["fecha_objetivo"] = df["fecha_objetivo"]

for modelo in modelos:
    errores[modelo] = abs(real - df[modelo]) * 100

# Comparaciones experimentales
comparaciones = [
    ("E0_Persistencia", "E3_Random_Forest"),
    ("E1_Regresion_Lineal", "E2_Regresion_Lineal"),
    ("E1_Random_Forest", "E2_Random_Forest"),
    ("E1_XGBoost", "E2_XGBoost"),
    ("E2_Regresion_Lineal", "E3_Regresion_Lineal"),
    ("E2_Random_Forest", "E3_Random_Forest"),
    ("E2_XGBoost", "E3_XGBoost")
]

resultados = []

for referencia, propuesta in comparaciones:

    error_ref = errores[referencia]
    error_prop = errores[propuesta]

    diferencia = error_ref - error_prop

    if np.allclose(diferencia, 0):
        estadistico, p = 0.0, 1.0
    else:
        estadistico, p = wilcoxon(
            diferencia,
            alternative="two-sided"
        )

    mae_ref = error_ref.mean()
    mae_prop = error_prop.mean()

    mejora = (
        (mae_ref - mae_prop) / mae_ref * 100
        if mae_ref > 0 else np.nan
    )

    resultados.append({
        "referencia": referencia,
        "propuesta": propuesta,
        "observaciones": len(diferencia),
        "MAE_referencia_cm": mae_ref,
        "MAE_propuesta_cm": mae_prop,
        "mejora_pct": mejora,
        "estadistico_W": estadistico,
        "p_valor": p
    })

tabla = pd.DataFrame(resultados)

# Correccion de Holm por comparaciones multiples
p_values = tabla["p_valor"].to_numpy()
orden = np.argsort(p_values)
n = len(p_values)

ajustados = np.maximum.accumulate(
    p_values[orden] * (n - np.arange(n))
)

p_holm = np.empty(n)
p_holm[orden] = np.minimum(ajustados, 1)

tabla["p_ajustado_holm"] = p_holm

tabla["significativo"] = np.where(
    tabla["p_ajustado_holm"] < 0.05,
    "Si",
    "No"
)

# Mostrar resultados
print("\nANALISIS ESTADISTICO")
print("=" * 100)
print("Observaciones de prueba:", len(df))
print("Nivel de significancia: 0.05")
print("Prueba: Wilcoxon bilateral")
print("Correccion: Holm")

print("\nRESULTADOS")
print(tabla.round(4).to_string(index=False))

# Guardar resultados
tabla.to_csv(
    RESULTADOS / "pruebas_estadisticas.csv",
    index=False
)

errores.to_csv(
    RESULTADOS / "errores_absolutos_prueba.csv",
    index=False
)

# Grafica 18: distribucion de errores
seleccionados = [
    "E0_Persistencia",
    "E1_Random_Forest",
    "E2_Random_Forest",
    "E3_Random_Forest"
]

etiquetas = [
    "E0 - Persistencia",
    "E1 - Random Forest",
    "E2 - Random Forest",
    "E3 - Random Forest"
]

plt.figure(figsize=(12, 6))

plt.boxplot(
    [errores[m] for m in seleccionados],
    tick_labels=etiquetas,
    patch_artist=True,
    boxprops=dict(facecolor="lightblue"),
    medianprops=dict(color="red", linewidth=2)
)

plt.title("Distribucion de errores absolutos en prueba")
plt.ylabel("Error absoluto (cm)")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "18_distribucion_errores.png",
    dpi=300
)

plt.close()

# Grafica 19: significancia estadistica
nombres = [
    f"{r}\nvs. {p}"
    for r, p in comparaciones
]

colores = [
    "seagreen" if p < 0.05 else "steelblue"
    for p in tabla["p_ajustado_holm"]
]

plt.figure(figsize=(13, 8))

plt.barh(
    nombres,
    tabla["p_ajustado_holm"],
    color=colores
)

plt.axvline(
    0.05,
    color="red",
    linestyle="--",
    label="Nivel de significancia = 0.05"
)

plt.xlabel("Valor p ajustado por Holm")
plt.title("Significancia estadistica de las comparaciones")
plt.xlim(0, 1.05)
plt.gca().invert_yaxis()
plt.legend()
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "19_significancia_estadistica.png",
    dpi=300
)

plt.close()

print("\nAnalisis estadistico finalizado correctamente.")
print("Tablas y graficas guardadas.")
