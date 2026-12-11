# Actualización BioSim V32 — artículo V33
1. Descomprimir el ZIP sobre una copia del repositorio GitHub (conservar .git y configuración de Render).
2. Ejecutar `python -m unittest discover -s tests -v` y `python app.py`.
3. Revisar Resultados DWSIM, matriz y descargas de artículo, Excel, Colab e informe.
4. Commit y push; revisar deploy de Render. No se ha realizado publicación remota.
5. El motor y las rutas V32 se conservan; el manuscrito editorial descargado es V33. La portada y las descargas indican V33, y `/api/health` informa `"articulo":"V33"`. La ruta nueva `/documentos/Articulo_Biodiesel_Grupo02_V33.pdf` sirve el mismo PDF que la ruta histórica.
