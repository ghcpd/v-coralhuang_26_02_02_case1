@echo off
setlocal
set ROOT=%~dp0
set VENV_PY=%ROOT%\.venv\Scripts\python.exe
if exist "%VENV_PY%" (
  "%VENV_PY%" -m unittest discover -s tests -v
) else (
  python -m unittest discover -s tests -v
)
endlocal
