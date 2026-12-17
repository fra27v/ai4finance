:: createPortableInstance.bat
@echo off
call config.bat

@set BASEDIR="%MT5ExePath%"
@set SINGLETESTER="%SingleTesterBasePath%%1"

REM === Create new portable folder for this instance ===
mkdir %SINGLETESTER%
copy /Y %BASEDIR%\*.exe %SINGLETESTER%\*.exe

REM === Link MQL5 subfolders (shared across instances) ===
mkdir %SINGLETESTER%\MQL5
mklink /j %SINGLETESTER%\MQL5\Experts    %MQL5INSTANCEDIR%\Experts
mklink /j %SINGLETESTER%\MQL5\Scripts    %MQL5INSTANCEDIR%\Scripts
mklink /j %SINGLETESTER%\MQL5\Include    %MQL5INSTANCEDIR%\Include
mklink /j %SINGLETESTER%\MQL5\Indicators %MQL5INSTANCEDIR%\Indicators
mklink /j %SINGLETESTER%\MQL5\Libraries  %MQL5INSTANCEDIR%\Libraries

REM === Copy Profiles (so each instance can have own charts/templates) ===
xcopy %MQL5INSTANCEDIR%\Profiles %SINGLETESTER%\MQL5\Profiles /I/E/D/Y

REM === Copy config and bases from main instance ===
xcopy %INSTANCEDIR%\config %SINGLETESTER%\config /I/E/Y
xcopy %INSTANCEDIR%\bases  %SINGLETESTER%\bases  /I/Y
xcopy %INSTANCEDIR%\bases\Custom %SINGLETESTER%\bases\Custom /I/E/D/Y

REM === Copy accounts.dat for login persistence ===
copy /Y %INSTANCEDIR%\config\accounts.dat %SINGLETESTER%\config\accounts.dat

@echo Portable instance %1 created successfully.
@set "BASEDIR="
@set "SINGLETESTER="
