# Auditoría de licencias y reproducibilidad — 16/12/2026

Fuentes verificadas:
- https://dahiti.dgfi.tum.de/en/register/ (licencia CC BY 4.0 y términos restrictivos)
- https://dahiti.dgfi.tum.de/en/181/water-level-altimetry/ (registro necesario)
- https://power.larc.nasa.gov/docs/referencing/ (reconocimiento y notificaciones)
- https://registry.opendata.aws/nasa-power/ (acceso libre)
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository

Se examinó el ZIP `paar el articulo_titicaca.zip`: prueba CRC sin errores; 10 scripts analizados sintácticamente con ast.parse; rutas relativas al proyecto. No constituye una auditoría exhaustiva de seguridad, titularidad ni una ejecución limpia.
No se incluyen los 7 CSV de entrada y derivados, los 14 CSV de resultados ni las 22 figuras. Es una decisión conservadora para la publicación del repositorio, no una afirmación de que todo resultado agregado esté legalmente restringido. Los resultados agregados originales pueden evaluarse individualmente y los meteorológicos pueden compartirse con el reconocimiento y aviso correspondientes. Las series por fecha, observaciones y predicciones quedan excluidas.
Se propone MIT solo para código original y autorizado. No se concede licencia en esta copia. Deben comprobarse contribuciones y código de terceros antes de aplicar MIT.
El ZIP no contiene .git; no se inspeccionaron ramas, commits, etiquetas, releases, LFS ni secretos históricos. No cambiar la visibilidad del repositorio existente sin revisar estos elementos; se recomienda crear uno limpio a partir de esta copia, previa autorización.
Pendientes: confirmación DAHITI de redistribución; fecha y versión de los productos; autorización de titulares; instalación limpia; revisión de historial y credenciales; publicación efectiva; verificar acceso anónimo y actualizar URL y versión del repositorio en el artículo.
