import pandas as pd
import numpy as np
import sys
import config
import os
from pathlib import Path
from datetime import datetime
from keras import backend as K
import gc
import tensorflow as tf
import nnDataset
import checkpoint
from sklearn.model_selection import train_test_split

"""
Input:
- generation number
Output:
- Trained models (via function nnTrain)
- Ranked results of neural network training and test in file: (generation)+rankedTrainingResultSuffix
"""


# Configure numpy and TensorFlow for better output and performance
np.set_printoptions(precision=3, suppress=True)
tf.get_logger().setLevel('ERROR')

# Import custom modules for neural network creation and encoding
import nnCreate as nnCreate
import nnEncoding as nnEncoding


"""
This script implements a genetic algorithm-based training and evaluation pipeline for neural networks.

It processes a population of neural network configurations, trains each network, and evaluates its performance on a test dataset.

Key functionalities:
- Reads neural network configurations (architecture and selected features) from a CSV file.
- Decodes these configurations into trainable neural network models.
- Trains each neural network using the provided training data.
- Evaluates the trained models on a test dataset, recording accuracy.
- Manages a blacklist to avoid redundant training of previously identified poor-performing configurations.
- Checks for duplicate configurations from previous generations and copies trained models if duplicates are found.
- Saves the training and evaluation results, including accuracy, to a CSV file.
- Clears TensorFlow sessions and garbage collects to manage memory efficiently.

Input:
- Generation number (provided as a command-line argument).

Output:
- Trained neural network models saved in a generation-specific directory.
- A CSV file containing the ranked results of neural network training and testing, including ID, selected features, model architecture, and accuracy.
"""



initialGen=int(sys.argv[1])


def trainTestNN(i,directory,networks_data,indicators,train_dataset, test_dataset,val_dataset):
	"""
	Trains and tests a single neural network based on its configuration.

	Args:
		i: Index of the network in the networks_data DataFrame.
		directory: Directory to save the trained model.
		networks_data: DataFrame containing network configurations.
		indicators: List of indicator names.
		train_dataset: Training dataset.
		test_dataset: Training dataset.

	Returns:
		A string containing the network's ID, features, architecture, and accuracy, or an empty string if training fails.
	"""
	id = networks_data.loc[i, 'ID']       # Access 'ID' column
	features = networks_data.loc[i, 'Indicators'] # Access 'Indicators' column
	shape = networks_data.loc[i, 'Model']    # Access 'Model' column
	attention = networks_data.loc[i, 'Attention']    # Access 'Attention' column
	aShape=nnEncoding.decodeModel(shape) #array with number of neurons per layer
	indicatorsSelection=nnEncoding.decodeDna(features)
	
	# Check if any selected indicator uses current or last candle data
	bLastCandlesIgnored=True
	nbIndicatorsSelection=len(indicatorsSelection)
	iIndName=0
	while iIndName<nbIndicatorsSelection:
		sIndicatorName=indicators[indicatorsSelection[iIndName]]
		#print(sIndicatorName)
		sIndicatorSwitch=sIndicatorName.split("-", 1)[1]
		#print(sIndicatorSwitch)
		if sIndicatorSwitch=="0" or sIndicatorSwitch=="1":
			bLastCandlesIgnored=False
			break
		iIndName+=1
	# Skip network if no indicators use current or last candle
	if bLastCandlesIgnored:
		print("Ignoring network "+id)
		return("")
	# Apply indicator selection directly to the datasets
	train_dataset = train_dataset.map(lambda features, labels: (tf.gather(features, indicatorsSelection, axis=-1), labels))
	test_dataset = test_dataset.map(lambda features, labels: (tf.gather(features, indicatorsSelection, axis=-1), labels))
	val_dataset = val_dataset.map(lambda features, labels: (tf.gather(features, indicatorsSelection, axis=-1), labels))

	print("create model for ID "+id)
	returnStr=""
	try:
		model=nnCreate.nnTrain(directory,id,train_dataset,val_dataset,aShape,attention)
		loss, accuracy, auc = model.evaluate(test_dataset, verbose=0)
		returnStr="\n"+id+","+features+","+shape+","+str(accuracy)+","+str(auc)+","+attention
	except Exception as err:
		returnStr=""
		print("Exception raised on ID "+id)
		print(f"{err=}, {type(err)=}")
	finally:
		# Free TensorFlow memory
		K.clear_session()
		del model
		gc.collect()
	#write results
	return(returnStr)
	

