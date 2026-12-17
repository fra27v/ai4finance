import numpy as np
import nnEncoding

def calculate_jaccard_similarity(set1, set2):
    """
    Calculates Jaccard similarity between two sets.
    
    Jaccard similarity = |A ∩ B| / |A ∪ B|
    
    Returns value between 0 (completely different) and 1 (identical)
    """
    if len(set1) == 0 and len(set2) == 0:
        return 1.0  # Both empty - consider identical
    
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    
    if union == 0:
        return 0.0
    
    return intersection / union


def decode_indicators_to_set(indicator_code):
    """
    Decodes indicator DNA string to a set of indicator indices.
    
    Args:
        indicator_code: Encoded indicator string (e.g., "1a.f.3c.0")
        
    Returns:
        Set of indicator indices
    """
    try:
        indicator_list = nnEncoding.decodeDna(indicator_code)
        return set(indicator_list)
    except Exception as e:
        print(f"Warning: Failed to decode indicators '{indicator_code}': {e}")
        return set()


def calculate_architecture_similarity(arch1, arch2):
    """
    Calculates similarity between two neural network architectures.
    
    Compares:
    - Number of layers
    - Neurons per layer (normalized)
    
    Returns value between 0 (completely different) and 1 (identical)
    """
    layers1 = nnEncoding.decodeModel(arch1)
    layers2 = nnEncoding.decodeModel(arch2)
    
    # Layer count similarity
    max_layers = max(len(layers1), len(layers2))
    min_layers = min(len(layers1), len(layers2))
    layer_count_sim = min_layers / max_layers if max_layers > 0 else 0
    
    # Neuron distribution similarity (for common layers)
    neuron_similarities = []
    for i in range(min_layers):
        max_neurons = max(layers1[i], layers2[i])
        min_neurons = min(layers1[i], layers2[i])
        neuron_sim = min_neurons / max_neurons if max_neurons > 0 else 0
        neuron_similarities.append(neuron_sim)
    
    avg_neuron_sim = np.mean(neuron_similarities) if neuron_similarities else 0
    
    # Combined architecture similarity (weighted average)
    arch_similarity = 0.5 * layer_count_sim + 0.5 * avg_neuron_sim
    
    return arch_similarity


def calculate_pairwise_similarity(network1, network2, all_indicators):
    """
    Calculates overall similarity between two networks.
    
    Combines:
    - Indicator overlap (Jaccard similarity) - 70% weight
    - Architecture similarity - 20% weight
    - Attention mechanism - 10% weight
    
    Args:
        network1: Dict with keys 'Indicators', 'Model', 'Attention'
        network2: Dict with keys 'Indicators', 'Model', 'Attention'
        all_indicators: Array of all available indicators
        
    Returns:
        Similarity score between 0 (completely different) and 1 (identical)
    """
    # Indicator similarity (most important)
    indicators1 = decode_indicators_to_set(network1['Indicators'])
    indicators2 = decode_indicators_to_set(network2['Indicators'])
    indicator_similarity = calculate_jaccard_similarity(indicators1, indicators2)
    
    # Architecture similarity
    arch_similarity = calculate_architecture_similarity(
        network1['Model'], 
        network2['Model']
    )
    
    # Attention mechanism similarity (binary: same or different)
    attention_similarity = 1.0 if network1['Attention'] == network2['Attention'] else 0.0
    
    # Weighted combination
    total_similarity = (
        indicator_similarity * 0.7 +
        arch_similarity * 0.2 +
        attention_similarity * 0.1
    )
    
    return total_similarity


def calculate_diversity_bonus(network_id, csv_data_results, expert_features, all_indicators):
    """
    Calculates diversity bonus for a network based on how different it is
    from the rest of the population.
    
    Higher bonus = more unique network
    Lower bonus = network similar to many others
    
    Args:
        network_id: ID of the network to evaluate
        csv_data_results: DataFrame with all networks
        expert_features: Dict mapping network IDs to their features
        all_indicators: Array of all available indicators
        
    Returns:
        Diversity bonus between 0 (very similar to population) and 1 (very unique)
    """
    if network_id not in expert_features:
        return 0.0
    
    current_network = expert_features[network_id]
    
    similarities = []
    
    # Compare to all other networks in the population
    for _, row in csv_data_results.iterrows():
        other_id = row['Network']
        
        # Don't compare to self
        if other_id == network_id:
            continue
        
        if other_id not in expert_features:
            continue
        
        other_network = expert_features[other_id]
        
        # Calculate similarity
        similarity = calculate_pairwise_similarity(
            current_network, 
            other_network, 
            all_indicators
        )
        
        similarities.append(similarity)
    
    if not similarities:
        return 1.0  # Only network in population - maximally diverse
    
    # Average similarity to population
    avg_similarity = np.mean(similarities)
    
    # Diversity bonus is inverse of similarity
    # If avg_similarity = 0.8 (very similar), diversity_bonus = 0.2 (low bonus)
    # If avg_similarity = 0.2 (very different), diversity_bonus = 0.8 (high bonus)
    diversity_bonus = 1.0 - avg_similarity
    
    return diversity_bonus


