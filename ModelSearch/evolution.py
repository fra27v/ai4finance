import pandas as pd
import random
import config

import nnEncoding

def nextPopulationNetworkString(features,model,attention):
	return(features+"s"+model+"s"+attention)

def mutate(aIndicators,aModel,nbIndicators,attentionCode):
	#print("\nMUTATION INPUT")
	#print(aIndicators)
	#print(aModel)
	#Init variables
	newIndicators=aIndicators.copy()
	newModel=aModel.copy()
	newAttention=attentionCode
	changed=False
	maxLayers=config.nextGeneration['maxLayers']
	maxNodes=config.nextGeneration['maxNodes']
	#select mutation
	selection=random.random()
	pbIndicatorChange=config.nextGeneration['mutationPbIndicatorChange']
	pbIndicatorAdd=config.nextGeneration['mutationPbIndicatorAdd']
	pbIndicatorDel=config.nextGeneration['mutationPbIndicatorDel']
	pbModelLayerAdd=config.nextGeneration['mutationPbModelLayerAdd']
	pbModelLayerDel=config.nextGeneration['mutationPbModelLayerDel']
	pbModelAddNode=config.nextGeneration['mutationPbModelAddNode']
	pbModelDelNode=config.nextGeneration['mutationPbModelDelNode']
	pbModelAttentionChange=config.nextGeneration['mutationPbAttentionChange']
	#mutate
	if selection < pbIndicatorChange:
		#change indicator
		#print("change indicator")
		newIndex=random.randint(0, nbIndicators-1)
		changed = len(newIndicators)>1 and not(newIndex in newIndicators)
		if changed:
			#print("newIndex="+str(newIndex))
			toDel=random.choice(newIndicators)
			newIndicators.append(newIndex)
			newIndicators.remove(toDel)
	elif selection < pbIndicatorChange+pbIndicatorAdd:
		#add indicator
		#print("add indicator")
		newIndex=random.randint(0, nbIndicators-1)
		changed=not(newIndex in newIndicators)
		if changed:
			newIndicators.append(newIndex)
	elif selection < pbIndicatorChange+pbIndicatorAdd+pbIndicatorDel:
		#delete indicator
		#print("delete indicator")
		changed=len(newIndicators)>2
		if changed:
			toDel=random.choice(newIndicators)
			newIndicators.remove(toDel)
	elif selection < pbIndicatorChange+pbIndicatorAdd+pbIndicatorDel+pbModelLayerAdd:
		#add layer
		#print("add layer")
		nbLayers=len(newModel)
		changed=nbLayers<maxLayers
		if changed:
			#copy the following layer. If at the end, set random between constant number of neurons
			newIndex=random.randint(0, nbLayers)
			newNodes=0
			if newIndex<nbLayers:
				newNodes=newModel[newIndex]
			else:
				newNodes=random.randint(config.nextGeneration['newLayerNeuronsMin'], config.nextGeneration['newLayerNeuronsMax'])
			newModel.insert(newIndex, newNodes)
	elif selection < pbIndicatorChange+pbIndicatorAdd+pbIndicatorDel+pbModelLayerAdd+pbModelLayerDel:
		#remove layer
		#print("remove layer")
		nbLayers=len(newModel)
		changed=nbLayers>1
		if changed:
			delIndex=random.randint(0, nbLayers-1)
			del newModel[delIndex]
	elif selection < pbIndicatorChange+pbIndicatorAdd+pbIndicatorDel+pbModelLayerAdd+pbModelLayerDel+pbModelAddNode:
		#add node
		#print("add node")
		nbLayers=len(newModel)
		changedLayer=random.randint(0, nbLayers-1)
		nodesToAdd=random.randint(config.nextGeneration['addNodesMin'], config.nextGeneration['addNodesMax'])
		changed=newModel[changedLayer]+nodesToAdd<maxNodes
		if changed:
			newModel[changedLayer] += nodesToAdd
	elif selection < pbIndicatorChange+pbIndicatorAdd+pbIndicatorDel+pbModelLayerAdd+pbModelLayerDel+pbModelAddNode+pbModelDelNode:
		#remove node
		#print("remove node")
		nbLayers=len(newModel)
		changedLayer=random.randint(0, nbLayers-1)
		nodesToDel=random.randint(config.nextGeneration['delNodesMin'], config.nextGeneration['delNodesMax'])
		changed=newModel[changedLayer]-nodesToDel>config.nextGeneration['minNodesKeep']
		if changed:
			newModel[changedLayer] -= nodesToDel
	else :
		#change attention
		#print("change attention")
		attention_list = list(config.attentionTypes.values())
		if attentionCode in attention_list:
			attention_list.remove(attentionCode)
			newAttention=random.choice(attention_list)
			changed=True
		else:
			changed=False #oldAttention was not in the list. or raise an exception.
	#if changed:
	#	print("MUTATION OUTPUT")
	#	print(newIndicators)
	#	print(newModel)
	#else:
	#	print("MUTATION KO")
	return(changed,newIndicators,newModel,newAttention)
	
