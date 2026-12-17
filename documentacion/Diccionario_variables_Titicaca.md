# Diccionario de variables — Lago Titicaca

Paso 23 · Proyecto de Epistemología, UNAJ · 2026-II

Fuente de la revisión: `paar el articulo_titicaca.zip`, archivos `datos/*.csv` y scripts `02_integracion_datos.py` y `04_variables_predictivas.py`. Se verificaron los encabezados, conteos y campos vacíos o con marcador -999. No se incluyen observaciones originales ni predicciones individuales.

## Inventario

| Archivo | Filas | Columnas | Campos faltantes |
|---|---:|---:|---|
| dahiti_titicaca.csv | 539 | 3 | 0 |
| nasa_power_titicaca.csv | 8401 | 6 | 0 |
| dataset_titicaca_integrado.csv | 276 | 11 | 33 en nivel y 33 en incertidumbre |
| dataset_titicaca_predictivo.csv | 215 | 12 | 0 |
| entrenamiento.csv | 166 | 12 | 0 |
| validacion.csv | 28 | 12 | 0 |
| prueba.csv | 21 | 12 | 0 |

## 1. DAHITI original

Separador `;`. Estación 181: https://dahiti.dgfi.tum.de/en/181/water-level-altimetry/ .

| Campo | Tipo lógico | Unidad | Definición |
|---|---|---|---|
| datetime | Fecha y hora | — | Momento de observación altimétrica. Zona horaria no especificada en el CSV. |
| wse | Real | m | Elevación de la superficie del agua; no equivale a profundidad. |
| wse_u | Real | m | Incertidumbre reportada del nivel; su interpretación metrológica precisa requiere consultar la documentación del producto. |

## 2. NASA POWER original

Separador coma; 12 líneas de metadatos antes del encabezado. Resolución diaria; 2003–2025; latitud −15.8715, longitud −69.343; tiempo solar local (LST). Marcador de ausencia: −999. Fuente: https://power.larc.nasa.gov/data-access-viewer/ .

| Campo | Tipo lógico | Unidad | Definición |
|---|---|---|---|
| YEAR | Entero | año | Año calendario. |
| DOY | Entero | día | Día ordinal del año, 1–365 o 366. |
| PRECTOTCORR | Real | mm/día | Precipitación corregida MERRA-2. |
| T2M | Real | °C | Temperatura del aire a 2 m. |
| RH2M | Real | % | Humedad relativa a 2 m. |
| WS2M | Real | m/s | Velocidad del viento a 2 m. |

## 3. Dataset mensual integrado

Generado por `02_integracion_datos.py`. Frecuencia mensual, enero de 2003 a diciembre de 2025. Las fechas representan el primer día del mes, no el instante de todas las observaciones.

| Campo | Tipo lógico | Unidad | Definición / transformación |
|---|---|---|---|
| fecha | Fecha | — | Primer día del mes. |
| nivel_lago_m | Real | m | Media aritmética mensual de wse; vacío si no hay observación. |
| incertidumbre_media_m | Real | m | Media mensual de wse_u; no es una incertidumbre propagada del promedio. |
| num_observaciones | Entero | conteo | Número de valores wse disponibles en el mes. |
| precipitacion_mm | Real | mm | Suma mensual de PRECTOTCORR diario. |
| temperatura_c | Real | °C | Media mensual de T2M. |
| humedad_pct | Real | % | Media mensual de RH2M. |
| viento_ms | Real | m/s | Media mensual de WS2M. |
| dias_clima | Entero | días | Conteo de valores diarios válidos de PRECTOTCORR. |
| nivel_disponible | Entero | 0/1 | 1 si nivel_lago_m no es nulo; 0 en otro caso. |
| clima_completo | Booleano | True/False | True si dias_clima coincide con el número de días del mes. Evalúa precipitación, no las demás variables por separado. |

## 4. Dataset predictivo y particiones

Generado por `04_variables_predictivas.py`. Los cuatro archivos tienen el mismo esquema. t indica el mes de origen y t+1 el siguiente mes calendario.

| Campo | Tipo lógico | Unidad | Función y definición |
|---|---|---|---|
| fecha | Fecha | — | Identificador temporal del mes t. |
| nivel_actual_m | Real | m | Predictor: nivel_lago_m en t. |
| precipitacion_mm | Real | mm | Predictor: precipitación mensual en t. |
| temperatura_c | Real | °C | Predictor: temperatura media en t. |
| humedad_pct | Real | % | Predictor: humedad media en t. |
| viento_ms | Real | m/s | Predictor: viento medio en t. |
| precipitacion_acum_2m | Real | mm | Predictor: suma de precipitación en t y t−1. |
| precipitacion_acum_3m | Real | mm | Predictor: suma de precipitación en t, t−1 y t−2. |
| nivel_objetivo_m | Real | m | Nivel observado en t+1; referencia para evaluación, no predictor. |
| variacion_objetivo_m | Real | m | Objetivo de regresión: nivel_objetivo_m − nivel_actual_m. |
| fecha_objetivo | Fecha | — | Primer día de t+1; criterio de división cronológica. |
| conjunto | Texto categórico | — | entrenamiento, validacion o prueba. No predictor. |

### Reglas de construcción

- Primero se ordena el calendario mensual completo; las sumas móviles requieren 2 o 3 meses respectivamente.
- El objetivo se construye con el desplazamiento de un mes hacia el futuro antes de eliminar filas faltantes. No se salta un mes ausente para crear un par.
- Se eliminan las filas con datos faltantes en las columnas seleccionadas. No se interpolan niveles. De 276 meses resultan 215 filas utilizables y 61 excluidas.
- La fecha objetivo determina las particiones: entrenamiento hasta 2018; validación 2019–2021; prueba desde 2022 hasta 2025.
- E0: persistencia; E1: nivel actual; E2: nivel actual y cuatro variables climáticas mensuales; E3: E2 y dos acumulados.
- Para evitar fuga temporal, nivel_objetivo_m, variacion_objetivo_m y fecha_objetivo no deben incorporarse a las entradas de los modelos. La variación es la etiqueta de entrenamiento.

## 5. Publicación y límites

El diccionario describe el esquema sin redistribuir los valores originales. Mantener los CSV de DAHITI y sus derivados fuera del repositorio público mientras no se resuelva su autorización. La versión exacta de los productos, las fechas de descarga y el datum vertical requieren confirmación documental. La revisión de faltantes se limita a campos vacíos y marcador −999; no constituye validación física de todas las observaciones.
