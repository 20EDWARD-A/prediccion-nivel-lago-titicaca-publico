# Predicción del nivel del lago Titicaca mediante aprendizaje automático y variables climáticas acumuladas

Proyecto final de Epistemología — Ingeniería de Software y Sistemas, Universidad Nacional de Juliaca, 2026-II.

## Pregunta de investigación

¿La incorporación de variables climáticas acumuladas mejora la predicción del nivel del lago Titicaca respecto al uso exclusivo de registros históricos? Se evalúa también su aporte incremental frente al clima mensual.

## Datos y metodología

Se integran observaciones altimétricas DAHITI ([lago Titicaca](https://dahiti.dgfi.tum.de/en/181/water-level-altimetry/)) y datos diarios [NASA POWER](https://power.larc.nasa.gov/data-access-viewer/) (latitud -15.8715, longitud -69.343). El clima representa un punto de referencia, no toda la cuenca. Periodo: 2003–2025. De 276 meses, 243 tienen nivel observado; se obtienen 215 pares predictivos completos, sin interpolar niveles faltantes.

Se predice la variación del nivel del siguiente mes y se suma al nivel actual. División por fecha objetivo: entrenamiento hasta 2018 (166), validación 2019–2021 (28), prueba 2022–2025 (21). Se emplea validación temporal expansiva de cinco rondas sobre desarrollo y semilla 42.

| Experimento | Variables |
|---|---|
| E0 | Persistencia: nivel actual como pronóstico |
| E1 | Nivel actual |
| E2 | E1 + precipitación, temperatura, humedad y viento mensuales |
| E3 | E2 + precipitación acumulada de 2 y 3 meses |

Algoritmos: regresión lineal, Random Forest (200 árboles, profundidad 5, mínimo 3 muestras por hoja), XGBoost (150 árboles, profundidad 3, tasa 0.03, subsample y colsample_bytree 0.8). Métricas: MAE, RMSE y R².

## Resultados

| Configuración | MAE en prueba (cm) |
|---|---:|
| E0 Persistencia | 10.77 |
| E3 Random Forest (seleccionado en validación) | 7.14 |
| E2 Regresión lineal (menor error observado en prueba) | 6.03 |

El modelo seleccionado previamente reduce el MAE observado en 33.73% frente a persistencia. E2 Random Forest obtiene el menor MAE promedio en validación temporal (8.01 cm). La comparación E1–E2 en regresión lineal es significativa bajo Wilcoxon bilateral con corrección Holm (p ajustado 0.0025). No se detecta mejora significativa de E3 respecto de E2. La importancia por permutación en validación destaca la precipitación mensual (3.50 cm de incremento medio del MAE de variación). Estos resultados no prueban causalidad ni ausencia de efecto hidrológico.

## Estado de esta copia

Paquete de preparación, no publicado ni licenciado todavía. No subir hasta confirmar titularidad, autorización de los autores y revisión del historial Git. No incluye CSV, PNG ni modelos generados. La licencia MIT es únicamente una propuesta para código propio; no se extiende a datos de terceros.

## Estructura

```text
codigo/          # 10 scripts Python
datos/           # Vacío: obtener insumos de sus proveedores
documentacion/   # Diccionario, fuentes e integridad
modelos/         # Se generan localmente
resultados/      # Se generan localmente
requirements.txt # Dependencias registradas
README.md
```

## Reproducción en Windows PowerShell

El entorno reportado es Python 3.15.3. La disponibilidad de las versiones exactas y la instalación limpia aún deben comprobarse.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Obtener los datos de sus proveedores y colocarlos en `datos/dahiti_titicaca.csv` y `datos/nasa_power_titicaca.csv`. Consultar `documentacion/fuentes_datos.md` y `documentacion/integridad_datos.csv`. El archivo DAHITI usa separador punto y coma; NASA POWER contiene 12 líneas de metadatos antes del encabezado CSV. No redistribuir archivos sin verificar los permisos correspondientes.

Ejecutar desde la raíz del proyecto, en orden:

```powershell
$python = '.\.venv\Scripts\python.exe'
Get-ChildItem codigo -Filter '*.py' | Sort-Object Name | ForEach-Object {
    & $python $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "Error en $($_.Name)" }
}
```

Los scripts generan datasets procesados, modelos y resultados. No cargar archivos joblib de fuentes no confiables.

## Limitaciones y reproducibilidad

Muestra de prueba pequeña (21 observaciones), meses faltantes, observaciones irregulares, posible dependencia temporal de errores y representatividad espacial limitada del clima. Las rondas temporales contienen igual número de registros, no necesariamente igual duración calendario. El pronóstico retrospectivo a un mes supone disponibilidad de los datos del mes actual; no se ha validado su latencia operativa. La selección inicial se conserva y los resultados de prueba de otros modelos son comparativos. La instalación limpia, la revisión bibliográfica y los permisos de redistribución están pendientes de confirmación.

## Referencias de datos

- Schwatke et al. (2015). DAHITI. https://doi.org/10.5194/hess-19-4345-2015
- NASA POWER. https://power.larc.nasa.gov/

## Autoría y transparencia

Completar nombres, correos institucionales y ORCID de los integrantes antes de publicar. Se utilizó ChatGPT como apoyo para programación, revisión e interpretación; los integrantes ejecutaron los programas y deben verificar los resultados. Completar la declaración de IA según las exigencias del curso. La licencia del código debe ser acordada por los autores; las condiciones de los datos son independientes.


## Documentación técnica (pasos 23 y 24)

- [Diccionario de variables](documentacion/Diccionario_variables_Titicaca.md)
- [Guía de los diez scripts y reproducción](documentacion/Documentacion_tecnica_Titicaca.md)

Paquete de preparación: publicación y licencia del código aún pendientes de autorización.
