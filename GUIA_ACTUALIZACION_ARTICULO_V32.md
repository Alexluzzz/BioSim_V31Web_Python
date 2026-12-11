# Actualizar la web BioSim y el PDF del artículo final

Esta carpeta contiene el sitio completo, su servidor Python y el `.bat` para Windows.

1. Extraiga el ZIP web.
2. Abra en VS Code la carpeta del repositorio **BioSim_V31_Web_Python** ya conectado a GitHub.
3. Copie **el contenido de esta carpeta** a la raíz de ese repositorio; reemplace los archivos, pero NO borre `.git`.
4. Verifique `documentos/articulo_v32.pdf` (ahora artículo con cuatro reflujos), `documentos/anexo_convergencia_v32.pdf` y `documentos/colab_v32.ipynb` (notebook coherente con los cuatro reflujos).
5. Realice Commit > Push. Render actualizará el mismo enlace si el autodespliegue está habilitado; si no, use Manual Deploy > Deploy latest commit.
6. Compruebe en el navegador las secciones Resultados DWSIM y Bibliografía/Documentos.

Para ejecución local en Windows: haga doble clic en `INICIAR_EN_WINDOWS.bat`. Debe tener Python 3.10+ instalado y disponer de un navegador. No se necesitan bibliotecas adicionales para la versión HTML local. El `.bat` no es un ejecutable EXE autónomo.

**Alcance:** BioSim ejecuta el PFR y el balance económico en Python; los resultados DWSIM expuestos son estados nativos previamente guardados o capturas etiquetadas.
