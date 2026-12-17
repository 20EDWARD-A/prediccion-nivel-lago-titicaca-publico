# Documentación técnica de los diez scripts Python

**Proyecto:** Predicción del nivel del lago Titicaca mediante aprendizaje automático y variables climáticas acumuladas.  
**Universidad Nacional de Juliaca — Ingeniería de Software y Sistemas — Epistemología, 2026-II.**  
**Paso 24 | Revisión estática del código original.**

## 1. Alcance y estructura

Esta guía describe el comportamiento efectivo de los diez scripts del ZIP `paar el articulo_titicaca.zip`, sin modificar su código. Se verificó integridad de ambos ZIP, sintaxis mediante `ast.parse` y coincidencia byte a byte con el paquete de preparación pública. No se ejecutó de nuevo el entrenamiento ni se realizó instalación limpia en esta revisión. Los resultados de referencia proceden de los CSV archivados y de la ejecución de los autores; no son nuevas mediciones.

```text
codigo/          diez programas numerados
datos/           originales descargados por el usuario y CSV derivados
modelos/         paquetes joblib generados localmente
resultados/      CSV de evaluación y PNG
documentacion/   fuentes, licencias, diccionario y esta guía
requirements.txt
README.md
```

Cada programa calcula la raíz a partir de `__file__` mediante `pathlib.Path`. Los scripts 01–05 crean las carpetas de resultados cuando corresponde y el 05 crea modelos; los posteriores presuponen esas carpetas y las salidas de etapas anteriores. Los archivos existentes con el mismo nombre pueden sobrescribirse: conservar una copia de los resultados originales antes de reproducir.

## 2. Entorno y ejecución

Python 3.15.3 es la versión reportada por el autor en su terminal. Las versiones de paquetes son las registradas en `requirements.txt`, no una certificación de disponibilidad. Las dependencias directas son pandas, numpy, matplotlib, seaborn, scikit-learn, scipy, xgboost y joblib; pathlib pertenece a la biblioteca estándar. El resto del archivo de dependencias corresponde al entorno registrado. No sustituir versiones silenciosamente si falla la instalación: registrar el error y cualquier cambio.

En Windows PowerShell, desde la raíz de una copia del proyecto:

```powershell
python --version
python -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Instalación fallida' }
& $python -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependencias incompatibles' }
New-Item -ItemType Directory -Force datos,modelos,resultados | Out-Null
```

Obtener los dos originales según `documentacion/fuentes_datos.md`. Colocarlos en `datos/dahiti_titicaca.csv` (separador `;`, fecha `datetime`) y `datos/nasa_power_titicaca.csv` (12 líneas iniciales de metadatos, campos YEAR y DOY, indicador -999). Comprobar su identidad mediante SHA-256 cuando se disponga de la misma descarga. Una descarga actualizada puede variar respecto a la original.

```powershell
Get-FileHash datos/dahiti_titicaca.csv,datos/nasa_power_titicaca.csv -Algorithm SHA256
$env:MPLBACKEND = 'Agg'
Get-ChildItem codigo -Filter '*.py' | Sort-Object Name | ForEach-Object {
    & $python $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "Error en $($_.Name)" }
}
```

`Agg` evita que la llamada `plt.show()` del 01 detenga la ejecución por una ventana interactiva. Si se ejecuta gráficamente sin esta variable, cerrar la ventana para continuar. No cargar paquetes joblib de origen desconocido: pueden ejecutar código al deserializarse. Generarlos localmente mediante 05.

## 3. Flujo y dependencias

```mermaid
flowchart TD
    A[DAHITI + NASA POWER] --> S01[01 Exploración]
    A --> S02[02 Integración]
    S02 --> S03[03 Correlaciones]
    S02 --> S04[04 Variables y división]
    S04 --> S05[05 Entrenamiento]
    S04 --> S06[06 Prueba]
    S05 --> S06
    S04 --> S07[07 Validación temporal]
    S05 --> S07
    S06 --> S08[08 Estadística]
    S06 --> S09[09 Sensibilidad]
    S04 --> S10[10 Importancia]
```

El orden recomendado es 01–10. El 01 es diagnóstico y el 03 exploratorio: ninguno genera una entrada imprescindible para el 04. El 10 solo necesita las particiones de 04, no los modelos de 05. El 06 requiere también `metricas_validacion.csv`.

## 4. Diseño experimental común

| Escenario | Predictores |
|---|---|
| E0 | Persistencia: predicción del nivel futuro igual al actual, sin ajuste |
| E1 | Nivel actual |
| E2 | E1 + precipitación mensual, temperatura, humedad y viento |
| E3 | E2 + precipitación acumulada de 2 y 3 meses |

