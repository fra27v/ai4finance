import random
import nnEncoding
import nnDataset
import config
from sklearn.linear_model import LogisticRegression
import numpy as np
from collections import Counter

indicators = nnEncoding.load_indicators()
nn_used_combinations = set()


def get_feature_weights(dataset):
    """Calculates feature weights based on a simple Logistic Regression model."""
    X = dataset.iloc[:, 1:]
    y = dataset.iloc[:, 0]
    if X.shape[1] == 0:
        return {}  # Handle cases with no features

    model = LogisticRegression(solver='liblinear', random_state=42, max_iter=1000)
    try:
        model.fit(X, y)
        importance = np.abs(model.coef_[0])  # Absolute value of coefficients
        feature_names = X.columns.tolist()
        weights = dict(zip(feature_names, importance))
        return weights
    except (ValueError, IndexError) as e:
        print(f"Warning: Could not train Logistic Regression for weight calculation: {e}")
        return {col: 1.0 for col in X.columns} # Fallback if training fails
    

def select_features_weighted_random(all_features, num_features, weights):
    """
    Selects features randomly with weights.
    
    Uses relative scaling based on the maximum weight 
    to prevent small coefficients from rounding down to zero importance.
    """
    
    # Fallback to simple random sampling if no weights are provided
    if not weights:
        return random.sample(all_features, min(num_features, len(all_features)))

    weight_values = np.array(list(weights.values()))
    max_weight = np.max(weight_values) if weight_values.size > 0 else 0

    # If all features have zero weight (or list is empty), fall back
    if max_weight == 0:
        print("Warning: All feature weights are zero. Falling back to simple random selection.")
        return random.sample(all_features, min(num_features, len(all_features)))

    SCALING_FACTOR = 100  # A larger factor provides finer granularity in the sampling pool

    weighted_features = []
    for feature, weight in weights.items():
        # 1. Normalize the weight (scales between 0 and 1)
        normalized_weight = weight / max_weight
        
        # 2. Scale for granularity and convert to an integer count
        count = int(normalized_weight * SCALING_FACTOR)

        if count >= 1:
             weighted_features.extend([feature] * count)
        
    if not weighted_features:
        # Fallback if the pool creation failed for some reason
        return random.sample(all_features, min(num_features, len(all_features)))

    # Select the required number of features from the created sampling pool
    return random.sample(weighted_features, min(num_features, len(weighted_features)))



def generate_random_architecture(min_neurons, max_neurons):
    """Generates a random neural network architecture."""
    return f"{random.randint(min_neurons, max_neurons)}x{random.randint(min_neurons, max_neurons)}"

def generate_initial_population(dataset, num_individuals, min_features, max_features, min_neurons, max_neurons):
    """Generates the initial population with weighted random feature selection."""
    all_features = dataset.columns[1:].tolist()
    feature_weights = get_feature_weights(dataset)
    population = []
    for i in range(num_individuals):
        print(f"Generating individual {i + 1}")
        num_features = random.randint(min_features, max_features)
        selected_features = select_features_weighted_random(all_features, num_features, feature_weights)
        if not selected_features:
            print("Warning: No features selected, skipping this individual.")
            continue

        print(f"Selected features: {selected_features}")
        aSelection = nnEncoding.listToIndicatorsDict(indicators, selected_features)
        hexCode = nnEncoding.encodeDna(indicators, aSelection)
        shape = generate_random_architecture(min_neurons, max_neurons)
        attention = config.attentionTypes['MultiHeadAttention']
        individual_id = f"1G{i}"
        population.append(f"{individual_id},{hexCode},{shape},{attention}")
        print(f"Generated: {individual_id},{hexCode},{shape},{attention}")
    return ["ID,Indicators,Model,Attention"] + population


# --- Main Script ---
dataset = nnDataset.create_dataset_from_csv(config.fileNames['trainDataFile'])

num_initial_individuals = 34
min_features_init = 5
max_features_init = 8
min_neurons_init = 13
max_neurons_init = 21

initial_population_content = generate_initial_population(
    dataset, num_initial_individuals, min_features_init, max_features_init, min_neurons_init, max_neurons_init
)

populationFilename = f"1{config.fileNames['populationFileSuffix']}"
try:
    with open(populationFilename, 'w') as file:
        for string in initial_population_content:
            file.write(string + '\n')
except Exception as e:
    print(f"An error occurred while writing the population file: {e}")

print(f"Initial population generated in '{populationFilename}'")

from collections import Counter
from itertools import combinations
# Optional: Analyze Feature Selection Diversity (for understanding the impact)
def analyze_feature_diversity(population_content, indicators):
    if len(population_content) <= 1:
        print("Not enough individuals to analyze diversity.")
        return

    feature_sets = []
    for line in population_content[1:]:
        parts = line.split(',')
        if len(parts) > 1:
            hex_code = parts[1]
            try:
                decoded_indices = nnEncoding.decodeDna(hex_code)
                decoded_features = []
                if isinstance(indicators, np.ndarray):
                    for index in decoded_indices:
                        if 0 <= index < len(indicators):
                            decoded_features.append(str(indicators[index]))
                        else:
                            decoded_features.append(f"Unknown_Index_{index}")
                elif isinstance(indicators, dict):
                    decoded_features = [indicators.get(index) for index in decoded_indices if index in indicators]
                else:
                    print(f"Warning: Unexpected type for indicators: {type(indicators)}")
                    continue
                feature_sets.append(set(decoded_features))
            except Exception as e:
                print(f"Error decoding DNA for line: {line}. Error: {e}")

    if not feature_sets:
        print("Could not decode any feature sets for analysis.")
        return

    all_features_in_population = set().union(*feature_sets)
    num_individuals = len(feature_sets)

    print(f"\nAnalysis of Feature Diversity in the Initial Population ({num_individuals} individuals):")
    print(f"Total unique features selected across the population: {len(all_features_in_population)}")

    if num_individuals > 1:
        pairwise_similarities = []
        for i, j in combinations(range(num_individuals), 2):
            intersection = len(feature_sets[i].intersection(feature_sets[j]))
            union = len(feature_sets[i].union(feature_sets[j]))
            if union > 0:
                jaccard_index = intersection / union
                pairwise_similarities.append(jaccard_index)
        if pairwise_similarities:
            avg_jaccard = np.mean(pairwise_similarities)
            print(f"Average pairwise Jaccard Index (similarity): {avg_jaccard:.4f}")
            print(f"This value indicates the average overlap in feature sets between individuals.")
        else:
            print("Could not calculate pairwise Jaccard index.")

    feature_counts = Counter(feature for features in feature_sets for feature in features if feature is not None and not feature.startswith("Unknown_Index_"))
    most_common_features = feature_counts.most_common(5)
    print("\nTop 5 most frequently selected features:")
    for feature, count in most_common_features:
        print(f"- {feature}: {count} times ({count / num_individuals * 100:.2f}%)")

# Run the diversity analysis after generating the population
try:
    with open(populationFilename, 'r') as f:
        population_lines = [line.strip() for line in f.readlines()]
    analyze_feature_diversity(population_lines, indicators) # Pass the indicators dictionary here
except FileNotFoundError:
    print(f"Warning: Population file '{populationFilename}' not found for diversity analysis.")
except Exception as e:
    print(f"An error occurred during diversity analysis: {e}")