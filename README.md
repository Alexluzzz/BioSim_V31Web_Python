# BioSim V32 — Grupo 02 / UNAC

Aplicación web gratuita con Python estándar, interfaz propia HTML/CSS/JS y soporte alternativo Streamlit. **Versión del portal V32; los datos nominales DWSIM provienen de estados V31 guardados y auditados en V32**.

## Portada

- Gilmar Alexis Avila Bejarano · ORCID: 0009-0003-8260-9564
- Flavia Valery Pineda Castro · ORCID: 0009-0000-7863-2647
- Eferson Vidal Yauri Altamirano · ORCID: https://orcid.org/0009-0007-8255-6721
- Asesor del artículo científico: **Dr. Raymundo Máximo del Carmen Carranza Noriega** · ORCID: 0000-0002-6231-3104 (nombre proporcionado por el grupo).

## Cambios respecto a BioSim V31.3

- Tarifa de electricidad **S/ 0,2740 / 3,472 S/USD = 0,0789170506912 USD/kWh**.
- Energía incremental equivalente **24,3625879307 kW**; costo eléctrico **1,9226235867 USD/h**.
- Ahorros parciales con precios 0,58 y 0,68 USD/kg: **10,3684464133** y **12,4875964133 USD/h**. No son ganancias netas.
- Cargas BASE/MEJORADO para auditar energía: 2,302605/20,573661 kW calor suministrado, 3,394261/21,665657 kW calor retirado, residuos energéticos −2,52e−7/+2,38e−7 kW.
- Errores de R-1 separados por corrida: **R=1,00: 0,000395841 kg/h** (nativo) y **R=0,90: 0,0000682412 kg/h** (captura); no son iteraciones sucesivas.
- Matriz de 14 correcciones versión V32: **8 Comprobado, 6 Documentado, 0 Pendiente**. No atribuye a estas pruebas validación experimental íntegra.
- Parámetros NRTL2 identificados bibliográficamente en Albuquerque (2019), tesis UFPE, Tabla 4.12, página impresa 130.
- Descargas académicas: artículo V33, matriz actualizada, Excel V32, informe de cierre V33 y notebook ejecutado V32. El suplemento con DWXMZ se entrega por separado.

## Abrir en cualquier laptop Windows

1. Extraer TODO el ZIP, manteniendo la estructura de carpetas.
2. Instalar gratuitamente **Python 3.10 o superior** en caso de no tenerlo (https://www.python.org/downloads/). No se necesita instalar paquetes Python de terceros para la interfaz HTML.
3. Hacer doble clic en **INICIAR_EN_WINDOWS.bat**.
4. Se abrirá el navegador local con un puerto libre. Cerrar la consola o presionar Ctrl+C para apagar el servidor.

Alternativa en VS Code o consola: `python app.py` (http://127.0.0.1:8765). Para otro puerto: `python app.py --port 8766`.

La aplicación web publicada en Render se abre sin instalar Python. **El archivo BAT no es un EXE autónomo**: requiere intérprete Python en la computadora. La página pública no ejecuta DWSIM y no acepta código arbitrario del navegador.

## Actualizar un repositorio GitHub existente sin cambiar su dirección

1. Hacer una copia de respaldo de `BioSim_V31_Web_Python` local.
2. Descomprimir este ZIP, copiar **su contenido interno** a la carpeta raíz del repositorio existente. Reemplazar archivos. Conservar intacta la carpeta oculta `.git`.
3. En VS Code > Source Control, revisar cambios, hacer `Commit` y `Sync Changes`/`Push`.
4. Render debe desplegar desde el nuevo commit (autodespliegue), o usar Manual Deploy > Deploy latest commit.
5. Abrir el mismo enlace de Render y confirmar que aparezca **BioSim V32 · artículo V33** y el asesor completo; probar `/api/health`, el PDF V33 y la sección de economía.

Si el repositorio conservaba archivos antiguos V31 como `data/economia_v31.json`, `data/matriz_14_correcciones_v31.csv` o `data/bibliografia_y_matrices_v31.json`, pueden borrarse tras comprobar que la versión V32 funciona. La copia de nuevos archivos no eliminará los antiguos por sí sola, pero el código de esta versión ya solo utiliza las rutas V32.

## Publicar un repositorio nuevo en Render (alternativa)

- Runtime: Python
- Build: `python -m compileall -q app.py core`
- Start: `python app.py --host 0.0.0.0 --sin-navegador`
- Plan Free, sujeto a disponibilidad y limitaciones actuales del proveedor.

## Metodología y límites

- El PFR se resuelve como modelo ideal con `core/pfr.py` y RK45; no recalcula el diagrama completo de DWSIM.
- Los datos DWSIM provienen de archivos BASE y MEJORADO **V31**; V32 corresponde a la auditoría documental/científica.
- La evaluación económica calcula escenarios de ahorro **parcial** con cargas nativas V31 auditadas en V32. Excluye CAPEX, VAN, TIR, certificación del biodiésel, operaciones comerciales y medición industrial real.
- La matriz conserva estados Comprobado/Documentado/Pendiente según dictamen.
- Datos experimentales LLE/VLE disponibles son parciales; la concordancia de modelos no constituye validación experimental integral.
- El Colab V32 descargable requiere su ZIP reproducible con datos nativos para ejecutar su auditoría completa; este ZIP web no contiene DWXMZ.

## Ejecutar pruebas

Desde la raíz, con Python 3.10+: `python -m unittest discover -s tests -v`.

**Estructura**: `app.py` servidor API, `web/` interfaz, `core/pfr.py` y `core/economia.py` cálculos, `data/` información nominal y matrices, `documentos/` archivos V32 públicos, `tests/` auditorías.

> ORCID de Eferson Vidal Yauri Altamirano: https://orcid.org/0009-0007-8255-6721 (proporcionado por el integrante).


## Revisión editorial V33 — 11/12/2026
El motor y los datos científicos conservan su versión V32. Se actualizan el artículo descargable, la matriz y el informe: Colab externo, recálculo nominal y cotejo de 26 conexiones ya documentados. Instalación limpia de seis dependencias directas fijadas documentada en Windows; no se certifica validación experimental integral. Los archivos de `documentos/` mantienen las rutas V32 por compatibilidad. El DOI del depósito de datos y código es https://doi.org/10.5281/zenodo.25106646, reservado por el grupo al cierre editorial. Su registro público requiere publicar en Zenodo; el despliegue de esta revisión en Render debe confirmarse.


## Contribuciones comunicadas (artículo V33)
- Gilmar Alexis Avila Bejarano: Ejecución del caso base en DWSIM y desarrollo de la página web BioSim.
- Flavia Valery Pineda Castro: Ejecución del modelo matemático en Google Colab.
- Eferson Vidal Yauri Altamirano: Ejecución del caso mejorado en DWSIM.
- Dr. Raymundo Máximo del Carmen Carranza Noriega: asesoramiento y auditoría técnica del artículo mediante observaciones y correcciones.
La aprobación editorial individual queda pendiente. El PDF se actualizó en la página 10.
