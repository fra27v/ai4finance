import os
import sys
import config
import argparse


"""
Input:
- generation number
Output:
- MT5 backtest file in main backtest directory
"""

# --- argument parsing ---
parser = argparse.ArgumentParser(description="Get all backtest files from SingleTesters")
parser.add_argument("--future-backtest", action="store_true",
                    help="Running backtest on future data")
args = parser.parse_args()

SingleTesterBasePath=config.fileNames['SingleTesterHeadDirName']

print("Get simulations from "+SingleTesterBasePath)

#Move all results in the main directory
destinationDir=config.paths['simulationsDir']
if args.future_backtest:
    destinationDir=config.fileNames['futureBacktestDir']

listDirs=[f.name for f in os.scandir(SingleTesterBasePath) if ( f.is_dir() )]
for terminalDir in listDirs:
    print(terminalDir)
    commandHtm='MOVE /Y '+SingleTesterBasePath+'\\'+terminalDir+'\\*.htm '+destinationDir
    os.system('cmd /c "'+commandHtm+'"')
    print(commandHtm)
    commandPng='MOVE /Y '+SingleTesterBasePath+'\\'+terminalDir+'\\*.png '+destinationDir
    os.system('cmd /c "'+commandPng+'"')
    print(commandPng) 

