# BioSim V31 · Página web interactiva de biodiésel

**Grupo 02 · Facultad de Ingeniería Química · UNAC**

Esta entrega contiene una **página web científica que ejecuta realmente el modelo cinético en Python**. Permite modificar las alimentaciones de trioleína y metanol, la temperatura, la presión y las dimensiones del reactor de flujo pistón (PFR), y presenta conversión, producción teórica de FAME, perfil axial y balance de materia. También muestra indicadores guardados de las simulaciones BASE y MEJORADO V31 en DWSIM, junto con el barrido de reflujo y el perfil térmico de DCOL-1.

**No ejecuta DWSIM dentro del navegador**. La pestaña *Resultados DWSIM* contiene datos de archivos nativos `.dwxmz` y capturas aportados por el grupo. Cambiar entradas solo recalcula el **PFR ideal en Python**, no el tren de separación.

## 1. Ejecutar la página en Windows (gratis; sin instalar librerías)

1. Descomprime el ZIP completo en una carpeta, por ejemplo `Escritorio/BioSim_V31_Web_Python`.
2. Haz **doble clic** sobre `INICIAR_EN_WINDOWS.bat`. Si prefieres VS Code, abre esa carpeta y ejecuta `python app.py` en su terminal.
3. La página abrirá automáticamente en Chrome o tu navegador predeterminado; también puedes entrar a **http://127.0.0.1:8765**.
4. En **Reactor PFR**, cambia el caudal de trioleína y el de metanol en kg/h, la temperatura, el diámetro interno y la longitud. Pulsa **Ejecutar simulación Python**. Los resultados también se actualizan después de cambiar los campos.
5. Revisa el perfil de conversión, el FAME teórico producido y el balance de materia. Usa **Descargar CSV** para guardar el perfil.
6. En **Resultados DWSIM**, consulta los dos estados nativos y los cuatro puntos de reflujo. Son referencias de simulaciones anteriores, **no una corrida nueva**.
7. En **Código Python**, haz clic en *Abrir código Python* para visualizarlo en una pestaña y en *Descargar .py* para obtener el archivo de origen.
8. Para detener el servidor, regresa a la terminal y pulsa **Ctrl + C** (o cierra la ventana de comandos iniciada por el `.bat`).

**IMPORTANTE**: no abras `web/index.html` con doble clic, porque la página necesita el servidor Python para calcular. Usa el `.bat` o `python app.py`.

La instalación de Python 3.14 y Git que ya realizaste es suficiente. Este servidor utiliza únicamente la biblioteca estándar de Python.

Si `8765` está ocupado, desde la terminal de VS Code utiliza:

```powershell
python app.py --port 8766
```

Y abre `http://127.0.0.1:8766`.

## 2. Ejecutar pruebas

En la terminal, desde la carpeta del proyecto:

```powershell
python -m unittest discover -s tests -v
```

Incluimos diez pruebas automatizadas que verifican el punto nominal V31, el método RK45, el balance de masa, temperatura, cambios de dimensiones, límites físicos y diferenciación de datos DWSIM. También se probó la API HTTP con cambios de temperatura y alimentaciones.

## 3. Versión Streamlit para Codex o publicación gratuita

Si prefieres que Codex trabaje con Streamlit (como ya venías haciendo), incluye la carpeta del proyecto en tu carpeta de VS Code. El archivo alternativo `streamlit_app.py` usa el **mismo motor Python `core/pfr.py`** y permite publicación en Streamlit Community Cloud.

Ejecución local de Streamlit (la instalación es gratuita):