def trainTestGeneration(generation,directory,populationFile,indicators,train_dataset,test_dataset,val_dataset ):
	"""
	Trains and tests all neural networks in a given generation.

	Args:
		generation: Generation number.
		directory: Directory to save trained models.
		populationFile: Path to the CSV file containing network configurations.
		indicators: List of indicator names.
		features_train: Training features.
		features_test: Testing features.
		output_train: Training labels.
		output_test: Testing labels.
	"""
	#get current generation networks
	print('reading networks data from '+populationFile)
	networks_data = pd.read_csv(populationFile, header=0)
	nbNetworks=len(networks_data)
	print('found '+str(nbNetworks)+' networks')

	# --- RESUME LOGIC START ---
	# Determine where to start the processing loop
	start_index = checkpoint.load_nn_checkpoint(generation) 
	print(f"### RESUME: Starting NN training from index i = {start_index} (ID: {networks_data.loc[start_index, 'ID'] if start_index < nbNetworks else 'N/A'}).")
	resultsFilename=str(generation)+"G.csv"
	# If resuming, open the results file in 'append' mode ('a'). If starting, use 'w'.
	resultsFilename=str(generation)+"G.csv"
	if start_index == 0:
		# Training start - only write header if starting from scratch
		with open(resultsFilename, 'w') as f:
			f.write("ID,Indicators,Model,Accuracy,AUC,Attention")
	else:
		# Resuming - file already exists, open for append, no header
		# The file writing is handled inside the loop for appending results
		pass
	# --- RESUME LOGIC END ---

	#load blacklist set
	blacklistfilename=config.fileNames['blacklist']
	blacklist_set = set()
	if os.path.exists(blacklistfilename):
		with open(blacklistfilename, "r") as blacklistfile:
			blacklist_set = {
				line.strip()
				for line in blacklistfile
				if line.strip() and not line.strip().startswith("#")
			}

	### RESUME option: Change loop initialization to start_index
	i = start_index 

	previousGenNetworks=nnEncoding.getGenerationNetworksStructure(generation,config.training['prevGensLookForNetworks'])
	#get seeds of current generation
	currentGenerationSeeds=nnEncoding.getCurrentGenerationSeeds(generation)
	while i<nbNetworks:
		# --- RESUME logic: SAVE CHECKPOINT BEFORE ATTEMPTING TO PROCESS ---
		# Save the current index 'i' as the point to resume *from*. 
		# If interrupted here, it will re-process network 'i' upon restart.
		checkpoint.save_nn_checkpoint(generation, i) 

		id = networks_data.loc[i, 'ID']       # Access 'ID' column
		features = networks_data.loc[i, 'Indicators'] # Access 'Indicators' column
		shape = networks_data.loc[i, 'Model']    # Access 'Model' column
		attention = networks_data.loc[i, 'Attention']    # Access 'Attention' column
		netSetKey=features+","+shape + "," + attention
		#If net features is in blacklist skip it
		if(features in blacklist_set):
			print("Blacklisted network: "+id)
		elif netSetKey in currentGenerationSeeds:
			print(f"Network {id} already in seeds.")
		else:
			stillToTrain=True
			strRes=""
			if previousGenNetworks and (netSetKey in previousGenNetworks):
				oldID=previousGenNetworks[netSetKey]
				oldIDGen=oldID.split("G")[0]
				strAccuracy, strAUC = nnEncoding.get_metrics_by_id(oldIDGen, oldID)
				print(f"{id} is a duplicate of {oldID}, accuracy: {strAccuracy} ; AUC: {strAUC} ; architecture: {netSetKey}")
				if strAccuracy is not None:
					strRes="\n"+id+","+features+","+shape+","+strAccuracy+','+strAUC+','+attention
					if nnEncoding.copy_keras_file(oldID, id):
						stillToTrain=False
						print(f"{oldID} copied successfully into {id}.keras.")
					else:
						print(f"File copy for {oldID} failed.")
			if stillToTrain: #if network not blacklisted nor already trained, train it
				strRes=trainTestNN(i,directory,networks_data,indicators,train_dataset,test_dataset,val_dataset )

			# --- RESUME CHANGE: APPEND RESULTS ---
			# Append the result string to the results file
			if strRes: # Only write if the result string is not empty
				with open(resultsFilename, 'a') as f:
					f.write(strRes)
		i+=1
	# --- RESUME CHANGE: CLEAR CHECKPOINT ON SUCCESSFUL COMPLETION ---
	# If the loop finishes, all networks for this generation are done.
	# We delete the checkpoint file so the next run (for the next generation)
	# will automatically start from network index 0.
	checkpoint.delNnCheckpointFile()


