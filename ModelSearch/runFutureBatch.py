# runFutureBatch.py
import os
import subprocess
import config
from nnEncoding import getNetDetailsFromArchive
import shutil
from pathlib import Path

def copy_model_file(model_id: str, source_base_dir: str):
    """
    Constructs the source path for a single model ID and copies the
    corresponding .keras file to the current working directory.

    Args:
        model_id: The full model identifier (e.g., '49G110').
        source_base_dir: The path to the parent directory, provided as a string (e.g., 'neuralNetwoks').
    """
    # Ensure source_base_dir is converted to a Path object for safe manipulation
    base_dir = Path(source_base_dir)
    
    # 1. Determine the subfolder (first 3 characters)
    if len(model_id) < 3:
        print(f"Error: Model ID '{model_id}' is too short.")
        return
        
    group_folder = model_id[:3]
    
    # 2. Construct source and destination paths
    source_filename = f"{model_id}.keras"
    # Source path: neuralNetwoks/49G/49G110.keras
    source_path = base_dir / group_folder / source_filename
    
    # Destination path is simply the filename in the current directory
    destination_path = Path(source_filename)

    try:
        if source_path.is_file():
            # Use copy2 to copy the file and preserve metadata
            shutil.copy2(source_path, destination_path)
            print(f"Success: Copied {source_path.name}")
        else:
            print(f"Warning: Source file not found at '{source_path}'. Skipping.")
    except Exception as e:
        print(f"Error copying model {model_id}: {e}")

LIVE_LIST = "liveCandidates.txt"
AGENT_NUMBER = 1   # <- choose an idle agent number

FUTURE_BASE_DIR = config.fileNames['futureBacktestDir']

os.makedirs(FUTURE_BASE_DIR, exist_ok=True)

with open(LIVE_LIST, "r") as f:
    candidates = [x.strip() for x in f.readlines() if x.strip()]

# The empty minPerformCode.txt file signals no minimum performance filtering
minPerfFile = config.fileNames['minPerformCode']
try:
    # Opening with 'w' (write) mode automatically wipes all existing content.
    # The 'with' statement ensures the file is closed immediately afterwards.
    with open(minPerfFile, 'w', encoding='utf-8'):
        pass # No content is written, achieving the "empty" state.
    print(f"'{minPerfFile}' has been emptied.")
except IOError as e:
    print(f"Error accessing or emptying file '{minPerfFile}': {e}")

for netId in candidates:
    print(f"\n=== Running future backtest for {netId} ===")
    
    # Load indicators string
    details = getNetDetailsFromArchive(netId)
    netFeatures = details["Indicators"]  # or correct key depending on your CSV

    # Copy model file to current directory
    copy_model_file(netId, config.fileNames['generationsParentDirectory'])
    
    # Create folder for this model
    out_dir = os.path.join(FUTURE_BASE_DIR, netId)
    os.makedirs(out_dir, exist_ok=True)

    # Build command
    cmd = [
        "python", "runTest.py",
        netId,
        netFeatures,
        str(AGENT_NUMBER),
        "--no-orchestrator",
        "--future-backtest"
    ]

    print(" ".join(cmd))
    subprocess.call(cmd)
    print(f"=== Completed future backtest for {netId} ===\n")

os.system('cmd /c "python consolidateResults.py --future-backtest"')