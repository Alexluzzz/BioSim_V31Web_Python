@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title BioSim V32 - Grupo 02 - UNAC
echo ================================================================
echo  BIOSIM V32 - SIMULADOR DE BIODIESEL
 echo  Universidad Nacional del Callao - Grupo 02
 echo ================================================================
if not exist "app.py" (
  echo ERROR: No se encontro app.py. Extraiga primero todo el ZIP.
  pause
  exit /b 1
)
where py >nul 2>&1
if not errorlevel 1 (
  echo Iniciando BioSim con Python Launcher de Windows...
  py -3 app.py --port 0
  goto :done
)
where python >nul 2>&1
if not errorlevel 1 (
  echo Iniciando BioSim con Python...
  python app.py --port 0
  goto :done
)
echo.
echo No se encontro Python en esta computadora.
echo Instale Python 3.10 o superior desde https://www.python.org/downloads/
echo Luego vuelva a ejecutar este archivo.
pause
exit /b 1
:done
echo.
echo El servidor se ha detenido. Presione cualquier tecla para cerrar.
pause >nul
