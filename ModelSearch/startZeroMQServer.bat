title ZeroMQ Agent %1 %2
::set PYTHONFAULTHANDLER=1
::set PYTHONMALLOC=debug
python ZeroMQServer.py %1 %2
::python ZeroMQServer.py %1 %2 1>> "%~dp0logs\zmq_agents\server_%1_%2_stdout.txt" 2>> "%~dp0logs\zmq_agents\server_%1_%2_stderr.txt"
exit