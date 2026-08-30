@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
    python "%~dp0main.py" -i
) else (
    python "%~dp0main.py" %*
)
