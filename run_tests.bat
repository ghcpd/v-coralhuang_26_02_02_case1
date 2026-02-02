@echo off
setlocal

REM One-click Windows test runner
set "REPO_ROOT=%~dp0"
set "PYTHONPATH=%REPO_ROOT%"

python -m unittest discover -s tests -p "test_*.py"
exit /b %ERRORLEVEL%
