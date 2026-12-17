import config
import csv
import os
import shutil
import numpy as np
import pandas as pd
import re

def get_current_generation():
    pattern = re.compile(r'^(\d+)Gpopulation\.csv$')
    generations = []
    for filename in os.listdir():  # Scanning current directory
        match = pattern.match(filename)
        if match:
            generations.append(int(match.group(1)))
    if not generations:
        raise FileNotFoundError("No files matching the pattern '{generation}Gpopulation.csv' found in the folder.")
    return max(generations)


def listToIndicatorsDict(indicators,listNames):
    aSelection={}
    nbSelectedInd=len(listNames)
    j=0
    while j<nbSelectedInd:
        index=findIndex(indicators,listNames[j])
        aSelection[index]=1
        j+=1
    return(aSelection)
     

def encodeDna(aIndicators,aSelection):
	#divide in batches of 8 bits or indicators (256 possible values, max "ff")
	bits=8
	sizeIndiators=aIndicators.size
	i=0
	encodedString=""
	encodedDec=0
	while i < sizeIndiators :
		j=0
		encodedDec=0
		while j<bits:
			if i in aSelection.keys():
				#print(aIndicators[i])
				encodedDec+=2**j
			j += 1
			i += 1
		encodedString+= hex(encodedDec).split('x')[-1]+"."
		
	encodedString=compressHex(encodedString)
	encodedString = encodedString[:-1]
	return(encodedString)

def decodeDna(hexCode):
	hexCode=decompressHex(hexCode)
	aBatches=hexCode.split(".")
	selection=[];
	i=0
	iBatches=len(aBatches)
	j=0
	while j<iBatches:
		encodedDec=int(aBatches[j], 16)
		if encodedDec>0:
			k=0
			while k<=encodedDec:
				if encodedDec % (2** (k+1)) >= 2**k:
					i=8*j+k
					selection.append(i)
				k+=1
		j+=1
	return(selection)
	
def compressHex(hexCode):
	newCode = hexCode.replace("0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0", "L")
	newCode = newCode.replace("0.0.0.0.0.0.0.0.0.0", "X")
	newCode = newCode.replace("0.0.0.0.0", "V")
	return(newCode)
	
def decompressHex(hexCode):
	newCode = hexCode.replace("L","0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0")
	newCode = newCode.replace("X","0.0.0.0.0.0.0.0.0.0")
	newCode = newCode.replace("V","0.0.0.0.0")
	return(newCode)

def decodeModel(modelCode):
	return(list(map(int, modelCode.split("x"))))
	
def encodeModel(aModel):
	modelCode=str(aModel[0])
	layers=len(aModel)
	i=1
	while i<layers:
		modelCode+="x"+str(aModel[i])
		i+=1
	return(modelCode)
    
#function used for manual setup
def findIndex(aIndicators,sKey):
    sizeIndiators=aIndicators.size
    i=0
    while i < sizeIndiators :
        if aIndicators[i]==sKey:
            return(i)
        i += 1

def genFromId(netId):
    sGeneration=netId.split(config.fileNames['generationDirectorySuffix'])[0]
    return(int(sGeneration))

def getFeatures(netId,folder):
    generationNumber=genFromId(netId)
    populationFilename=f"{generationNumber}{config.fileNames['populationFileSuffix']}"
    populationFilePath=os.path.join(folder, populationFilename)
    featureFound=False
    inputfile = open(populationFilePath)
    features=""
    for line in inputfile:
        if line.startswith(netId):
            featureFound=True
            features=line
            break;
    inputfile.close()
    if not featureFound:
        return("")
    features=features.split(",")[1]
    return(features)

def getFeaturesFromArchive(netId):
    folder=config.fileNames['archiveTrainingFilesDir']
    return getFeatures(netId,folder)

def getFeaturesCurrentGen(netId):
    folder = "."
    return getFeatures(netId,folder)

