# Instalación limpia V33 — observación 9 comprobada

Fecha de la prueba: 11/12/2026; Windows 11; Python 3.13.17 de 64 bits. El grupo ejecutó el BAT en un entorno virtual nuevo, sin paquetes globales. Las seis dependencias directas fijadas coinciden; pip check no encontró conflictos. Se registraron también las versiones transitivas resueltas.

Resultados: 20/20 SHA-256, seis scripts con código de retorno 0, 58 pruebas PFR, cuatro estados de reflujo guardados auditados y 6/6 pares NRTL cotejados. La minimización LLE reproduce MAE 0,02979397 y 0,01787342; el máximo residuo de igualdad de actividades fue 6,23×10⁻⁶ en Windows (5,65×10⁻⁶ en la corrida local anterior). Los balances y el ahorro operativo parcial permanecen iguales a los valores publicados.

El ZIP original de evidencias es el aportado por el grupo. SHA-256: bbd01b828ebe067b8c0f58b19288d52cbe60d45072707f49204b82dbf0031a79

El JSON generado conserva una nota histórica genérica sobre necesidad de verificación externa; el resultado ESTADO_FINAL.txt y los registros de instalación/versiones documentan que esa prueba se completó. No se altera el JSON ni el código científico.

La observación 9 se considera Comprobado en alcance numérico; matriz: 8 Comprobado, 6 Documentado, 0 Pendiente. No implica validación experimental integral ni ejecución del motor DWSIM por Python. Los dos casos nominales recalculados en DWSIM por el grupo ya fueron cotejados. El recálculo independiente de todo el barrido, la historia completa de iteraciones, DOI, autoría y decisiones de publicación no se certifican.
