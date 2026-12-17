import csv
import sys
import os
import nnEncoding
import decodeNN
import config

###############################################
#   SIMPLE BRUTE FORCE PAIRS & TRIPLETS
#   Base model provided as argument
###############################################

if len(sys.argv) < 2:
    print("Usage: python bruteForcePairsTriplets_simple.py <NetID>")
    sys.exit(1)

NET_ID = sys.argv[1]

SYNERGY_FILE = "indicator_synergy_candidates.csv"

if not os.path.exists(SYNERGY_FILE):
    print(f"ERROR: synergy file not found: {SYNERGY_FILE}")
    sys.exit(1)

# ----------------------------------------------------------------------
# 1. Load all indicators and base model indicators
# ----------------------------------------------------------------------
all_indicators = nnEncoding.load_indicators()

base_features_hex = nnEncoding.getFeaturesFromArchive(NET_ID)
if base_features_hex == "":
    print(f"ERROR: Could not find features for model {NET_ID}")
    sys.exit(1)

base_indicator_list = decodeNN.decodeIndicators(base_features_hex, all_indicators)
base_set = set(base_indicator_list)

# ----------------------------------------------------------------------
# Retrieve Model and Attention from archive
# ----------------------------------------------------------------------
base_details = nnEncoding.getNetDetailsFromArchive(NET_ID)
print(f"Base features: {base_details}")
base_model_str = base_details['Model']
base_attention_str = base_details['Attention']

print(f"Base model: {NET_ID}")
print(f"Model: {base_model_str}")
print(f"Attention: {base_attention_str}")
print(f"Indicators: {len(base_set)}\n")

# ----------------------------------------------------------------------
# 2. Load synergy candidate rows
# ----------------------------------------------------------------------
pairs = []
triplets = []

with open(SYNERGY_FILE, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        t = row["type"].strip()
        i1 = row["i1"].strip()
        i2 = row["i2"].strip()
        i3 = row["i3"].strip()

        if t == "pair" and i1 and i2:
            pairs.append([i1, i2])
        elif t == "triplet" and i1 and i2 and i3:
            triplets.append([i1, i2, i3])

# ----------------------------------------------------------------------
# 3. Prepare output population file
# ----------------------------------------------------------------------
current_gen = nnEncoding.get_current_generation()
out_file = f"{current_gen}Gpopulation_pairsTriplets.csv"

header = ["ID", "Indicators", "Model", "Attention"]

if not os.path.exists(out_file):
    with open(out_file, "w") as fout:
        writer = csv.writer(fout)
        writer.writerow(header)

start_counter = nnEncoding.get_initial_id_counter(out_file)

print(f"Writing new population file: {out_file}")

# ----------------------------------------------------------------------
# 4. Generate new population entries
# ----------------------------------------------------------------------
with open(out_file, "a", newline="") as fout:
    writer = csv.writer(fout)
    counter = start_counter

    # ---- pairs ----
    for p in pairs:
        new_list = sorted(list(base_set.union(p)))
        sel_dict = nnEncoding.listToIndicatorsDict(all_indicators, new_list)
        dna = nnEncoding.encodeDna(all_indicators, sel_dict)

        new_id = f"{current_gen}G{counter}"
        counter += 1

        writer.writerow([new_id, dna, base_model_str, base_attention_str])
        print("Added pair:", p, "->", new_id)

    # ---- triplets ----
    for t in triplets:
        new_list = sorted(list(base_set.union(t)))
        sel_dict = nnEncoding.listToIndicatorsDict(all_indicators, new_list)
        dna = nnEncoding.encodeDna(all_indicators, sel_dict)

        new_id = f"{current_gen}G{counter}"
        counter += 1

        writer.writerow([new_id, dna, base_model_str, base_attention_str])
        print("Added triplet:", t, "->", new_id)

print("\nDONE.\n")
