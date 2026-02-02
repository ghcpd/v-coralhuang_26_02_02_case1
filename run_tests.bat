@echo off
REM One-click test runner for Windows
REM Uses built-in unittest discovery to run tests under the ./tests directory

setlocal enableextensions
set PYTHONUTF8=1

REM Change directory to the location of this script
cd /d "%~dp0"

python -m unittest discover -s tests -p "test_*.py"

endlocal
