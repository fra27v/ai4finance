# nnLoop.py
# Main calculation loop for neural network training and testing
import os
import config
import nnEncoding
import checkpoint
import verifyTraining

def changeTitle(title):
    os.system('cmd /c "title '+title+'"')  



changeTitle("MAIN CALCULATION LOOP")
# Main loop
# i is the current generation
i=-1

# --- RESUME LOGIC START ---
try:
    i = nnEncoding.get_current_generation() 
except FileNotFoundError:
    print("No generation file found")
    exit(1)
# Load the last completed step for the current generation i
# 'step' will be the step index (0-6) where the process should resume
try:
    current_step = checkpoint.load_current_step(i) 
except FileNotFoundError:
    current_step = 0 # Default to the start of the generation
# --- RESUME LOGIC END ---


totalGenerations=41


while i < totalGenerations:
    # Generate neural networks
    if current_step == 0:
        changeTitle("NN Sequencial " + str(i))
        # Save checkpoint BEFORE execution
        checkpoint.save_current_step(i, current_step) 
        doTraining = True
        while doTraining:
            os.system('cmd /c "' + config.paths['pythonCommandTrain'] + ' NN_sequencial.py ' + str(i) + '"')
            # Verify if restart is needed
            doTraining = verifyTraining.needs_restart()
        current_step = 1 # Move to the next step

    # Rank training results
    if current_step == 1:
        changeTitle("rankTrainingResults " + str(i))
        checkpoint.save_current_step(i, current_step)
        os.system('cmd /c "python rankTrainingResults.py ' + str(i) + '"')
        current_step = 2

    # Run tests
    if current_step == 2:
        changeTitle("Test Orchestrator " + str(i))
        checkpoint.save_current_step(i, current_step)
        # Run the test orchestrator
        os.system('cmd /c "python testOrchestrator.py ' + str(i) + '"')
        # move backtest results to main directory
        os.system('cmd /c "python consolidateResults.py ' + str(i) + '"')
        # Retry untested models
        os.system('cmd /c "python retryUntested.py --retry"')
        # move again backtest results to main directory after retry
        os.system('cmd /c "python consolidateResults.py"')
        # Purge untested backtest results to avoid blacklisting in next generation
        os.system('cmd /c "python retryUntested.py"')
        current_step = 3

    # Extract simulation results
    if current_step == 3:
        changeTitle("Simulation Results " + str(i))
        checkpoint.save_current_step(i, current_step)
        print("Get results")
        os.system('cmd /c "python simulationResults.py > '+config.fileNames['simulationResults']+'"')
        current_step = 4

    # Generate the next generation of neural networks
    if current_step == 4:
        changeTitle("Next Generation " + str(i))
        checkpoint.save_current_step(i, current_step)
        os.system('cmd /c "python nextGen.py ' + str(i) + '"')
        current_step = 5

    # Clean-up directory
    if current_step == 5:
        #exit(0) # TEMPORARY EXIT TO AVOID DELETING SIMULATION FILES DURING TESTING
        changeTitle("Purge Simulation Files " + str(i))
        checkpoint.save_current_step(i, current_step)
        os.system('cmd /c "python purgeSimulFiles.py ' + str(i) + '"')
        current_step = 6

    # Set minimum performance for next generation
    if current_step == 6:
        if (i > config.resultsSelection["phases"]["early"]["end"]):
            changeTitle("Set Minimum Performance " + str(i))
            checkpoint.save_current_step(i, current_step)
            os.system('cmd /c "python minPerformance.py"')
            current_step = 7 # This is the "End of loop steps" marker

    # --- ADVANCE GENERATION ---
    #exit(0)  # TEMPORARY EXIT TO AVOID INFINITE LOOP DURING TESTING
    i += 1
    current_step = 0 # Reset step for the new generation

changeTitle("END OF CALCULATION")
print("END OF CALCULATION")