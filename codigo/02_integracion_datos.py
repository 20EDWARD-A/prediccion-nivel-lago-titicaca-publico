
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# 1. Definir carpetas
BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"

RESULTADOS.mkdir(exist_ok=True)

# 2. Cargar datos originales
lago = pd.read_csv(
    DATOS / "dahiti_titicaca.csv",
    sep=";",
    parse_dates=["datetime"]
)

clima = pd.read_csv(
    DATOS / "nasa_power_titicaca.csv",
    skiprows=12,
    na_values=-999
)

# 3. Convertir fechas climaticas
clima["fecha"] = pd.to_datetime(
    clima["YEAR"].astype(str)
    + clima["DOY"].astype(str).str.zfill(3),
    format="%Y%j"
)

# 4. Agrupar datos del lago por mes
lago_mensual = (
    lago.set_index("datetime")
    .resample("MS")
    .agg(
        nivel_lago_m=("wse", "mean"),
        incertidumbre_media_m=("wse_u", "mean"),
        num_observaciones=("wse", "count")
    )
)

# 5. Agrupar datos climaticos por mes
clima_mensual = (
    clima.set_index("fecha")
    .resample("MS")
    .agg(
        precipitacion_mm=("PRECTOTCORR", "sum"),
        temperatura_c=("T2M", "mean"),
        humedad_pct=("RH2M", "mean"),
        viento_ms=("WS2M", "mean"),
        dias_clima=("PRECTOTCORR", "count")
    )
)

# 6. Definir periodo comun
periodo = pd.date_range(
    "2003-01-01",
    "2025-12-01",
    freq="MS"
)

lago_mensual = lago_mensual.reindex(periodo)
clima_mensual = clima_mensual.reindex(periodo)

# 7. Integrar ambos datasets
integrado = lago_mensual.join(clima_mensual)

integrado.index.name = "fecha"

# 8. Identificar meses con observaciones
integrado["nivel_disponible"] = (
    integrado["nivel_lago_m"].notna().astype(int)
)

# 9. Verificar cobertura climatica
integrado["clima_completo"] = (
    integrado["dias_clima"] == integrado.index.days_in_month
)

# 10. Guardar dataset integrado
integrado.to_csv(
    DATOS / "dataset_titicaca_integrado.csv"
)

# 11. Mostrar resultados
print("\nDATASET INTEGRADO")
print("=" * 50)

print("Total de meses:", len(integrado))

print(
    "Meses con nivel observado:",
    integrado["nivel_lago_m"].count()
)

print(
    "Meses sin nivel observado:",
    integrado["nivel_lago_m"].isna().sum()
)

print(
    "Meses con clima completo:",
    integrado["clima_completo"].sum()
)

print("\nPrimeros registros:")
print(integrado.head(10).to_string())

print("\nValores faltantes:")
print(integrado.isna().sum())

# 12. Grafica del nivel mensual
plt.figure(figsize=(14, 6))
plt.plot(
    integrado.index,
    integrado["nivel_lago_m"],
    marker=".",
    markersize=4,
    color="steelblue"
)

plt.title("Nivel mensual del lago Titicaca (2003-2025)")
plt.xlabel("Año")
plt.ylabel("Nivel del lago (m)")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "02_nivel_mensual.png",
    dpi=300
)
plt.close()

# 13. Grafica de precipitacion mensual
plt.figure(figsize=(14, 6))
plt.bar(
    integrado.index,
    integrado["precipitacion_mm"],
    width=20,
    color="royalblue"
)

plt.title("Precipitacion mensual (2003-2025)")
plt.xlabel("Año")
plt.ylabel("Precipitacion acumulada (mm)")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "03_precipitacion_mensual.png",
    dpi=300
)
plt.close()

# 14. Grafica de temperatura mensual
plt.figure(figsize=(14, 6))
plt.plot(
    integrado.index,
    integrado["temperatura_c"],
    color="darkorange"
)

plt.title("Temperatura media mensual (2003-2025)")
plt.xlabel("Año")
plt.ylabel("Temperatura (°C)")
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTADOS / "04_temperatura_mensual.png",
    dpi=300
)
plt.close()

print("\nIntegracion finalizada correctamente.")
print("Dataset y graficas guardados.")
