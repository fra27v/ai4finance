import os
import pandas as pd
import numpy as np

# ----------------------------------------------------------
# USER PARAMETERS
# ----------------------------------------------------------
GENERATION_FOLDER = "./scores"      # where your scored_results_Gxx.csv files are
TOP_K = 5                     # number of elites monitored
LAST_N = 5                    # last N generations to evaluate convergence
DELTA_SCORE_THRESHOLD = 0.015 # <1.5% improvement across LAST_N gens
DELTA_RF_THRESHOLD = 0.02     # <2% RF improvement
DELTA_VALPROF_THRESHOLD = 0.02 # <2% ValProfit improvement
# ----------------------------------------------------------


def load_last_generations(folder):
    files = [f for f in os.listdir(folder) if f.startswith("scored_results_G") and f.endswith(".csv")]
    files_sorted = sorted(files, key=lambda x: int(x.split("G")[1].split(".")[0]))
    
    last_files = files_sorted[-LAST_N:]
    print("\n🔎 Evaluating generations:", last_files)

    dfs = []
    for f in last_files:
        df = pd.read_csv(os.path.join(folder, f))
        df["Generation"] = int(f.split("G")[1].split(".")[0])
        dfs.append(df)
    
    return dfs, last_files


def evaluate_convergence(dfs):
    elites_by_generation = []
    composite_scores = []
    normalized_rf = []
    val_profits = []
    
    for df in dfs:
        df_sorted = df.sort_values("CompositeScore", ascending=False)
        top = df_sorted.head(TOP_K)

        elites_by_generation.append(top["Network"].tolist())
        composite_scores.append(top["CompositeScore"].mean())
        normalized_rf.append(top["NormalizedRF"].mean())
        val_profits.append(top["NormalizedValidationProfit"].mean())
    
    return elites_by_generation, composite_scores, normalized_rf, val_profits


def check_plateau(values, threshold, label):
    start = values[0]
    end = values[-1]
    improvement = (end - start) / max(abs(start), 1e-9)

    print(f"• {label} improvement last {LAST_N} gens: {improvement*100:.2f}%")

    return abs(improvement) < threshold


def check_top_k_stability(elites):
    # Count how many networks appear in **every** generation
    flattened = sum(elites, [])
    counts = {net: flattened.count(net) for net in set(flattened)}
    stable = [net for net, cnt in counts.items() if cnt == len(elites)]
    return stable, counts


# ----------------------------------------------------------
# MAIN LOGIC
# ----------------------------------------------------------
dfs, gen_files = load_last_generations(GENERATION_FOLDER)

elites, comp_scores, rf_vals, val_profits = evaluate_convergence(dfs)

print("\n===========================================")
print("🔍 GA Convergence Analysis")
print("===========================================\n")

# 1. Top-K stability
stable_elites, count_dict = check_top_k_stability(elites)

print("Top-K members by generation:")
for g, e in zip(gen_files, elites):
    print(f"  {g}: {e}")

print("\nNetworks appearing in **all** last generations:")
print(stable_elites)


# 2. Check score plateau
plateau_score = check_plateau(comp_scores, DELTA_SCORE_THRESHOLD, "CompositeScore")

# 3. Check Recovery Factor plateau
plateau_rf = check_plateau(rf_vals, DELTA_RF_THRESHOLD, "NormalizedRF")

# 4. Check Validation Profit plateau
plateau_val = check_plateau(val_profits, DELTA_VALPROF_THRESHOLD, "ValidationProfit")


# ----------------------------------------------------------
# FINAL DECISION
# ----------------------------------------------------------
print("\n===========================================")
print("✅ FINAL RECOMMENDATION")
print("===========================================\n")

criteria_met = (
    plateau_score and 
    plateau_rf and 
    plateau_val and
    len(stable_elites) >= TOP_K - 1 # at least 4/5 elites stable
)

if criteria_met:
    print("✅ **You can safely stop the GA.**")
    print("The last generations are fully converged.")
else:
    print("⏳ **Do NOT stop yet.**")
    print("The GA has not fully converged. Consider running 5 more generations.")

print("\nDebug info:")
print(f"- Plateau CompositeScore: {plateau_score}")
print(f"- Plateau RF: {plateau_rf}")
print(f"- Plateau Validation Profit: {plateau_val}")
print(f"- Stable Top-K count: {len(stable_elites)}/{TOP_K}")