if __name__ == '__main__':
	print("START FROM HERE")
	now = datetime.now() # current date and time
	date_time = now.strftime("%m/%d/%Y, %H:%M:%S")
	print("Start time:",date_time)

	tf.config.optimizer.set_jit(True)  # Enable XLA here

	#get indicators list
	indicators=nnEncoding.load_indicators()
	num_features = len(indicators)  # Get the number of features

	#get dataset
	print("LOAD Datasets")
	train_dataset_base, test_dataset_base = nnDataset.load_train_test_datasets(num_features)


	# Split dataset
	def extract_features_labels(dataset):
		features = []
		labels = []
		for f, l in dataset:
			features.append(f.numpy())
			labels.append(l.numpy())
		return np.array(features), np.array(labels)
	print("Extract features and labels")
	features_train, output_train = extract_features_labels(train_dataset_base)
	features_test, output_test = extract_features_labels(test_dataset_base)

	X_train, X_val, y_train, y_val = train_test_split(
		features_train, output_train,
		test_size=0.1,   # 10% of training data for validation
		shuffle=True,
		random_state=42
	)
	
	print("Create tf.data.Dataset objects")
	batchSize=512
	train_dataset = tf.data.Dataset.from_tensor_slices((X_train, y_train)).cache().shuffle(buffer_size=len(X_train)).batch(batchSize).prefetch(tf.data.AUTOTUNE)
	val_dataset = tf.data.Dataset.from_tensor_slices((X_val, y_val)).cache().batch(batchSize).prefetch(tf.data.AUTOTUNE)
	test_dataset = tf.data.Dataset.from_tensor_slices((features_test, output_test)).cache().batch(batchSize).prefetch(tf.data.AUTOTUNE)

	# Release memory occupied by not used arrays
	print("Free unused memory")
	del features_train, features_test, output_train,output_test
	gc.collect()  # Explicitly trigger garbage collection

	print("START GENERATION "+str(initialGen))
	print("TRAIN AND TEST GENERATION")
	currentDirectory=str(initialGen)+config.fileNames['generationDirectorySuffix']
	currentPopulationFile=str(initialGen)+config.fileNames['populationFileSuffix']
	#create generation directory
	neuralNetworksFolder=config.fileNames['generationsParentDirectory']+'/'+currentDirectory
	Path("./"+config.fileNames['generationsParentDirectory']+'/'+currentDirectory).mkdir(parents=True, exist_ok=True)
	#os.system('cmd /c "mkdir '+neuralNetworksFolder+'"')
	
	print("COMPUTE CURRENT GENERATION")
	trainTestGeneration(initialGen,neuralNetworksFolder,currentPopulationFile,indicators,train_dataset,test_dataset,val_dataset)
	
	now = datetime.now() # current date and time
	date_time = now.strftime("%m/%d/%Y, %H:%M:%S")
	print("End time:",date_time)
