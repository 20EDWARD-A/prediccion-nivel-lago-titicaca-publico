
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# 1. Ubicacion de las carpetas
BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"

RESULTADOS.mkdir(exist_ok=True)

# 2. Cargar los datasets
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

# 3. Convertir las fechas de NASA POWER
clima["fecha"] = pd.to_datetime(
    clima["YEAR"].astype(str)
    + clima["DOY"].astype(str).str.zfill(3),
    format="%Y%j"
)

# 4. Analizar la calidad de los datos
for nombre, df, fecha in [
    ("DAHITI", lago, "datetime"),
    ("NASA POWER", clima, "fecha")
]:
    print("\n" + "=" * 50)
    print(nombre)
    print("=" * 50)

    print("Total de registros:", len(df))
    print("Fecha inicial:", df[fecha].min())
    print("Fecha final:", df[fecha].max())
    print("Fechas duplicadas:", df[fecha].duplicated().sum())

    print("\nValores faltantes:")
    print(df.isnull().sum())

    print("\nPrimeros cinco registros:")
    print(df.head())

    print("\nEstadisticas descriptivas:")
    print(df.describe())

# 5. Verificar la cobertura mensual
mensual = (
    lago.set_index("datetime")["wse"]
    .resample("MS").mean()
    .reindex(pd.date_range(
        "2003-01-01", "2025-12-01", freq="MS"
    ))
)

print("\nCOBERTURA MENSUAL")
print("Meses posibles:", len(mensual))
print("Meses con datos:", mensual.count())
print("Meses sin datos:", mensual.isna().sum())

pares = mensual.notna() & mensual.shift(-1).notna()
print("Pares de meses consecutivos:", pares.sum())

# 6. Primera grafica cientifica
plt.figure(figsize=(14, 6))

plt.scatter(
    lago["datetime"],
    lago["wse"],
    color="steelblue",
    s=10,
    label="Nivel observado"
)

plt.title("Variacion historica del nivel del lago Titicaca")
plt.xlabel("Año")
plt.ylabel("Elevacion de la superficie del agua (m)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

# 7. Guardar la grafica en alta resolucion
plt.savefig(
    RESULTADOS / "01_nivel_historico.png",
    dpi=300
)

plt.show()

print("\nAnalisis finalizado correctamente.")