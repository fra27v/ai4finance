import sys
import os
import config
import nnEncoding
import shutil
import decodeNN

netId=sys.argv[1]

if __name__ == '__main__':
    print("get features for "+netId)
    features=nnEncoding.getFeaturesFromArchive(netId)
    if not bool(features):
        print("Net features not found: exit program")
        exit(1)
    print("Features for network "+netId+": "+features)

    print("Build MQL5 for "+features)
    decodeNN.createExpert(features,netId,0)
    print("Copy file as "+netId+".mq5")
    os.system('cmd /c "copy /Y NAS-scalp-NN'+'0'+'.mq5 '+config.expertName+'.mq5'+'"')
    print(f"Copy file as {netId}.keras as {config.expertName}.keras")
    sGeneration=netId.split(config.fileNames['generationDirectorySuffix'])[0]
    sourceFile=os.path.join(config.fileNames['generationsParentDirectory'],sGeneration+config.fileNames['generationDirectorySuffix'],f"{netId}.keras")
    destinationFile = f"{config.expertName}.keras"
    if os.path.exists(sourceFile):
        shutil.copy2(sourceFile, destinationFile)
