# Fuentes, condiciones y recuperación de datos

Revisión: 2026-12-16.

## DAHITI
Producto 181, altimetría: https://dahiti.dgfi.tum.de/en/181/water-level-altimetry/
Registro y términos: https://dahiti.dgfi.tum.de/en/register/
Licencia declarada CC BY 4.0; términos adicionales limitan el uso comercial.
Obtener mediante cuenta propia y respetar sus condiciones. Guardar como `datos/dahiti_titicaca.csv`.
Encabezado del archivo original: `datetime;wse;wse_u`; separador punto y coma.
Referencia: Schwatke, C., Dettmering, D., Bosch, W., & Seitz, F. (2015). DAHITI – An innovative approach for estimating water level time series over inland waters using multi-mission satellite altimetry. Hydrology and Earth System Sciences, 19, 4345–4364. https://doi.org/10.5194/hess-19-4345-2015
La exportación local incluye fechas fuera del intervalo analítico. No sustituir la serie original silenciosamente.

## NASA POWER
Portal: https://power.larc.nasa.gov/data-access-viewer/
Guía: https://power.larc.nasa.gov/docs/referencing/
Obtener datos diarios en LST, punto latitud -15.8715, longitud -69.343, 2003-01-01 a 2025-12-31.
Variables PRECTOTCORR, T2M, RH2M, WS2M; conservar encabezado de metadatos (12 líneas antes del encabezado YEAR,DOY,PRECTOTCORR,T2M,RH2M,WS2M).
Guardar como `datos/nasa_power_titicaca.csv`.
La fecha original de descarga y versión exacta no se acreditan con el encabezado disponible. Registrar la fecha y versión de nuevas descargas, sin presentarlas como las originales.
Reconocimiento: datos del proyecto NASA Langley Research Center POWER, financiado por NASA Earth Science Division.
NASA POWER solicita notificar publicación y redistribución: larc-power-project@mail.nasa.gov.

## Reproducción
Comparar SHA-256 de los dos insumos con `integridad_datos.csv` (hashes del ZIP original). Diferencias pueden indicar cambios de formato o revisiones del proveedor; documentar y evaluar su efecto.
Ejecutar los scripts 01–10 según README. La instalación limpia con las versiones declaradas sigue pendiente.