def add_diversity_scoring(csv_data_results, expert_features, all_indicators):
    """
    Adds diversity bonus column to results DataFrame.
    
    This function modifies csv_data_results in place by adding:
    - 'DiversityBonus' column
    
    Args:
        csv_data_results: DataFrame with network results
        expert_features: Dict mapping network IDs to their features
        all_indicators: Array of all available indicators
    """
    print("\n" + "=" * 60)
    print("CALCULATING DIVERSITY BONUSES")
    print("=" * 60)
    
    diversity_bonuses = []
    
    for _, row in csv_data_results.iterrows():
        network_id = row['Network']
        
        bonus = calculate_diversity_bonus(
            network_id, 
            csv_data_results, 
            expert_features, 
            all_indicators
        )
        
        diversity_bonuses.append(bonus)
    
    csv_data_results['DiversityBonus'] = diversity_bonuses
    
    # Print statistics
    print(f"\nDiversity Statistics:")
    print(f"  Mean diversity bonus: {np.mean(diversity_bonuses):.3f}")
    print(f"  Std deviation: {np.std(diversity_bonuses):.3f}")
    print(f"  Min diversity: {np.min(diversity_bonuses):.3f}")
    print(f"  Max diversity: {np.max(diversity_bonuses):.3f}")
    
    # Show most and least diverse networks
    csv_sorted = csv_data_results.sort_values(by='DiversityBonus', ascending=False)
    
    print(f"\n📊 Most Diverse Networks (top 3):")
    for i in range(min(3, len(csv_sorted))):
        net_id = csv_sorted.iloc[i]['Network']
        bonus = csv_sorted.iloc[i]['DiversityBonus']
        rf = csv_sorted.iloc[i]['RecoveryFactor']
        print(f"  {net_id}: Diversity={bonus:.3f}, RF={rf:.2f}")
    
    print(f"\n📊 Least Diverse Networks (bottom 3):")
    for i in range(max(0, len(csv_sorted) - 3), len(csv_sorted)):
        net_id = csv_sorted.iloc[i]['Network']
        bonus = csv_sorted.iloc[i]['DiversityBonus']
        rf = csv_sorted.iloc[i]['RecoveryFactor']
        print(f"  {net_id}: Diversity={bonus:.3f}, RF={rf:.2f}")
    
    return csv_data_results



# Example usage:
"""
# In nextGen.py, after all filtering but before final ranking:

# Load indicators
indicators = nnEncoding.load_indicators()

# Calculate diversity bonuses
csv_data_results = add_diversity_scoring(
    csv_data_results, 
    expert_features, 
    indicators
)

# Update composite score to include diversity
rf_weight = config.resultsSelection.get('rfWeight', 0.45)
future_weight = config.resultsSelection.get('futureProfitWeight', 0.3)
frequency_weight = config.resultsSelection.get('tradeFrequencyWeight', 0.15)
diversity_weight = config.resultsSelection.get('diversityWeight', 0.1)

# Normalize weights
total_weight = rf_weight + future_weight + frequency_weight + diversity_weight
rf_weight /= total_weight
future_weight /= total_weight
frequency_weight /= total_weight
diversity_weight /= total_weight

csv_data_results['CompositeScore'] = (
    csv_data_results['NormalizedRF'] * rf_weight +
    csv_data_results['NormalizedFutureProfit'] * future_weight +
    csv_data_results['FrequencyScore'] * frequency_weight +
    csv_data_results['DiversityBonus'] * diversity_weight
)

print(f"\n📊 Updated composite scoring weights:")
print(f"   Recovery Factor: {rf_weight:.1%}")
print(f"   Future Profit: {future_weight:.1%}")
print(f"   Trade Frequency: {frequency_weight:.1%}")
print(f"   Diversity: {diversity_weight:.1%}")
"""