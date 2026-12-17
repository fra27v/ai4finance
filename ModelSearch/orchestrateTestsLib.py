# orchastrateTestsLib.py
import zmq
import config
import time
import subprocess
import shutil
import os

"""
Input:
- generation number
- Ranked results of neural network training and test in file: str(generation)+config.fileNames['rankedTrainingResultSuffix']
Output:
- MT5 Results file through runTest.py: (network ID).htm

"""


def replySocket(msg):
	print("SENDING:")
	print(msg)

"""
Find the number of a free core
"""
def getFreeCore(coresUsage):
    """Finds the index of a free core."""
    for core_id, is_used in coresUsage.items():
        if not is_used:
            return core_id
    return -1


"""
Launch a simulation on an independent thread
"""
def launchTester(coreId,nnIndex,coresUsage,expert_features,processes):
	coresUsage[coreId]=True
	netId, netFeatures, *_ = expert_features[nnIndex]
	print("Test "+str(nnIndex)+" for network "+netId)
	print("launch tester "+str(coreId))
	command = f"python runTest.py {netId} {netFeatures} {coreId}"
	print(command)
	try:
		process = subprocess.Popen(command, shell=True)
		processes[coreId] = process  # Track process
	except Exception as e:
		print(f"Error launching test: {e}")
		coresUsage[coreId] = False


def cleanup_processes(processes):
    """Terminates and cleans up any remaining subprocesses."""
    for core_id, process in processes.items():
        if process.poll() is None:
            print(f"Terminating lingering process on core {core_id}")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print(f"Forcing termination of process on core {core_id}")
                process.kill()
    print("-------- ALL PROCESSES CLEANED UP --------")

def start_agent_server(server_id, agentProcessesArray):
    """
    Start the server process for the given server_id and store it in the processes dict.
    """
    cmd = ["startZeroMQServer.bat", str(server_id)]
    proc = subprocess.Popen(cmd, shell=True)
    agentProcessesArray[server_id] = proc
    print(f"Started server {server_id} (PID: {proc.pid})")

def is_agent_process_alive(server_id, agentProcessesArray):
    """
    Check if the process corresponding to server_id is alive.
    """
    proc = agentProcessesArray.get(server_id)
    if proc is None:
        return False
    return proc.poll() is None  # True if process is still running

def monitor_agent_servers(agentProcessesArray, restart_dead=True):
	"""
	Continuously monitor the server processes.
	Logs failures and optionally restarts them.
	"""
	try:
		for server_id in list(agentProcessesArray.keys()):    
			if not is_agent_process_alive(server_id, agentProcessesArray):
				print(f"Server {server_id} has stopped.")
				if restart_dead:
					print(f"Restarting server {server_id}...")
					start_agent_server(server_id, agentProcessesArray)
	except Exception as e:
		print("Monitoring stopped by user.")

def run_tests(expert_features):
	"""Run tests on the expert features."""
	# Number of cores available
	cores=config.systemVars['cores']

	context = zmq.Context()
	socket = context.socket(zmq.REP)
	port=config.socket['testOrchestratorPort']
	socket.bind(f"tcp://*:{port}")

	testsExecuted=0
	#counter for the expert features array
	nnCounter=0
	# Dictionary to track core usage
	coresUsage = {i: False for i in range(1, cores + 1)}
	# Dictionary to track running processes
	processes = {}  # {core_id: process}
	#zmqServerAgentProcesses = {}  # {core_id: process}

	nbTests=config.simulationParameters['numberOfTests']
	nbNN=len(expert_features)
	print("Max "+str(nbNN)+" networks in the generation")
	if nbNN<nbTests:
		nbTests=nbNN
	print("Testing "+str(nbTests)+" networks")

	#prepare the test agents
	i=0
	print("Copy networks files")
	while (i<nbTests):
		netId, *_ = expert_features[i]		
		netGeneration=netId.split("G")[0]
		sourceNNFile=os.path.join(config.fileNames['generationsParentDirectory'], netGeneration+config.fileNames['generationDirectorySuffix'],netId+".keras")
		shutil.copy2(sourceNNFile, '.')
		print("Copy "+netId)
		i+=1

	#initial run
	i=0
	while (i<cores and i<nbTests):
		launchTester(i+1,nnCounter,coresUsage,expert_features,processes)
		nnCounter+=1
		time.sleep(3) #give time to the test agent to be triggered and avoid disconnection from one of the terminals
		i+=1
	keepActive=i<nbTests

	while keepActive:

		# Check if any subprocess has finished independently
		for core_id, process in list(processes.items()):
			if process.poll() is not None:  # Process has finished
				print(f"Process on core {core_id} finished.")
				coresUsage[core_id] = False
				testsExecuted += 1
				del processes[core_id]  # Remove finished process
		
		# Wait for next request from client (ZMQ)
		try:
			message = socket.recv(zmq.NOBLOCK)  # Non-blocking receive
			coreReleased = int(message.decode("utf-8"))
			print(f"Core {coreReleased} released via message.")
			coresUsage[coreReleased] = False
			testsExecuted += 1
			socket.send(b"ACK")  # Send acknowledgment back to agent
		except zmq.Again:
			pass  # No message received, continue checking

		# Check if all tests are done
		if testsExecuted >= nbTests and not any(processes.values()):
			print("All tests completed.")
			keepActive = False
		else:
			freeCore = getFreeCore(coresUsage)
			if freeCore != -1 and nnCounter < nbTests:
				launchTester(freeCore, nnCounter,coresUsage,expert_features,processes)
				nnCounter += 1

		time.sleep(1)  # Avoid high CPU usage in the loop

	print("-------- TEST OVER --------")
	cleanup_processes(processes)
	time.sleep(15)
	#cleanup_processes(zmqServerAgentProcesses)
	#kill metatester processes
	command="cleanupTesters.bat"
	os.system('cmd /c "'+command+'"')
	print("-------- TESTERS PROCESSES CLEANED UP --------")
	print("Stop residual ZMQ Servers")
	i=0
	while (i<cores):
		os.system('cmd /c "python StopZeroMQServer.py "'+str(i+1))
		i+=1