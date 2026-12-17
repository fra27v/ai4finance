# testOrchestrator.py
import pandas as pd
import numpy as np
import sys
import config
import orchestrateTestsLib as ot


targetGeneration=sys.argv[1]
# read from csv and set features array
netFile=targetGeneration+config.fileNames['rankedTrainingResultSuffix']
print("opening "+netFile)
expert_features = pd.read_csv(netFile, header=0)
expert_features=np.array(expert_features)

ot.run_tests(expert_features)