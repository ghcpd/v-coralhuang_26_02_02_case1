@echo off
setlocal
set PYTHONUTF8=1
python -m unittest discover -s tests -p "test_*.py"
endlocal
