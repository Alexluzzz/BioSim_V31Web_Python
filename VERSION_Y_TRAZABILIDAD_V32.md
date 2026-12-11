# Actualizaciones V32

* Portada: asesor completo proporcionado por el grupo.
* PFR: fórmula y conversión nominal sin cambios; sigue siendo modelo Python ideal.
* DWSIM: estados nominales V31 auditados en V32; residuos de energía y R1 separados por corrida.
* Economía: cargos V32 por equipo + tarifa convertida sin redondeo prematuro.
* Matriz: estados Comprobado, Documentado, Pendiente según profesor.
* NRTL: referencia Albuquerque 2019, tabla 4.12 p. 130, sin sobreatribuir validación.
* Documentos: artículo, matriz, Excel, Colab e informe V32 descargables.
* Ejecución: .BAT (Python requerido) y alojamiento web Render (no requiere Python en laptop del visitante).

* Corrección documental de la observación 7 (11/12/2026): DCOL-1 y R-1 documentados en cuatro DWXMZ: R = 0,80; 0,90; 1,00 y 1,10. Lectura XML, no reejecución DWSIM. Estado Documentado. Se sincronizan matriz CSV/JSON, PDF y Excel, sin modificar la cinética, los balances ni el motor.

## Evidencia de ejecucion en Google Colab — 11/12/2026
Se incorpora el IPYNB ejecutado aportado por el grupo. Se revisaron sus 15 celdas de codigo (contadores 11–25), sin salidas de excepcion, con 20 hashes cotejados y cuatro estados nativos auditados. El registro de entorno indica Python 3.13.18, NumPy 2.4.6, SciPy 1.16.3 y Pandas 2.2.3. El notebook conserva las salidas de ejecucion y se integra sin editar sus bytes. Esto documenta una ejecucion externa en Colab, no una instalacion desde cero con dependencias fijadas ni una nueva corrida DWSIM. El estado de la observacion 9 permanece Pendiente hasta completar o delimitar esas pruebas.


## Revisión editorial V33 — 11/12/2026
El motor y los datos científicos conservan su versión V32. Se actualizan el artículo descargable, la matriz y el informe: Colab externo, recálculo nominal y cotejo de 26 conexiones ya documentados. Instalación limpia de seis dependencias directas fijadas documentada en Windows; no se certifica validación experimental integral. Los archivos de `documentos/` mantienen las rutas V32 por compatibilidad. El DOI del depósito de datos y código es https://doi.org/10.5281/zenodo.25106646, reservado por el grupo al cierre editorial. Su registro público requiere publicar en Zenodo; el despliegue de esta revisión en Render debe confirmarse.