def getNetDetailsFromArchive(netId):
    """
    Extracts all column values for a given netId from the corresponding archive CSV file.

    Args:
        netId (str): The ID of the network (e.g., '35G1').

    Returns:
        dict or None: A dictionary of column_name: value for the matching row, 
                      or None if the ID or file is not found.
    """
    folder=config.fileNames['archiveTrainingFilesDir']
    generationNumber=genFromId(netId)
    detailsFilename=f"{generationNumber}G.csv"
    detailsFilePath=os.path.join(folder, detailsFilename)
    try:
        # 1. Read the CSV file into a pandas DataFrame
        df = pd.read_csv(detailsFilePath)
        # 2. Set the 'ID' column as the index for quick lookup
        df.set_index('ID', inplace=True)
        # 3. Check if the netId exists in the index
        if netId in df.index:
            # 4. Get the row as a pandas Series (which behaves like a dictionary)
            # .loc[] is used for label-based indexing
            net_details_series = df.loc[netId]
            # 5. Convert the Series to a dictionary and return it
            return net_details_series.to_dict()
        else:
            print(f"ID '{netId}' not found in file: {detailsFilePath}")
            return None
    except FileNotFoundError:
        print(f"Error: Archive file not found at {detailsFilePath}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def getGenerationNetworksStructure(current_generation, previous_generations_count):
    """
    Crea un dizionario combinato da più file CSV di generazioni precedenti.

    Args:
        current_generation: Il numero della generazione corrente.
        previous_generations_count: Quante generazioni precedenti includere.

    Returns:
        Un dizionario combinato dove le chiavi sono "Indicators,Model" e i valori sono gli ID.
        In caso di chiavi duplicate, viene usato il valore della generazione più recente.
        Restituisce un dizionario vuoto in caso di errori.
    """
    combined_mappa_id = {}
    for generation in range(max(1, current_generation - previous_generations_count),current_generation):
        folder = config.fileNames['archiveTrainingFilesDir']
        population_filename = str(generation) + config.fileNames['populationFileSuffix']
        population_filepath = os.path.join(folder, population_filename)
        try:
            with open(population_filepath, 'r') as file_csv:
                reader = csv.DictReader(file_csv)
                for row in reader:
                    indicators = row['Indicators']
                    model = row['Model']
                    id_val = row['ID']
                    attention = row['Attention']
                    chiave = indicators + "," + model + "," + attention
                    combined_mappa_id[chiave] = id_val  # Sovrascrive se la chiave esiste già
        except FileNotFoundError:
            print(f"File non trovato per la generazione {generation}: {population_filepath}")
        except csv.Error as e:
            print(f"Errore CSV nella generazione {generation}: {e}")
        except UnicodeDecodeError as e:
            print(f"Errore di decodifica nella generazione {generation}: {e}")
        except Exception as e:
            print(f"Errore nella generazione {generation}: {e}")
    return combined_mappa_id

def getCurrentGenerationSeeds(generation):
    """
    Restituisce un set di ID,features,Attention di reti neurali dalla generazione corrente.

    Args:
        generation: Il numero della generazione corrente.

    Returns:
        Un set di reti neurali, oppure un set vuoto in caso di errori.
    """
    seeds = set()
    seedsFilename = str(generation) +config.fileNames['seedFileSuffix']
    try:
        with open(seedsFilename, 'r') as file_csv:
            reader = csv.DictReader(file_csv)
            for row in reader:
                indicators = row['Indicators']
                model = row['Model']
                attention = row['Attention']
                key = indicators + "," + model + "," + attention
                seeds.add(key)
        return seeds
    except FileNotFoundError:
        print(f"Errore: il file '{seedsFilename}' non è stato trovato.")
        return set()

def get_metrics_by_id(generation, netID):
    """
    Restituisce l'Accuracy associato a un ID specifico da un file CSV.

    Args:
        generation: numero di generazione
        netID: L'ID da cercare.

    Returns:
        L'Accuracy associato all'ID, oppure None se l'ID non viene trovato.
        Gestisce anche eventuali errori di lettura del file.
    """
    folder=config.fileNames['archiveTrainingFilesDir']
    resultsFilename=str(generation)+"G.csv"
    resultsFilePath=os.path.join(folder, resultsFilename)
    try:
        with open(resultsFilePath, 'r', newline='') as file_csv: 
            reader = csv.DictReader(file_csv)
            for row in reader:
                if row['ID'] == netID:
                    accuracy = row.get('Accuracy', None)
                    auc = row.get('AUC', None)
                    if auc is None or auc.strip() == "":
                        auc = "0.5"  # Default if AUC is missing
                    return accuracy, auc
            return None, None  # Restituisce None se l'ID non viene trovato

    except FileNotFoundError:
        print(f"Errore: il file '{resultsFilePath}' non è stato trovato.")
        return None, None
    except ValueError:
        print(f"Errore: Impossibile convertire 'Accuracy' in float. Controlla il file CSV.")
        return None, None
    except Exception as e:
        print(f"Errore durante la lettura del file: {e}")
        return None, None

def copy_keras_file(source_id, destination_id):
    """
    Copies a .keras file based on the source ID to a directory built from the destination ID.

    Args:
        source_id (str): The ID of the source file (e.g., "3G26", "5G265").
        destination_id (str): The ID used to create the destination directory and file.

    Returns:
        bool: True if the file was copied successfully, False otherwise.
    """
    try:
        source_gen_number = source_id.split("G")[0]
        destination_gen_number = destination_id.split("G")[0]

        source_dir = os.path.join(config.fileNames['generationsParentDirectory'], source_gen_number+'G')
        source_file = os.path.join(source_dir, f"{source_id}.keras")

        destination_dir = os.path.join(config.fileNames['generationsParentDirectory'], destination_gen_number+'G')
        os.makedirs(destination_dir, exist_ok=True)  # Create destination directory if it doesn't exist

        destination_file = os.path.join(destination_dir, f"{destination_id}.keras")
        if os.path.exists(source_file):
            shutil.copy2(source_file, destination_file)
            return True
        else:
            print(f"Error: Source file not found: {source_file}")
            return False

    except Exception as e:
        print(f"An error occurred: {e}")
        return False
    
    # Example usage:
    # if copy_keras_file_to_id_dir("3G26", "5G100"):
    #     print("File copied successfully.")
    # else:
    #     print("File copy failed.")

"""
Export Header as indicators
"""
def load_indicators():
    """Loads the header from a separate file."""
    indocators_file=config.fileNames['indicators']
    return np.loadtxt(indocators_file, delimiter=",", dtype=str)

def export_indicators():
    header_file=config.fileNames['indicators']
    csv_file=config.fileNames['testDataFile']
    try:
        with open(csv_file, 'r') as file:
            header_line = file.readline().strip()
            header = np.array(header_line.split(","))
            indicators = [c for c in header if c.lower() not in ("res")]
            np.savetxt(header_file, np.array(indicators).reshape(1, -1), fmt="%s", delimiter=",")
    except FileNotFoundError:
        print(f"Error: CSV file '{csv_file}' not found.")
    except Exception as e:
        print(f"An error occurred: {e}")


def get_initial_id_counter(filename):
    """
    Reads the existing population file to determine the next available ID counter.
    Assumes IDs follow the format "1GX", where X is the counter.
    Returns the next counter value (e.g., if max ID is 1G33, returns 34).
    """
    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        return 0 # Start from 0 if the file doesn't exist or is empty (shouldn't happen here)
        
    try:
        with open(filename, 'r') as file:
            # Read all lines and strip whitespace
            lines = [line.strip() for line in file.readlines()]
        
        # Exclude the header line
        data_lines = [line for line in lines if not line.startswith("ID")]
        
        if not data_lines:
            return 0 # Only header present
            
        # Extract all existing counter numbers
        max_counter = 0
        for line in data_lines:
            try:
                # Expecting format "ID,Indicators,..."
                id_part = line.split(',')[0]
                # Expecting format "1GX"
                if id_part.startswith('1G'):
                    counter_str = id_part[2:] # Get the 'X' part
                    max_counter = max(max_counter, int(counter_str))
            except (ValueError, IndexError):
                # Ignore lines that don't match the expected ID format
                continue
                
        return max_counter + 1
        
    except Exception as e:
        print(f"Warning: Could not determine starting ID counter from {filename}. Starting counter at 0. Error: {e}")
        return 0