En E1–E3 se ajustan tres algoritmos a la variación futura `variacion_objetivo_m = nivel_objetivo_m - nivel_actual_m`. El nivel pronosticado se obtiene sumando la variación estimada al nivel observado actual. Se evalúa el nivel reconstruido (excepto el análisis de permutación, que evalúa la variación directamente). Para una misma observación, los errores de ambas representaciones son algebraicamente iguales si se usa el mismo nivel actual.

| Algoritmo | Parámetros explícitos de 05 |
|---|---|
| Regresión lineal | `LinearRegression()`; valores por defecto de la versión instalada |
| Random Forest | `n_estimators=200`, `max_depth=5`, `min_samples_leaf=3`, `random_state=42`, `n_jobs=1` |
| XGBoost | `n_estimators=150`, `max_depth=3`, `learning_rate=0.03`, `subsample=0.8`, `colsample_bytree=0.8`, `objective="reg:squarederror"`, `random_state=42`, `n_jobs=1` |

No se realiza búsqueda automatizada de hiperparámetros en estos programas. Se usa semilla 42 en las etapas estocásticas según el código. La selección inicial se hace por MAE de validación, no por prueba. MAE y RMSE están en metros en las tablas 05–07; las gráficas y análisis posteriores pueden convertir a centímetros multiplicando por 100. R² es adimensional. Mejora porcentual = 100 × (1 − MAE del modelo / MAE de la referencia); puede ser negativa.

## 5. Fichas de los programas

### 01 — `01_analisis_datos.py`

- **Objetivo:** diagnosticar calidad, fechas y cobertura de las fuentes originales.
- **Entradas:** ambos CSV originales en `datos/`.
- **Procedimiento:** lee DAHITI con `parse_dates`, NASA con `skiprows=12` y `na_values=-999`; convierte YEAR/DOY con `%Y%j`; imprime conteos, duplicados de fecha, faltantes, primeras filas y estadísticas descriptivas. Calcula cobertura mensual de `wse` en enero de 2003–diciembre de 2025 y pares contiguos con `shift(-1)`.
- **Dependencias:** pandas, matplotlib. **Salida:** `resultados/01_nivel_historico.png` (300 dpi), diagnóstico en consola.
- **Control:** no elimina duplicados ni corrige originales; los reporta. Los pares de nivel no necesariamente coinciden con los pares predictivos completos de 04, que exigen también predictores completos.

### 02 — `02_integracion_datos.py`

- **Objetivo:** integrar las series en una cuadrícula de 276 meses calendario.
- **Entradas:** ambos CSV originales. **Dependencias:** pandas, matplotlib.
- **Procedimiento:** agrupa por inicio de mes (`MS`); promedio de `wse` y `wse_u`, conteo de `wse`; suma de PRECTOTCORR, medias de T2M/RH2M/WS2M y conteo de PRECTOTCORR. Reindexa ambos al periodo común y los une por fecha. `nivel_disponible` indica nivel no nulo; `clima_completo` compara el conteo de precipitación con días del mes.
- **Salidas:** `datos/dataset_titicaca_integrado.csv`; `02_nivel_mensual.png`, `03_precipitacion_mensual.png`, `04_temperatura_mensual.png` en resultados.
- **Control:** 276 meses, 243 con nivel, 33 sin nivel. No interpola. `clima_completo` no verifica cada variable de forma independiente ni se usa como filtro explícito en 04. Promedio de incertidumbres no es incertidumbre propagada de la media. Una suma mensual puede ocultar faltantes; revisar cobertura si cambian los datos.

### 03 — `03_analisis_correlaciones.py`

- **Objetivo:** exploración de asociaciones lineales y retardos.
- **Entrada:** `datos/dataset_titicaca_integrado.csv`. **Dependencias:** pandas, matplotlib, seaborn.
- **Procedimiento:** ordena e impone frecuencia mensual; calcula diferencia del nivel con `diff()`; matriz Pearson entre nivel y cuatro variables climáticas; correlaciones entre clima desplazado 0–3 meses y variación contemporánea, descartando pares nulos. Diagrama de dispersión de precipitación del mes anterior frente a variación del nivel con recta descriptiva sin intervalo de confianza.
- **Salidas en resultados:** `matriz_correlacion.csv`, `correlaciones_retardos.csv`, `05_matriz_correlacion.png`, `06_correlaciones_retardos.png`, `07_dispersion_precipitacion_nivel.png`.
- **Control:** 16 combinaciones de variable/retardo; cada correlación puede tener distinto número de observaciones. Se usa toda la serie, incluso fechas posteriores al entrenamiento; es una exploración retrospectiva y una posible fuente de información indirecta para el diseño. No demuestra causalidad; no se debe usar como evidencia de selección independiente de variables.