```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

En un repositorio GitHub que incluya estos archivos, en Streamlit Community Cloud selecciona `streamlit_app.py`. **Esta entrega no está publicada en Internet y no tiene un enlace público**. Debes publicarla desde tu cuenta de GitHub/Streamlit si el profesor pide un enlace accesible externamente.

**Nota de comprobación:** la aplicación web `app.py` se probó en este entorno mediante servidor HTTP y navegador renderizado; el script alternativo `streamlit_app.py` superó comprobación de sintaxis, pero no se ejecutó aquí por no estar instalada la biblioteca `streamlit` en el entorno de generación.

## 4. Composición de los datos

- Caso BASE V31: conversión TG 83,105055 %, metanol fresco 32,5683 kg/h, FAME en producto 81,550134 kg/h.
- Caso MEJORADO V31: conversión TG 83,106550 %, metanol fresco 11,3768 kg/h, reciclado 21,193744 kg/h, FAME en producto 83,425906 kg/h.
- DCOL-1: reflujo nominal 1,00, 12 etapas, alimentación en etapa 6, condensador 13,0263 kW y rehervidor 18,2713 kW (magnitudes), recuperación nominal de MeOH 90 %.
- Cálculo Python en condiciones nominales del mejorado V31: **83,207967 %**, distinto de la conversión DWSIM porque son implementaciones y supuestos distintos.
- Los datos experimentales del estudio de cinética provienen de Encinar et al. (2022), *Catalysts*, 12(2), 146, DOI: https://doi.org/10.3390/catal12020146.

## 5. Hipótesis y advertencias científicas

La reacción es trioleína + 3 metanol → 3 oleato de metilo + glicerol.

Se utiliza una cinética ideal `r = k1(T) C_KOH C_TG C_MeOH` con concentración efectiva de catalizador fija, reactor isotérmico, caudal volumétrico constante y ausencia de resistencias de transferencia de masa. El caudal se estima con una densidad aparente constante, inicialmente calibrada con el caudal volumétrico nominal V31. Al cambiar la relación metanol/trioleína **no se recalculan densidad, NRTL ni equilibrio de fases**. El modelo es educativo, no de diseño industrial certificado.

El volumen se determina con el diámetro interior y la longitud de un cilindro `V = πD²L/4`; el tiempo espacial es `τ = V/Q`. Aumentar caudal puede reducir el tiempo espacial. El parámetro de presión se almacena para documentar condiciones, pero **no afecta** la conversión en este modelo cinético ideal.

Las composiciones de DWSIM guardadas corresponden a la separación con NRTL en la configuración V31; la página no recalcula esas operaciones al cambiar entradas. El FAME teórico de Python **no equivale** al FAME recuperado en producto orgánico DWSIM.

La comparación con DWSIM no constituye validación experimental integral. No exponer los archivos `.dwxmz` en un repositorio público sin la autorización del equipo.

## 6. Estructura de archivos

```text
BioSim_V31_Web_Python/
├── INICIAR_EN_WINDOWS.bat     ← doble clic para ejecutar
├── app.py                    ← servidor HTTP local con API Python
├── streamlit_app.py          ← alternativa Streamlit/Cloud
├── core/pfr.py               ← cinética, RK45 y balances
├── web/index.html            ← interfaz visual
├── web/style.css             ← diseño blanco, negro y grises
├── web/main.js               ← interactividad y gráficas Canvas
├── data/referencias_dwsim_v31.json
├── data/perfil_DCOL1_V31.csv
├── data/barrido_reflujo.csv
├── evidencias/*.dwxmz        ← originales de DWSIM; no se recalculan
├── tests/test_modelo.py
└── docs/                     ← capturas y guía
```

### Cómo aprovecharlo en Codex

Copia la carpeta de BioSim dentro de tu espacio `BioSim_V31_Proyecto` o ábrela como carpeta independiente. Dile a Codex: *«Lee `core/pfr.py` y `data/referencias_dwsim_v31.json`. Quiero incorporar el motor Python y la comparación nativa a mi aplicación Streamlit existente, conservando los valores guardados y sin sobrescribir los archivos DWXMZ originales. Ejecuta `python -m unittest discover -s tests -v` antes de integrar los cambios»*.

---

La página se entrega como aplicación local funcional y material de código fuente para revisión académica. No se afirma que un hosting público o un motor DWSIM en línea ya hayan sido implementados.
