taskkill /F /IM terminal64.exe
forfiles /P "SingleTesters" /S /M ?-timeout.txt /C "cmd /c del /Q @path"
timeout /t 3 /nobreak
taskkill /F /IM metatester64.exe
taskkill /F /IM metaeditor64.exe