### 04 — `04_variables_predictivas.py`

- **Objetivo:** construir las variables y particiones cronológicas.
- **Entrada:** `datos/dataset_titicaca_integrado.csv`. **Dependencias:** pandas, matplotlib.
- **Procedimiento:** ordena y fija frecuencia `MS`; suma móvil de lluvia de 2 y 3 meses con `min_periods` igual a la ventana, incluyendo el mes actual; `shift(-1)` para el nivel del mes siguiente; `MonthBegin(1)` para fecha objetivo; calcula variación futura. Selecciona columnas y elimina filas con faltantes mediante `dropna()`. Asigna conjunto por año de fecha objetivo: hasta 2018, 2019–2021 y desde 2022 (hasta 2025 en los datos).
- **Salidas en datos:** `dataset_titicaca_predictivo.csv`, `entrenamiento.csv`, `validacion.csv`, `prueba.csv`. En resultados: `08_precipitacion_acumulada.png`, `09_division_cronologica.png`.
- **Control:** 215 filas (166/28/21), 61 meses excluidos del conjunto integrado. No usar nivel futuro, variación futura ni fecha objetivo como predictores. La frecuencia calendario se impone antes de desplazar, evitando tratar observaciones separadas por meses ausentes como consecutivas. Todas las configuraciones usan la misma muestra completa E3; no representa todos los meses del lago.

### 05 — `05_entrenamiento_modelos.py`

- **Objetivo:** ajustar nueve modelos y compararlos con persistencia en validación.
- **Entrada:** `datos/dataset_titicaca_predictivo.csv`. **Dependencias:** pandas, numpy, matplotlib, joblib, scikit-learn, xgboost.
- **Procedimiento:** ordena por fecha objetivo, extrae entrenamiento y validación; ajusta tres algoritmos para cada E1–E3 a la variación futura. Evalúa el nivel reconstruido con MAE, RMSE y R². Reserva prueba; ordena por MAE y elige la primera configuración. Guarda nueve paquetes con modelo, variables y semilla.
- **Salidas:** `modelos/{experimento}_{modelo}.joblib`; `resultados/metricas_validacion.csv`, `predicciones_validacion.csv`, `10_comparacion_mae.png`, `11_comparacion_rmse.png`, `12_prediccion_validacion.png`.
- **Control:** diez configuraciones (incluyendo E0) y 28 predicciones por configuración. Referencia archivada: E3 Random Forest con MAE cercano a 8,17 cm. No seleccionar por el conjunto de prueba.

### 06 — `06_evaluacion_final.py`

- **Objetivo:** evaluación retrospectiva en la prueba reservada.
- **Entradas:** dataset predictivo, `resultados/metricas_validacion.csv` y nueve paquetes de 05. **Dependencias:** pandas, numpy, matplotlib, joblib, scikit-learn; xgboost requerido para deserializar sus modelos.
- **Procedimiento:** combina entrenamiento y validación (194 filas), separa prueba (21) y comprueba precedencia temporal con `assert`. Conserva la selección previa por MAE. Clona cada modelo de 05 y lo reajusta sobre desarrollo; predice prueba, calcula métricas y mejora frente a E0. Compara E2/E3 por algoritmo.
- **Salidas:** nueve `modelos/final_{experimento}_{modelo}.joblib`; `metricas_prueba.csv`, `predicciones_prueba.csv`, `aporte_precipitacion_acumulada.csv`, `13_mae_prueba.png`, `14_prediccion_final.png`, `15_aporte_variables_acumuladas.png` en resultados.
- **Control:** E3 RF seleccionado en validación: MAE 7,14 cm y mejora 33,73 % frente a E0 (10,77 cm). E2 regresión lineal: menor MAE observado en prueba, 6,03 cm, comparación retrospectiva y no selección anticipada. La figura 14 corresponde al modelo seleccionado, no necesariamente al de menor MAE de prueba. No reajustar parámetros en función de la prueba para presentar rendimiento independiente.

### 07 — `07_validacion_temporal.py`

