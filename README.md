# Predicción del nivel del lago Titicaca mediante aprendizaje automático y variables climáticas acumuladas

Proyecto de investigación formativa — Epistemología 2026-II.

## Institución

Universidad Nacional de Juliaca (UNAJ).
Escuela Profesional de Ingeniería de Software y Sistemas.
Juliaca, Puno, Perú.

## Autores

| Autor | ORCID |
|---|---|
| Cristian Jeanpier Lupaca Yucra | [0009-0005-4957-7833](https://orcid.org/0009-0005-4957-7833) |
| Edward Angel Paricahua Quispe | [0009-0004-7953-9507](https://orcid.org/0009-0004-7953-9507) |
| Rodrigo Salvador Limachi Mamani | [0009-0006-3795-8265](https://orcid.org/0009-0006-3795-8265) |
| Luis Javier Condori Huarilloclla | [0009-0005-6043-3603](https://orcid.org/0009-0005-6043-3603) |
| Ander Jhoau Pacori Sucasaca | [0009-0005-3820-9808](https://orcid.org/0009-0005-3820-9808) |
| Sintya Camila Huahuacondori Ñaupa | [0009-0007-6545-5355](https://orcid.org/0009-0007-6545-5355) |

Autor de correspondencia: Edward Angel Paricahua Quispe.

## Objetivo

Evaluar la contribución de las variables climáticas mensuales y las precipitaciones acumuladas a la predicción del nivel del lago Titicaca del mes siguiente mediante algoritmos de aprendizaje automático.

## Fuentes de datos

- DAHITI: https://dahiti.dgfi.tum.de/en/181/water-level-altimetry/
- NASA POWER: https://power.larc.nasa.gov/data-access-viewer/
- Periodo de análisis mensual: 2003–2025.
- Coordenadas meteorológicas: -15.8715, -69.343.

## Metodología

Se compararon cuatro escenarios experimentales:

- E0: persistencia.
- E1: nivel actual del lago.
- E2: nivel actual y variables climáticas mensuales.
- E3: variables de E2 y precipitaciones acumuladas de dos y tres meses.

Los algoritmos evaluados fueron regresión lineal, Random Forest y XGBoost.

El conjunto predictivo contiene 215 registros: 166 de entrenamiento, 28 de validación y 21 de prueba. Se aplicaron cinco rondas de validación temporal expansiva.

## Resultados principales

| Indicador | Resultado |
|---|---|
| Mejor modelo en validación convencional | E3 Random Forest |
| MAE de validación de E3 Random Forest | 8.17 cm |
| MAE de prueba de E3 Random Forest | 7.14 cm |
| Reducción del MAE frente a persistencia | 33.73 % |
| Menor MAE observado en prueba | E2 Regresión Lineal: 6.03 cm |
| Mejor MAE promedio en validación expansiva | E2 Random Forest: 8.01 cm |
| Aporte del clima mensual en regresión lineal | p ajustado = 0.0025 |

Las variables climáticas mensuales mejoraron el rendimiento predictivo. No se demostró una mejora adicional estadísticamente significativa al incorporar precipitaciones acumuladas.

La importancia por permutación identificó la precipitación mensual como la variable de mayor importancia para el Random Forest evaluado. Este resultado no implica causalidad.

## Estructura del repositorio

- codigo/: diez scripts Python.
- datos/: ubicación local de los datos originales, no incluidos.
- documentacion/: diccionario de variables, documentación técnica y auditorías.
- modelos/: ubicación de los modelos generados localmente.
- resultados/publicables/tablas/: diez tablas de resultados agregados.
- resultados/publicables/figuras/: ocho figuras científicas.
- requirements.txt: dependencias computacionales.

## Reproducción de los experimentos

Entorno original reportado: Python 3.15.3.

1. Clonar el repositorio.
2. Crear y activar un entorno virtual.
3. Instalar las dependencias mediante python -m pip install -r requirements.txt.
4. Obtener los datos de DAHITI y NASA POWER respetando sus condiciones de uso.
5. Colocar los archivos originales en datos/.
6. Ejecutar los diez scripts en orden numérico desde la raíz del proyecto.
7. Comparar los resultados obtenidos con las métricas agregadas disponibles.

Consultar documentacion/Documentacion_tecnica_Titicaca.md para conocer los parámetros, dependencias y controles de aceptación.

La reproducción exacta depende de disponer de los mismos datos originales y versiones de las bibliotecas. No se ha certificado una instalación limpia independiente.

## Disponibilidad de datos y código

El repositorio contiene el código fuente, documentación técnica y una selección de resultados agregados.

No incluye los datos originales de DAHITI, conjuntos derivados con observaciones individuales, predicciones individuales ni modelos entrenados.

Las condiciones de redistribución de los datos deben respetarse. La disponibilidad pública del repositorio no implica automáticamente una licencia abierta de reutilización del código.

La autorización definitiva de publicación y la adopción de una licencia de software requieren confirmación de sus titulares.

## Documentación

- [Diccionario de variables](documentacion/Diccionario_variables_Titicaca.md)
- [Documentación técnica](documentacion/Documentacion_tecnica_Titicaca.md)
- [Auditoría de licencias](documentacion/auditoria_licencias.md)
- [Fuentes de datos](documentacion/fuentes_datos.md)
- [Resultados científicos](resultados/publicables/)

## Limitaciones

La disponibilidad irregular de observaciones altimétricas, el tamaño reducido del conjunto de prueba, la dependencia temporal y el análisis exploratorio sobre la serie completa limitan el alcance de las conclusiones.

## Inteligencia artificial

Se utilizó ChatGPT como apoyo en programación, documentación y redacción. La revisión, validación y responsabilidad científica corresponden a los autores.

## Referencia de DAHITI

Schwatke, C., Dettmering, D., Bosch, W., & Seitz, F. (2015). DAHITI – An innovative approach for estimating water level time series over inland waters using multi-mission satellite altimetry. Hydrology and Earth System Sciences, 19, 4345–4364. https://doi.org/10.5194/hess-19-4345-2015

## Repositorio

https://github.com/20EDWARD-A/prediccion-nivel-lago-titicaca-publico
