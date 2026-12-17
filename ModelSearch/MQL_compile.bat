:: MQL_compile.bat
call config.bat

@echo off

:: Set to "true" to enable logging, any other value to disable it.
set "ENABLE_LOGGING=false"

set "LOG_FILE=%SingleTesterBasePath%%1\MQL5_compile_%1.log"
set "EXPERT_MQ5=%SingleTesterBasePath%%1\MQL5\Experts\NAS-scalp-NN%1.mq5"
set "EXPERT_EX5=%SingleTesterBasePath%%1\MQL5\Experts\NAS-scalp-NN%1.ex5"

set LOG_PATH=%SingleTesterBasePath%%1\MQL5\Experts\NNExpertCompile%1.log

REM Remove old log if exists
if exist "%LOG_PATH%" del "%LOG_PATH%"


if /I "%ENABLE_LOGGING%"=="true" (
    echo.
    echo ----------------------------------------------------------------------
    echo Starting MQL5 compilation for instance %1 at %TIME% on %DATE%
    echo ----------------------------------------------------------------------
    echo.
    echo [Compile] MQ5 file to compile: "%EXPERT_MQ5%"
    echo [Compile] Log will be saved to "%LOG_FILE%" and "%LOG_PATH%"
)

REM Remove old log file if it exists, to ensure a clean log for each run
if exist "%LOG_FILE%" del "%LOG_FILE%"

REM Call MetaEditor and redirect its output to the log file.
REM The /log parameter is not needed here as we are redirecting the output ourselves.

start /wait "" "%MT5ExePath%\metaeditor64.exe" /compile:"%MQL5INSTANCEDIR%\Experts\NAS-scalp-NN%1.mq5" /log:"%LOG_PATH%" >>"%LOG_FILE%" 2>&1

REM Add a final status check and log the existence of the .ex5 file
if /I "%ENABLE_LOGGING%"=="true" (
    echo. >>"%LOG_FILE%"
    echo ---------------------------------------------------------------------- >>"%LOG_FILE%"
    echo [Compile] Final Status Check >>"%LOG_FILE%"
    echo ---------------------------------------------------------------------- >>"%LOG_FILE%"
)

if exist "%EXPERT_EX5%" (
    if /I "%ENABLE_LOGGING%"=="true" (
        echo [Compile] SUCCESS: The EX5 file was created. >>"%LOG_FILE%"
        echo [Compile] Final check: The file "%EXPERT_EX5%" exists. >>"%LOG_FILE%"
    )
    exit /b 0
) else (
    if /I "%ENABLE_LOGGING%"=="true" (
        echo [Compile] ERROR: The EX5 file was NOT created. >>"%LOG_FILE%"
        echo [Compile] Final check: The file "%EXPERT_EX5%" does not exist. >>"%LOG_FILE%"
    )
    exit /b 1
)