def pair(aIndicators1,aModel1,aIndicators2):
	#get the model from the strongest parent
	tmpParent1=aIndicators1.copy()
	tmpParent2=aIndicators2.copy()
	newLen=max(2,len(aIndicators1),len(aIndicators2))
	sonModel=aModel1.copy()
	sonIndicators=list(set(tmpParent1).intersection(tmpParent2))
	i=0
	nbCommon=len(sonIndicators)
	while i<nbCommon:
		tmpParent1.remove(sonIndicators[i])
		tmpParent2.remove(sonIndicators[i])
		i+=1
	changed=len(tmpParent1)>0 and len(tmpParent2)>0
	if changed:
		indicatorsToAdd=newLen-nbCommon
		while indicatorsToAdd>0:
			if len(tmpParent1)>0 :
				toTransfer=random.choice(tmpParent1)
				sonIndicators.append(toTransfer)
				tmpParent1.remove(toTransfer)
				indicatorsToAdd -= 1
			if len(tmpParent2)>0 and indicatorsToAdd>0 :
				toTransfer=random.choice(tmpParent2)
				sonIndicators.append(toTransfer)
				tmpParent2.remove(toTransfer)
				indicatorsToAdd -= 1	
	return(changed,sonIndicators,sonModel)

def buildPopulationString(generationNumber,nextPopulationCounter,newIndicators,newModel,allIndicators,attentionCode):
	newId=str(generationNumber)+"G"+str(nextPopulationCounter)
	#create an hash from selected indicators array
	aSelection={}
	nbIndicators=len(newIndicators)
	i=0
	while i<nbIndicators:
		aSelection[newIndicators[i]]=1
		i+=1
	newIndicatorsCode=nnEncoding.encodeDna(allIndicators,aSelection)
	newModelCode=nnEncoding.encodeModel(newModel)
	return(newIndicatorsCode,newId+","+newIndicatorsCode+","+newModelCode+","+attentionCode)

