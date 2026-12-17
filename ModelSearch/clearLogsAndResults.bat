for /d %%d in (SingleTesters\SingleTester?) do del "%%d\*.htm" /s
for /d %%d in (SingleTesters\SingleTester?) do del "%%d\*.png" /s
del /s SingleTesters\*-timeout.txt
del /s logs\zmq_agents\*.log
del /s logs\zmq_agents\*.txt