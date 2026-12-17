import random
import nnEncoding
import nnDataset
import config
import gc
from sklearn.feature_selection import SelectKBest, f_classif
import os

indicators=nnEncoding.load_indicators()

nn_used_combinations = set()

# Define the shared population filename based on the configuration
POPULATION_FILENAME = f"1{config.fileNames['populationFileSuffix']}"

def select_and_remove_features(dataset, num_features_to_select):
    """Selects top features, removes them from the dataset, and returns the selected features."""

    X = dataset.iloc[:, 1:]
    y = dataset.iloc[:, 0]

    selector = SelectKBest(score_func=f_classif, k=num_features_to_select)
    X_new = selector.fit_transform(X, y)
    selected_feature_indices = selector.get_support(indices=True)
    selected_feature_names = X.columns[selected_feature_indices].tolist()

    # Remove selected features from dataset
    dataset = dataset.drop(columns=selected_feature_names, errors='ignore')

    return selected_feature_names, dataset


dataset = nnDataset.create_dataset_from_csv(config.fileNames['trainDataFile'])
# List to store the selected features in each iteration
all_selected_features = []

# Number of iterations
num_iterations = 13 

min_features = 8
max_features = 21

min_neurons = 13
max_neurons = 21

newPopulationContent=[]
idCounter=nnEncoding.get_initial_id_counter(POPULATION_FILENAME)
print(f"Starting ID counter at: {idCounter}")
# Main loop for iterative feature selection
for i in range(num_iterations):
	print(f"Iteration {i + 1}")
	#generate random number of features
	featuresNum = random.randint(min_features, max_features)
	selected_features, dataset = select_and_remove_features(dataset, featuresNum)  # Select 13 features
	all_selected_features.extend(selected_features)
	print("Selected Features:", selected_features)
	aSelection=nnEncoding.listToIndicatorsDict(indicators,selected_features)
	hexCode=nnEncoding.encodeDna(indicators,aSelection)
	#generate random number of neurons for the model architecture
	layer1=random.randint(min_neurons, max_neurons)
	layer2=random.randint(min_neurons, max_neurons)
	shape = str(layer1) + "x" + str(layer2)
	attention=config.attentionTypes['MultiHeadAttention']
	newRow=f"1G{idCounter},{hexCode},{shape},{attention}"
	newPopulationContent.append(newRow)
	idCounter += 1
	print(newRow)
	gc.collect()

try:
	with open(POPULATION_FILENAME, 'a') as file:  # 'a' mode opens the file for appending
		for string in newPopulationContent:
			file.write(string + '\n')  # Add newline character after each string

except FileNotFoundError:
	print(f"Error: File '{POPULATION_FILENAME}' not found.")
except Exception as e:
	print(f"An error occurred: {e}")

