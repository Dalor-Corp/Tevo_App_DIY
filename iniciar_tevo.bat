@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.11 -m venv .venv 2>nul || (
    python -c "import sys; sys.exit(sys.version_info[:2] != (3,11))" || goto falta
    python -m venv .venv || goto fallo
  )
)
if not exist .venv\instalado (
  .venv\Scripts\python -m pip install -r requirements.txt || goto fallo
  echo ok>.venv\instalado
)
.venv\Scripts\python tevo.py %* || goto fallo
exit /b
:falta
echo Instala Python 3.11 y agregalo al PATH.
:fallo
pause
exit /b 1