# Main execution
def evolution(currentGenerationNumber):
    nextGenerationNumber=currentGenerationNumber+1

    nextPopulationFile=str(nextGenerationNumber)+config.fileNames['populationFileSuffix']
    seedFileNext=str(nextGenerationNumber)+config.fileNames['seedFileSuffix']


    # Save full scored dataframe for offline analysis
    intput_path = f"scored_results_G{currentGenerationNumber}.csv"
    csv_data_results = pd.read_csv(intput_path, header=0)
    print("\n" + "=" * 60)	

    # Load expert features from ranked training results
    expert_features= {}
    nnRankedFile=str(currentGenerationNumber)+config.fileNames['rankedTrainingResultSuffix']
    csv_data_expert = pd.read_csv(nnRankedFile, header=0)
    totFeatures=len(csv_data_expert)
    for i in range(totFeatures):
        id_value = csv_data_expert.loc[i, 'ID']  # ID column
        expert_features[id_value] = {
            'Indicators': csv_data_expert.loc[i, 'Indicators'],
            'Model': csv_data_expert.loc[i, 'Model'],
            'Attention': csv_data_expert.loc[i, 'Attention']  # Attention column
        }

    # Load seeds from previous generation
    seedFileOld=str(currentGenerationNumber)+config.fileNames['seedFileSuffix']
    old_seed_data = pd.read_csv(seedFileOld, header=0)
    totFeatures = len(old_seed_data)
    print("getting old seeds from " + seedFileOld)
    for i in range(totFeatures):
        id_value = old_seed_data.loc[i, 'ID']  # ID column
        expert_features[id_value] = {
            'Indicators': old_seed_data.loc[i, 'Indicators'],
            'Model': old_seed_data.loc[i, 'Model'],
            'Attention': old_seed_data.loc[i, 'Attention']  # Attention column
        }

    #get indicators list
    indicators=nnEncoding.load_indicators()

    # Genetic algorithm parameters
    nbToPair=config.nextGeneration['nbToPair']
    nbMutation=config.nextGeneration['nbMutation']
    poligamy=config.nextGeneration['poligamy']
    poligamyLen=config.nextGeneration['poligamyLen']
    nbRapidMutation=config.nextGeneration['nbRapidMutation']
    nbRapidMutationLoops=config.nextGeneration['nbRapidMutationLoops']
    rapidMutationsPerNN=config.nextGeneration['rapidMutationsPerNN']

    # Start breeding
    print("\n" + "=" * 60)
    print("BREEDING NEXT GENERATION")
    print("=" * 60)

    i=0
    nextPopulation = open(nextPopulationFile, "w")
    nextPopulation.write("ID,Indicators,Model,Attention")
    nextPopulationCounter=0
    maxLen = len(csv_data_results)
    nextPopulationIndicators={}
    nextPopulationNetwork={}
    newSeed = open(seedFileNext, "w")
    newSeed.write("ID,Indicators,Model,TotalNetProfit,RecoveryFactor,ValidationProfit,Attention")
    while i<nbToPair and i<maxLen:
        network_id = csv_data_results.iloc[i]['Network']
        recovery_factor = csv_data_results.iloc[i]['RecoveryFactor']
        validation_profit = csv_data_results.iloc[i]['ValidationProfit']
        totalNetProfit = csv_data_results.iloc[i]['TotalNetProfit']

        if network_id not in expert_features:
            print(f"⚠️  Warning: {network_id} not found in expert_features, skipping")
            i += 1
            continue

        features=expert_features[network_id]['Indicators']
        indicatorsSelection=nnEncoding.decodeDna(features)
        nbIndicators=len(indicators)
        shape=expert_features[network_id]['Model']
        aShape=nnEncoding.decodeModel(shape)
        attentionCode=expert_features[network_id]['Attention']
        #print("mutate "+id+": "+features+" "+shape+" ("+str(result)+")")
        #write as seed
        seedRow = f"\n{network_id},{features},{shape},{totalNetProfit},{recovery_factor},{validation_profit},{attentionCode}"
        newSeed.write(seedRow)
        #mutation
        if i< nbMutation:
            changed,newIndicators,newModel,newAttention = mutate(indicatorsSelection,aShape,nbIndicators,attentionCode)
            if changed:
                nextIndicatorsCode,nextNNString=buildPopulationString(nextGenerationNumber,nextPopulationCounter,newIndicators,newModel,indicators,newAttention)
                sModel=nnEncoding.encodeModel(newModel)
                sNewNet=nextPopulationNetworkString(nextIndicatorsCode,sModel,newAttention)
                if not(sNewNet in nextPopulationNetwork):
                    nextPopulationNetwork[sNewNet] = 1
                    nextPopulation.write("\n"+nextNNString)
                    nextPopulationCounter+=1
        #rapid mutation loop
        if i< nbRapidMutation:
            k=0
            while k<rapidMutationsPerNN:
                j=0
                changed,newIndicators,newModel,newAttention = mutate(indicatorsSelection,aShape,nbIndicators,attentionCode)
                globallyChanged = changed
                while j<nbRapidMutationLoops-1:
                    changed,newIndicators,newModel,newAttention = mutate(newIndicators,newModel,nbIndicators,newAttention)
                    globallyChanged = globallyChanged or changed
                    j+=1
                if globallyChanged:
                    nextIndicatorsCode,nextNNString=buildPopulationString(nextGenerationNumber,nextPopulationCounter,newIndicators,newModel,indicators,newAttention)
                    sModel=nnEncoding.encodeModel(newModel)
                    sNewNet=nextPopulationNetworkString(nextIndicatorsCode,sModel,newAttention)
                    if not(sNewNet in nextPopulationNetwork):
                        nextPopulationNetwork[sNewNet] = 1
                        nextPopulation.write("\n"+nextNNString)
                        nextPopulationCounter+=1
                k+=1
        #pairing
        if i < nbToPair-1 and i<maxLen-1:
            nextNetId = csv_data_results.iloc[i + 1]['Network']
            if (nextNetId in expert_features):
                nextNetworkfeatures=features=expert_features[nextNetId]['Indicators']
                nextIndicatorsSelection=nnEncoding.decodeDna(nextNetworkfeatures)
                #do not chage the attention in the pairing
                changed,newIndicators,newModel = pair(indicatorsSelection,aShape,nextIndicatorsSelection)
                if changed:
                    nextIndicatorsCode,nextNNString=buildPopulationString(nextGenerationNumber,nextPopulationCounter,newIndicators,newModel,indicators,newAttention)
                    sModel=nnEncoding.encodeModel(newModel)
                    sNewNet=nextPopulationNetworkString(nextIndicatorsCode,sModel,newAttention)
                    if not(sNewNet in nextPopulationNetwork):
                        nextPopulationNetwork[sNewNet] = 1
                        nextPopulation.write("\n"+nextNNString)
                        nextPopulationCounter+=1
                    #mutate the pairing
                    pairedIndicatorsSelection=nnEncoding.decodeDna(nextIndicatorsCode)
                    #use the attention of the first parent
                    changed,newIndicators,newModel,newAttention = mutate(pairedIndicatorsSelection,aShape,nbIndicators,attentionCode)
                    nextIndicatorsCodeMutated,nextNNString=buildPopulationString(nextGenerationNumber,nextPopulationCounter,newIndicators,newModel,indicators,newAttention)
                    sModel=nnEncoding.encodeModel(newModel)
                    sNewNet=nextPopulationNetworkString(nextIndicatorsCodeMutated,sModel,newAttention)
                    if not(sNewNet in nextPopulationNetwork):
                        nextPopulationNetwork[sNewNet] = 1
                        nextPopulation.write("\n"+nextNNString)
                        nextPopulationCounter+=1
        #poligamy
        if i < poligamy:
            j=i
            while j<poligamyLen+2 and j<maxLen-2:
                nextNetId = csv_data_results.iloc[j + 2]['Network']
                if (nextNetId in expert_features):
                    nextNetworkfeatures=expert_features[nextNetId]['Indicators']
                    nextIndicatorsSelection=nnEncoding.decodeDna(nextNetworkfeatures)
                    #do not chage the attention in the pairing
                    changed,newIndicators,newModel = pair(indicatorsSelection,aShape,nextIndicatorsSelection)
                    if changed:
                        nextIndicatorsCode,nextNNString=buildPopulationString(nextGenerationNumber,nextPopulationCounter,newIndicators,newModel,indicators,newAttention)
                        sModel=nnEncoding.encodeModel(newModel)
                        sNewNet=nextPopulationNetworkString(nextIndicatorsCode,sModel,newAttention)
                        if not(sNewNet in nextPopulationNetwork):
                            nextPopulationNetwork[sNewNet] = 1
                            nextPopulation.write("\n"+nextNNString)
                            nextPopulationCounter+=1
                j+=1
        i += 1
    nextPopulation.close()
    newSeed.close()

    print(f"\n✓ Generation {nextGenerationNumber} created with {nextPopulationCounter} networks")
    print(f"✓ {i} survivors selected as seeds")