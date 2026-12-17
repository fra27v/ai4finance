import sys
import config

import nnEncoding
import evolution


def addIndicator(aIndicators,newIndicatorIndex):
	newIndicators=aIndicators.copy()
	changed=False
	changed=not(newIndicatorIndex in newIndicators)
	if changed:
		newIndicators.append(newIndicatorIndex)
	return(changed,newIndicators)


id=sys.argv[1]
netDetails=nnEncoding.getNetDetailsFromArchive(id)
print(netDetails)

nextGenerationNumber=nnEncoding.get_current_generation()
features=netDetails['Indicators']

shape=netDetails['Model']
attention=netDetails['Attention']

nextPopulationFile=str(nextGenerationNumber)+config.fileNames['populationFileSuffix']

#get indicators list
indicators=nnEncoding.load_indicators()

nextPopulation = open(nextPopulationFile, "w")
header="ID,Indicators,Model,Attention"
nextPopulation.write(header+"\n")

nextPopulationIndicators={}
nextPopulationNetwork={}

indicatorsSelection=nnEncoding.decodeDna(features)
nbIndicators=len(indicators)
print(f"mutate {id}: {features} {shape} {attention}")

print(indicatorsSelection)

j=0
nextPopulationCounter=0
while j<nbIndicators:
	changed,newIndicators = addIndicator(indicatorsSelection,j)
	print(f"try to add indicator {j} changed={changed}")
	if changed:
		nextIndicatorsCode,tmp=evolution.buildPopulationString(nextGenerationNumber,nextPopulationCounter,newIndicators,shape,indicators,attention)
		nextNNString=f"{nextGenerationNumber}{config.fileNames['generationDirectorySuffix']}{nextPopulationCounter},{nextIndicatorsCode},{shape},{attention}"
		nextPopulation.write(f"{nextNNString}\n")
		nextPopulationCounter+=1
	j+=1

nextPopulation.close()
print("exit bruteForce.py")