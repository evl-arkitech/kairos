@echo off
setlocal
cd /d "%~dp0"

REM Ensure Ollama is running in the background for live local neural chat
where ollama >nul 2>&1
if %errorlevel% equ 0 (
    tasklist | findstr -i "ollama" >nul 2>&1
    if %errorlevel% neq 0 (
        start /min "" ollama serve
        timeout /t 1 >nul
    )
)

if "%~1"=="" (
    python "%~dp0main.py" -i
) else (
    python "%~dp0main.py" %*
)
