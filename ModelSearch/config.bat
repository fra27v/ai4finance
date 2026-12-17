@echo off
:: Default configurations
set terminalID=D0E8209F77C8CF37AD8BF550E51FF075
set CORES=8
set MT5ExePath=C:\Program Files\MetaTrader 5
set RoamingDir=%USERPROFILE%\AppData\Roaming
set SingleTesterBasePath=SingleTesters\SingleTester
set INSTANCEDIR=%RoamingDir%\MetaQuotes\Terminal\%terminalID%
set MQL5INSTANCEDIR=%INSTANCEDIR%\MQL5
set PATH=%PATH%;%MQL5INSTANCEDIR%\Libraries

:: Load local overrides if config_local.bat exists
:: example
:: set CORES=8
:: echo "check local config"
:: echo "%~dp0"
if exist "%~dp0\config_local.bat" (
	echo "local config found"
    call "%~dp0\config_local.bat"
)

@echo on