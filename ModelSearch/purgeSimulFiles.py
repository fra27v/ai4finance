import pandas as pd
import numpy as np
import os
import sys
import re
import config
import nnEncoding
import glob
import shutil
import datetime

def move_score_files(base_dir="."):
    # Create destination folder
    scores_dir = os.path.join(base_dir, config.fileNames['scoresDir'])
    os.makedirs(scores_dir, exist_ok=True)

    # Find all matching files
    score_files = glob.glob(os.path.join(base_dir, "scored_results_G*.csv"))

    for f in score_files:
        dest = os.path.join(scores_dir, os.path.basename(f))
        try:
            shutil.move(f, dest)
            print(f"Moved {f} → {dest}")
        except Exception as e:
            print(f"Failed to move {f}: {e}")

currentGenerationNumber=int(sys.argv[1])
nextGenerationNumber=currentGenerationNumber+1

blacklist = [] #this will be used to avoid testing again the same networks

seedFileNext=str(nextGenerationNumber)+"Gseed.csv"
expert_features= {}
seed_data = pd.read_csv(seedFileNext, header=0)
seed_features = seed_data.copy()
seed_features=np.array(seed_features)
i=0
totFeatures=len(seed_features)
print("getting old seeds from "+seedFileNext)
while i<totFeatures:
    #print("old seed: "+seed_features[i,0])
    id=seed_features[i,0]
    expert_features[id]=seed_features[i,1:]
    print(id)
    i+=1

simulationsDir=config.paths['simulationsDir']
simulationsArchiveDir=config.paths['simulationsDirArchive']

#remove simulations not in the list of seeds for next generation
for file in os.listdir(simulationsDir):
    if file.endswith(".htm"):
        resultSearch = re.search('(.+)\\.htm', file)
        if resultSearch:
            nnName = resultSearch.group(1)
            if not (nnName in expert_features):
                blacklist.append(nnName)
                command="MOVE /Y "+simulationsDir+"\\"+nnName+".* "+simulationsArchiveDir
                os.system('cmd /c "'+command+'"')
                command="MOVE /Y "+simulationsDir+"\\"+nnName+"-*.* "+simulationsArchiveDir
                os.system('cmd /c "'+command+'"')

os.system('cmd /c "del /Q /F *.keras"')
#archive current generation working files
command="MOVE /Y "+str(currentGenerationNumber)+"G*.csv "+config.fileNames['archiveTrainingFilesDir']
os.system('cmd /c "'+command+'"')

#move score files to a dedicated folder
move_score_files()

#track the blacklist in a file
blacklistfilename=config.fileNames['blacklist']
with open(blacklistfilename, "a") as blacklistfile:  # "a" mode appends data
    # Write a header with the current generation and timestamp
    blacklistfile.write(f"# GENERATION {currentGenerationNumber} at {datetime.datetime.now().isoformat()}\n")
    for blacklisted in blacklist:
        features=nnEncoding.getFeaturesFromArchive(blacklisted)
        if bool(features):
            blacklistfile.write(f"{features}\n")