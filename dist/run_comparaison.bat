@echo off
rem Batch pour lancer comparaison.py depuis le même dossier que ce .bat ou depuis le dossier parent
setlocal enableextensions

rem Se placer dans le dossier du script
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

set "TARGET1=%SCRIPT_DIR%comparaison.py"
set "TARGET2=%SCRIPT_DIR%..\comparaison.py"

if exist "%TARGET1%" (
    goto :run_target
)

if exist "%TARGET2%" (
    set "TARGET=%TARGET2%"
    goto :run_target
)

echo Fichier comparaison.py introuvable dans "%SCRIPT_DIR%" et dans le dossier parent.
pause
exit /b 2

:run_target
if not defined TARGET set "TARGET=%TARGET1%"

:run_python
where python >nul 2>&1
if %ERRORLEVEL%==0 (
    python "%TARGET%"
    set "RC=%ERRORLEVEL%"
    goto :after
)

py -3 "%TARGET%" 2>nul
set "RC=%ERRORLEVEL%"
goto :after

:after
if "%RC%" NEQ "0" (
    echo Le script a renvoyé le code %RC%.
)
pause
endlocal
exit /b %RC%