- **Objetivo:** estabilidad en cinco rondas expansivas dentro de desarrollo.
- **Entradas:** dataset predictivo y nueve paquetes de 05. **Dependencias:** pandas, numpy, matplotlib, joblib, scikit-learn (y xgboost para sus paquetes).
- **Procedimiento:** excluye prueba, ordena 194 registros; `TimeSeriesSplit(n_splits=5)`; verifica que la última fecha de entrenamiento sea anterior a la primera de validación. Clona y reajusta nueve modelos por ronda; calcula métricas con E0. Agrupa por configuración con media de MAE/RMSE/R² y desviación estándar muestral del MAE (`std`).
- **Salidas en resultados:** `validacion_temporal_detalle.csv`, `validacion_temporal_resumen.csv`, `16_validacion_temporal.png`, `17_estabilidad_modelos.png`.
- **Control:** 50 filas de detalle y 10 de resumen. Tamaños entrenamiento: 34, 66, 98, 130 y 162; validación: 32 en cada ronda. E2 RF: MAE medio 8,01 cm; E3 RF 8,07 cm; E0 11,94 cm. Las rondas son de igual número de registros, no de igual duración calendario. Las barras muestran desviación entre rondas, no intervalos de confianza.

### 08 — `08_analisis_estadistico.py`

- **Objetivo:** contrastar errores absolutos emparejados en prueba.
- **Entrada:** `resultados/predicciones_prueba.csv`. **Dependencias:** numpy, pandas, matplotlib, scipy.
- **Procedimiento:** ordena fechas, comprueba ausencia de nulos y duplicados; calcula error absoluto en cm por modelo. Aplica Wilcoxon bilateral a diferencias de errores para siete comparaciones: E0/E3 RF, E1/E2 para cada algoritmo y E2/E3 para cada algoritmo. Si todas las diferencias son aproximadamente cero, fija W=0 y p=1. Ajuste de Holm mediante orden ascendente, multiplicación por número de hipótesis restantes, máximo acumulado y límite de 1. Significativo si p ajustado <0,05.
- **Salidas en resultados:** `pruebas_estadisticas.csv`, `errores_absolutos_prueba.csv`, `18_distribucion_errores.png`, `19_significancia_estadistica.png`.
- **Control:** 7 contrastes, 21 observaciones cada uno; solo E1/E2 regresión lineal significativo en el archivo original (p ajustado ≈0,0025). E0/E3 RF ≈0,0974; E2/E3 no significativos. La dependencia temporal y muestra pequeña limitan la inferencia; no significación no demuestra equivalencia ni ausencia de efecto.

### 09 — `09_analisis_sensibilidad.py`

- **Objetivo:** evaluar cuánto cambia el MAE al retirar una observación de prueba.
- **Entrada:** `resultados/predicciones_prueba.csv`. **Dependencias:** numpy, pandas, matplotlib.
- **Procedimiento:** ordena las fechas, comprueba más de una fila y ausencia de nulos; excluye sucesivamente una fecha, calcula MAE en cm de los diez modelos con las 20 restantes; resume mínimos, máximos, promedio, desviación, MAE original y rango. Calcula porcentaje de iteraciones con error menor que E0.
- **Salidas en resultados:** `sensibilidad_detalle.csv`, `sensibilidad_resumen.csv`, `20_analisis_sensibilidad.png`, `21_estabilidad_sensibilidad.png`.
- **Control:** 21 iteraciones, 210 filas de detalle, 10 de resumen. No hay reentrenamiento: no es validación cruzada leave-one-out. El rango de MAE de E2 regresión lineal es aproximadamente 1,08 cm; no es un intervalo de confianza.

### 10 — `10_importancia_variables.py`

- **Objetivo:** analizar importancia predictiva de los siete predictores E3.
- **Entradas:** `datos/entrenamiento.csv`, `datos/validacion.csv`. **Dependencias:** numpy (importado), pandas, matplotlib, scikit-learn.
- **Procedimiento:** ajusta un Random Forest nuevo con los parámetros de E3 (semilla 42), sobre 166 filas y objetivo de variación; usa `permutation_importance` con `scoring="neg_mean_absolute_error"`, 50 repeticiones, semilla 42 y `n_jobs=-1` para permutaciones. Convierte media y desviación a cm y ordena por importancia descendente.
- **Salidas en resultados:** `importancia_variables.csv`, `22_importancia_variables.png`.
- **Control:** 28 filas de validación, 7 importancias. Precipitación mensual ≈3,4988 cm de incremento medio del MAE, desviación ≈1,0369 cm. Las importancias negativas pequeñas no implican causalidad negativa; predictores correlacionados pueden repartir importancia. Las barras representan dispersión de permutaciones, no intervalos de confianza.

