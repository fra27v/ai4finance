:: MT5_test.bat
@echo off

call config.bat

:: Set to "true" to enable logging, any other value to disable it.
set "ENABLE_LOGGING=false"

set "EX5_PATH=%SingleTesterBasePath%%1\MQL5\Experts\NAS-scalp-NN%1.ex5"
set "LOG_FILE=%SingleTesterBasePath%%1\mt5_test_%1.log"

if /I "%ENABLE_LOGGING%"=="true" (
    echo. >> "%LOG_FILE%"
    echo ---------------------------------------------------------------------- >> "%LOG_FILE%"
    echo Starting MT5 Test for instance %1 at %TIME% on %DATE% >> "%LOG_FILE%"
    echo ---------------------------------------------------------------------- >> "%LOG_FILE%"
    echo. >> "%LOG_FILE%"
    
    :: Log the current directory
    echo Current directory: %CD% >> "%LOG_FILE%"
    
    :: Log the contents of the Experts directory
    echo Listing contents of MQL5\Experts... >> "%LOG_FILE%"
    dir "%SingleTesterBasePath%%1\MQL5\Experts\*.ex5" >> "%LOG_FILE%" 2>&1
    echo. >> "%LOG_FILE%"
)

:CHECK_LOOP
if exist "%EX5_PATH%" (
    if /I "%ENABLE_LOGGING%"=="true" echo File found: %EX5_PATH% >> "%LOG_FILE%"
    goto LAUNCH_MT5
) else (
    if /I "%ENABLE_LOGGING%"=="true" echo Waiting for file: %EX5_PATH% >> "%LOG_FILE%"
    timeout /t 1 /nobreak >nul
    goto CHECK_LOOP
)

:LAUNCH_MT5
if /I "%ENABLE_LOGGING%"=="true" echo Launching MT5 terminal... >> "%LOG_FILE%"
start /wait "" "%SingleTesterBasePath%%1\terminal64.exe" /portable /config:NAS_MQL_Test%1.ini
if /I "%ENABLE_LOGGING%"=="true" echo MT5 terminal process finished. >> "%LOG_FILE%"