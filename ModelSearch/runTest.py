# runTest.py
import os
import sys
import config
import zmq
import time
import mt5IniGenerator
import decodeNN
import shutil
import glob
import argparse
from datetime import date, timedelta


# --- argument parsing ---
parser = argparse.ArgumentParser(description="Run MT5 backtest for a given model")
parser.add_argument("netId", help="Model ID")
parser.add_argument("netFeatures", help="Model features string")
parser.add_argument("agentNumber", type=int, help="Agent number")
parser.add_argument("--no-orchestrator", action="store_true",
                    help="Skip notifying the test orchestrator at the end")
parser.add_argument("--future-backtest", action="store_true",
                    help="Running backtest on future data")
args = parser.parse_args()

netId = args.netId
netFeatures = args.netFeatures
agentNumber = args.agentNumber

destinationFilePattern=config.paths['expertsDir']+"\\NAS-scalp-NN"+str(agentNumber)
destinationFile=destinationFilePattern+".mq5"
destinationFileEx5=destinationFilePattern+".ex5"

# clean up old files
if os.path.exists(destinationFile):
    try:
        os.remove(destinationFile)
        print(f"[INFO] Old file {destinationFile} removed.")
    except Exception as e:
        print(f"[WARN] Could not remove {destinationFile}: {e}")
if os.path.exists(destinationFileEx5):
    try:
        os.remove(destinationFileEx5)
        print(f"[INFO] Old file {destinationFileEx5} removed.")
    except Exception as e:
        print(f"[WARN] Could not remove {destinationFileEx5}: {e}")


def move_timeout_file(base_dir,timeout_filename, destination_dir,destination_filename):
    """
    Finds 'timeout.txt' within a specific folder pattern and moves it.

    Args:
        base_dir (str): The base directory to start the search from (e.g., 'SingleTester1').
        destination_dir (str): The directory where 'timeout.txt' should be moved to.
    """
    
    # Construct the search pattern for the folder
    search_pattern = os.path.join(base_dir, "Tester" ,"Agent-127.0.0.1-????", "MQL5", "Files", timeout_filename)
    
    # Use glob to find paths matching the pattern
    found_files = glob.glob(search_pattern)

    if not found_files:
        print(f"timeout.txt not found in any matching directory under {base_dir}")
        return

    # Assuming there's only one such file or we only need to move the first one found
    source_file_path = found_files[0]

    # Define the destination path for the file
    destination_file_path = os.path.join(destination_dir, destination_filename)

    try:
        shutil.move(source_file_path, destination_file_path)
        print(f"Successfully moved '{source_file_path}' to '{destination_file_path}'")
    except Exception as e:
        print(f"Error moving file: {e}")
        print(f"Command to move '{source_file_path}' to '{destination_file_path}'")


def calculate_affinity_mask(agent_number):
    """
    Calculates the hexadecimal affinity mask for a given agent number.
    The mask assigns the process to a single CPU core, where the core
    number corresponds to the agent number.

    Args:
        agent_number (int): The unique identifier for the agent/server,
                            starting from 1.

    Returns:
        str: The hexadecimal representation of the affinity mask.
    """
    if agent_number < 1:
        # A core number must be 1 or greater
        raise ValueError("Agent number must be 1 or greater.")
    
    # The mask for core 'n' is 2^(n-1).
    # For example:
    # agent_number 1 -> 2^0 = 1 (binary 0001, hex 0x1)
    # agent_number 2 -> 2^1 = 2 (binary 0010, hex 0x2)
    # agent_number 3 -> 2^2 = 4 (binary 0100, hex 0x4)
    # ...
    affinity_value = 2**(agent_number - 1)
    
    # Convert the decimal value to a hexadecimal string.
    # The [2:] is used to remove the '0x' prefix from the hex() output.
    return hex(affinity_value)[2:]


