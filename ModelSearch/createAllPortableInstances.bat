:: createAllPortableInstances.bat
call config.bat

@echo Make sure the source terminal is closed!
@timeout /T -1

ECHO Start of Loop

FOR /L %%i IN (1,1,%CORES%) DO (
  createPortableInstance.bat %%i
)


@echo Details: https://www.mql5.com/ru/blogs/post/748365
@timeout /T -1