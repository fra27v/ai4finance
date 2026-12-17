import os
import json
import numpy as np
import pandas as pd
from itertools import combinations
from sklearn.feature_selection import mutual_info_classif
from scipy.stats import spearmanr
import tensorflow as tf

# ---------------------------------------------------------------------
# PROJECT-SPECIFIC IMPORTS
# ---------------------------------------------------------------------
import nnEncoding
from nnDataset import load_tfrecord
import config

# ---------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------
TOP_N = 12   # number of best indicators to keep
OUTPUT_JSON = "indicator_synergy_candidates.json"
OUTPUT_CSV  = "indicator_synergy_candidates.csv"

TARGET_NAME = "Res"   # your binary classification output (0/1)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# LOAD DATASET FROM TFRECORD
# ---------------------------------------------------------------------
def load_full_dataset_from_tfrecord():
    """
    Loads your TFRecord dataset defined in config.fileNames['trainTfDataset'].
    Retrieves X (features) and y (labels) as numpy arrays.
    """

    # Load indicator names
    indicators = nnEncoding.load_indicators()
    num_features = len(indicators)

    # TFRecord file
    train_tfrecord = config.fileNames['trainTfDataset']

    print(f"Loading TFRecord dataset: {train_tfrecord}")

    dataset = load_tfrecord(train_tfrecord, num_features)

    X_list = []
    y_list = []

    for features, label in dataset:
        X_list.append(features.numpy())
        y_list.append(int(label.numpy()))

    X = np.array(X_list)
    y = np.array(y_list)

    df = pd.DataFrame(X, columns=indicators)
    df[TARGET_NAME] = y

    return df, indicators


# ---------------------------------------------------------------------
# FEATURE SCORING
# ---------------------------------------------------------------------
def compute_mutual_information(df, indicators):
    X = df[indicators].values
    y = df[TARGET_NAME].values.astype(int)
    mi = mutual_info_classif(X, y, discrete_features=False, random_state=123)
    return dict(zip(indicators, mi))


def compute_spearman(df, indicators):
    y = df[TARGET_NAME]
    corr = {}
    for col in indicators:
        rho, _ = spearmanr(df[col], y)
        corr[col] = abs(rho)  # absolute correlation
    return corr


def normalize_scores(scores):
    vals = np.array(list(scores.values()))
    if np.max(vals) == 0:
        return {k: 0.0 for k in scores}
    vals = vals / np.max(vals)
    return {k: float(v) for k, v in zip(scores.keys(), vals)}


# ---------------------------------------------------------------------
# BUILD PAIRS & TRIPLETS
# ---------------------------------------------------------------------
def build_synergy_candidates(top_inds):
    pairs = list(combinations(top_inds, 2))
    triplets = list(combinations(top_inds, 3))
    return {
        "top_indicators": top_inds,
        "pairs": [list(p) for p in pairs],
        "triplets": [list(t) for t in triplets]
    }


def save_outputs(data):
    # JSON
    with open(OUTPUT_JSON, "w") as f:
        json.dump(data, f, indent=4)

    # CSV
    rows = []
    for p in data["pairs"]:
        rows.append(["pair"] + p + [""])
    for t in data["triplets"]:
        rows.append(["triplet"] + t)

    pd.DataFrame(rows, columns=["type", "i1", "i2", "i3"]).to_csv(OUTPUT_CSV, index=False)


# ---------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------
def main():

    print("=== Loading full TFRecord dataset ===")
    df, indicators = load_full_dataset_from_tfrecord()

    print(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"Indicators detected ({len(indicators)}):")
    print(indicators)

    print("\n=== Scoring indicators: MI + Spearman ===")
    mi_scores = compute_mutual_information(df, indicators)
    corr_scores = compute_spearman(df, indicators)

    mi_norm = normalize_scores(mi_scores)
    corr_norm = normalize_scores(corr_scores)

    # Combined weighted score
    combined = {
        ind: 0.6 * mi_norm[ind] + 0.4 * corr_norm[ind]
        for ind in indicators
    }

    sorted_inds = sorted(combined.keys(), key=lambda k: combined[k], reverse=True)
    top_inds = sorted_inds[:TOP_N]

    print(f"\n=== Top {TOP_N} indicators ===")
    for ind in top_inds:
        print(f"{ind}: {combined[ind]:.4f}")

    print("\n=== Building synergy pairs + triplets ===")
    synergy_data = build_synergy_candidates(top_inds)

    save_outputs(synergy_data)

    print("\nDONE.")
    print(f"Saved:")
    print(f" - {OUTPUT_JSON}")
    print(f" - {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