def move_csv_to_brier(single_tester_number,target_dir):
    """
    Finds all CSV files within the log path for a specific SingleTester 
    (handling the variable agent number) and moves them to a 'brier' directory
    that is at the same level as the 'SingleTesters' folder.

    Args:
        single_tester_number (str or int): The number of the SingleTester (e.g., '1').
    """
    
    # 1. Define the base path pattern for finding the source files
    # This remains the same to target the correct log files.
    log_path_pattern = os.path.join(
        "SingleTesters", 
        f"SingleTester{single_tester_number}", 
        "Tester", 
        "Agent-127.0.0.1-*", 
        "MQL5", 
        "Files", 
        "*.csv"
    )
    
    # 2. Define the destination directory ('brier')
    # Use 'brier' directly. os.path.join() is used for robustness, 
    # but since it's a top-level folder, it's simply 'brier'.
    # This assumes the script is run from the same directory containing 'SingleTesters'.
    brier_dir = target_dir

    # 3. Create the 'brier' directory if it doesn't exist
    # os.path.abspath() can be helpful here to show the full path.
    os.makedirs(brier_dir, exist_ok=True)
    print(f"Ensuring destination directory exists: {os.path.abspath(brier_dir)}")

    # 4. Use glob to find all matching CSV files
    csv_files = glob.glob(log_path_pattern)

    if not csv_files:
        print(f"No CSV files found matching the pattern: {log_path_pattern}")
        return

    print(f"Found {len(csv_files)} CSV file(s). Moving them to '{brier_dir}'...")

    # 5. Iterate through the found files and move them
    for file_path in csv_files:
        try:
            # Get just the filename (e.g., 'log_data.csv')
            filename = os.path.basename(file_path)
            # Create the new full path
            destination_path = os.path.join(brier_dir, filename)
            
            # Move the file
            # If a file with the same name already exists in 'brier', it will be overwritten!
            shutil.move(file_path, destination_path)
            print(f"Moved: {filename}")
            
        except Exception as e:
            print(f"Error moving file {file_path}: {e}")

#EXECUTE THE TEST

# params for backtest in past or future
brier_dir=config.fileNames['brierScoreDir']
fromDate=config.simulationParameters['fromDate']
toDate=config.simulationParameters['toDate']
if args.future_backtest:
    brier_dir=config.fileNames['futureBacktestDir']
    fromDate=config.temporalSplits['future_start']
    #Calculates yesterday's date and returns it formatted as YYYY.MM.DD.
    toDate=(date.today() - timedelta(days=1)).strftime("%Y.%m.%d")
    

print("Build MQL5 for "+netFeatures)
#here we generate the expert file
#os.system('cmd /c "title AGENT '+str(agentNumber)+': '+netId+'"')
decodeNN.createExpert(netFeatures,netId,agentNumber)
print("Copy file")
os.system('cmd /c "copy /Y NAS-scalp-NN'+str(agentNumber)+'.mq5 '+destinationFile+'"')
#sleep to avoid a race condition with the compiler
time.sleep(3)
print("Compile")
os.system('cmd /c "MQL_compile.bat '+str(agentNumber)+'"')
#sleep to allow the compiler to finish and the ex5 file to be created
time.sleep(5)
print("Setup INI File")
mt5IniGenerator.generateIniFile(netId,agentNumber,fromDate,toDate)


print("Start server")
affinity_mask = calculate_affinity_mask(agentNumber)
#command=f"start startZeroMQServer.bat {agentNumber} {netId}"
command = f"start /affinity {affinity_mask} startZeroMQServer.bat {agentNumber} {netId}"
os.system(f'cmd /c "{command}"')


print("Start simulation")
os.system(f'cmd /c "MT5_test.bat {agentNumber}"')
timeout_file_name = f"{agentNumber}-timeout.txt"
timeout_base_path = os.path.join(config.fileNames['SingleTesterHeadDirName'], f"SingleTester{agentNumber}")
new_timeout_file_name = f"{agentNumber}-{netId}-timeout.txt"
move_timeout_file(timeout_base_path,timeout_file_name, config.fileNames['SingleTesterHeadDirName'], new_timeout_file_name)
timeout_file_path = os.path.join(config.fileNames['SingleTesterHeadDirName'], new_timeout_file_name)
if os.path.exists(timeout_file_path):
    print(f"The file '{timeout_file_name}' found: simulation timed out.")
else:
    print("can stop the server, simulation finished")
    #Note: in spite of timeout already included in the python script, 
    # the stop command hangs if the server is not there
    # so we send the stop command only if the don't find the 
    # timeout file generated by MT5    
os.system('cmd /c "python StopZeroMQServer.py "'+str(agentNumber))
print("Server stopped")

#allow previous zmq messages to finish
time.sleep(1)

# move the log files
move_csv_to_brier(agentNumber,brier_dir)

if not args.no_orchestrator:
    # NOTIFY THE TEST IS OVER
    print("Tell orchestrator to move on")
    context = zmq.Context()
    socketPort=config.socket['testOrchestratorPort']
    print("Connecting to the orchestrator...")
    socket = context.socket(zmq.REQ)  # Use REQ to send a request
    socket.connect(f"tcp://localhost:{socketPort}")
    #sleep in case connection takes time
    time.sleep(1)
    try:
        socket.send(str(agentNumber).encode('ascii'))
        reply = socket.recv()
        print(f"Received confirmation: {reply.decode('utf-8')}")
    except zmq.ZMQError as e:
        print(f"[ERROR] Failed to send completion message: {e}")
    finally:
        socket.close()
        context.term()
else:
    print("Skipping orchestrator notification (--no-orchestrator flag set)")
