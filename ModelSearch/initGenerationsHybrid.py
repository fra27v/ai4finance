import os
import csv
import random
import numpy as np
import tensorflow as tf
import config
import nnEncoding

# =========================
# Parameters from config.py
# =========================
DATA_FILE   = config.fileNames['trainTfDataset']
POP_FILE    = f"1{config.fileNames['populationFileSuffix']}"
POP_SIZE    = 13  # number of individuals to generate
MIN_FEATS   = 5
MAX_FEATS   = 20

ATTN_TYPES = list(config.attentionTypes.values())  # ["M", "S", "D"]

# =========================
# Load indicators
# =========================
indicators = nnEncoding.load_indicators()

# Start ID counter from existing population file (if any)
idCounter = nnEncoding.get_initial_id_counter(POP_FILE)

# =========================
# Estimate feature variances from TFRecord
# =========================
def extract_variances_from_tfrecord(file_path, num_samples=5000):
    """Read a subset of TFRecord samples and compute per-feature variance."""
    raw_dataset = tf.data.TFRecordDataset(file_path)

    feature_description = {
        "features": tf.io.FixedLenFeature([len(indicators)], tf.float32),
        "label": tf.io.FixedLenFeature([], tf.int64),
    }

    def _parse_fn(example_proto):
        return tf.io.parse_single_example(example_proto, feature_description)

    parsed_dataset = raw_dataset.map(_parse_fn)

    features_list = []
    for i, example in enumerate(parsed_dataset.take(num_samples)):
        features_list.append(example["features"].numpy())
    features_array = np.array(features_list)

    variances = np.var(features_array, axis=0)
    return variances

variances = extract_variances_from_tfrecord(DATA_FILE)
print(f"Computed variances for {len(indicators)} indicators")

# =========================
# Individual generator
# =========================
def generate_individual(ind_id, indicators, variances):
    num_selected = random.randint(MIN_FEATS, MAX_FEATS)

    # Bias toward features with higher variance
    probs = variances / variances.sum()
    selected_features = np.random.choice(
        indicators,
        size=num_selected,
        replace=False,
        p=probs
    ).tolist()

    # Encode DNA
    aSelection = nnEncoding.listToIndicatorsDict(indicators, selected_features)
    hexCode = nnEncoding.encodeDna(indicators, aSelection)

    # Random model architecture
    num_layers = random.randint(1, 3)
    layers = [random.randint(8, 32) for _ in range(num_layers)]
    model_arch = "x".join(str(n) for n in layers)

    # Random attention type
    attention = random.choice(ATTN_TYPES)

    # Debug info
    print(f"Generated 1G{ind_id}: {len(selected_features)} features")
    print(f"  Model={model_arch}, Attention={attention}")
    print(f"  Features={selected_features}")

    return [f"1G{ind_id}", hexCode, model_arch, attention]

# =========================
# Population generation
# =========================
header = ["ID", "Indicators", "Model", "Attention"]

file_exists = os.path.isfile(POP_FILE)

with open(POP_FILE, "a", newline="") as f:
    writer = csv.writer(f)

    # Write header only if creating new file
    if not file_exists:
        writer.writerow(header)

    for i in range(POP_SIZE):
        ind_id = idCounter + i
        individual = generate_individual(ind_id, indicators, variances)
        writer.writerow(individual)

print(f"Initial population extended with {POP_SIZE} new individuals into '{POP_FILE}'")