## 6. Inventario y controles de aceptación

Los nombres exactos de las salidas se detallan en las fichas anteriores. Se esperan 5 CSV procesados en `datos/`, 18 paquetes joblib (9 de validación y 9 finales), 14 CSV de resultados y 22 PNG. Los PNG se guardan a 300 dpi. La consola aporta diagnósticos que conviene conservar en un registro de ejecución.

| Comprobación | Referencia esperada |
|---|---|
| Meses integrados / con nivel | 276 / 243 |
| Filas predictivas / entrenamiento / validación / prueba | 215 / 166 / 28 / 21 |
| Configuraciones de validación y prueba | 10 cada una |
| Validación temporal | 50 filas de detalle, 10 de resumen |
| Contrastes Wilcoxon-Holm | 7 |
| Sensibilidad | 210 filas de detalle, 10 de resumen |
| Importancia | 7 filas |

Comparar resultados numéricos con los originales usando tolerancias explícitas, no exigir igualdad de imágenes o modelos binarios entre versiones de bibliotecas. Registrar diferencias, versión de Python, salida de `pip freeze`, sistema operativo, fecha de ejecución y hashes de entradas. Los modelos no incluyen versiones ni hashes de datos en el paquete joblib: conservar esa trazabilidad por separado. No se debe inferir reproducibilidad exacta a partir de que el programa termine sin error.

## 7. Riesgos, permisos y publicación

- Las series de entrada y las derivadas de DAHITI se mantienen excluidas preventivamente mientras se aclaran permisos. Los datos NASA POWER se obtienen directamente del proveedor siguiendo sus condiciones. Consultar `auditoria_licencias.md` y `fuentes_datos.md`.
- No subir predicciones individuales, modelos entrenados, entornos virtuales, claves de acceso ni datos originales sin revisión. Los archivos generados localmente deben permanecer ignorados por Git de acuerdo con el paquete preparado.
- El código no cuenta todavía con licencia MIT definitiva: requiere autorización de los titulares. La publicación pública es el paso 25, no realizado aquí.
- Las fechas de descarga, versión de productos y datum vertical requieren confirmación; el clima corresponde a un punto de referencia. Los meses faltantes limitan la cobertura. El pronóstico a un mes es retrospectivo y presupone disponibilidad de observaciones actuales; no se ha comprobado latencia operativa.
- La auditoría estática no sustituye una ejecución limpia independiente. No se modificaron scripts ni resultados científicos en el paso 24.

## 8. Integridad de los diez scripts originales

SHA-256 calculado directamente sobre los bytes de cada archivo. Los diez coinciden con la copia de preparación pública y pasan `ast.parse`.

| Archivo | Líneas | SHA-256 |
|---|---:|---|
| `01_analisis_datos.py` | 99 | `035df243d880212f0df89e66b2728d4a345f96e710b0a02668e746aa29efe2d1` |
| `02_integracion_datos.py` | 178 | `959ad48e0128963c316b86283d950467bec1affacea3b87524937c224fde8aa4` |
| `03_analisis_correlaciones.py` | 168 | `940fef2ff4fa00684185c062f94fbda807eeab61596827d8ba72607a18f7ffe6` |
| `04_variables_predictivas.py` | 193 | `0ca6941e71c923552a7dd7039bb9a1b8f01d6ba523c5330a67befb6629a9bb66` |
| `05_entrenamiento_modelos.py` | 305 | `70bf29a85c90cb4e4d63e44d7465ac648f253744455c6394379b19ad2c8b860f` |
| `06_evaluacion_final.py` | 342 | `676041fbe1ece2fa62b306a254d5459cdfff4c675334f57ca006f2910e91c4a3` |
| `07_validacion_temporal.py` | 230 | `9e414c0c20c9977129e59c9872d915151ac2690dd42e9985904346a39ae98ce1` |
| `08_analisis_estadistico.py` | 207 | `4895fbbb88ad0266fab188a66d2f3b4822d528a1d1642f0f44aebaec9829e737` |
| `09_analisis_sensibilidad.py` | 178 | `390e9390cb3e4941097a4eee762f78eca55ef9d7cec4820aaaf56b6bb2d00a98` |
| `10_importancia_variables.py` | 127 | `ff332abf9ddba8aad3363575275414d5b97bf108013b05e93e976de6cdcbb217` |

**Documentos asociados:** `Diccionario_variables_Titicaca.md`, `fuentes_datos.md`, `integridad_datos.csv`, `auditoria_licencias.md`, `licencia_codigo_PENDIENTE.md`.
