# Resultados agregados del proyecto Titicaca

Selección preventiva de resultados de la investigación formativa UNAJ 2026-II. Los 10 CSV y 8 PNG proceden sin modificación del ZIP original `paar el articulo_titicaca.zip`. No son datos crudos ni predicciones individuales. Su publicación queda condicionada a la autorización de los titulares del proyecto y a la revisión de las condiciones de las fuentes.

## Contenido

- `tablas/`: métricas de validación y prueba, aporte de acumulados, correlaciones, validación temporal por ronda y resumen, contrastes estadísticos, sensibilidad resumida e importancia por permutación.
- `figuras/`: comparaciones de MAE/RMSE, aporte de acumulados, estabilidad por ronda, significación e importancia de variables.
- `SHA256SUMS.txt`: huellas de los archivos originales seleccionados, relativas a esta carpeta.

Los scripts originales generan los resultados en `resultados/`; esta subcarpeta es una copia de consulta, no una nueva ejecución. Los valores por ronda representan métricas agregadas, no observaciones individuales. Las barras de dispersión no deben interpretarse automáticamente como intervalos de confianza.

## Interpretación

El menor MAE en validación convencional corresponde a E3 Random Forest (8,17 cm); en validación expansiva a E2 Random Forest (8,01 cm); en prueba a E2 Regresión Lineal (6,03 cm). El modelo seleccionado en validación E3 Random Forest logra una reducción de MAE en prueba de 33,73 % frente a persistencia, sin significación tras Holm (p ajustado ≈ 0,0974). La comparación E1–E2 de regresión lineal sí resulta significativa (p ajustado ≈ 0,0025). No se demuestra una mejora adicional consistente por acumulados ni causalidad.

## Exclusiones

No se incluyen series originales, datasets derivados, predicciones, errores por observación, sensibilidad por fecha, gráficos de series/observaciones individuales ni modelos entrenados. No se extiende ninguna licencia del código a datos de terceros. Consultar `../../documentacion/fuentes_datos.md` y `../../documentacion/auditoria_licencias.md` para la procedencia y condiciones. La selección no equivale a una autorización legal de redistribución.
