@echo off
echo Cleaning up ports 9001 to 9008...

FOR /L %%P IN (9001,1,9008) DO (
    FOR /F "tokens=5" %%T IN ('netstat -ano ^| findstr ":%%P"') DO (
        echo Terminating PID %%T on port %%P
        taskkill /PID %%T /F >nul 2>&1
    )
)

echo Cleanup complete.
