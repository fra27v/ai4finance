# rankTrainingResults.py
import pandas as pd
import sys
import config
import os
import numpy as np
import random


"""
Input:
- generation number
Output:
- Ranked results of neural network training and test in file: (generation)+rankedTrainingResultSuffix
"""

generationNumber=int(sys.argv[1])

def knee_index(scores: np.ndarray, sensitivity: float = 1.0) -> int:
    """
    Knee (elbow) finder using point-to-line distance in 2D.
    Returns index of max distance, scaled by sensitivity.
    """
    n = len(scores)
    if n < 3:
        return n
    x = np.arange(n, dtype=float)
    y = scores.astype(float)
    # Line between first and last point
    x1, y1 = x[0], y[0]
    x2, y2 = x[-1], y[-1]
    # Vectorized point-line distance formula
    numerator = np.abs((y2 - y1) * x - (x2 - x1) * y + x2*y1 - y2*x1)
    denom = np.sqrt((y2 - y1)**2 + (x2 - x1)**2) + 1e-12
    dists = numerator / denom
    k = int(np.argmax(dists))
    k = int(np.clip(round(k * sensitivity), 1, n))
    return k


def rank_training_results(generation,number_of_tests):
	"""
	Rank networks based on Accuracy & AUC composite score.
	Select top-N networks for backtesting.
	"""

	trainingScoresFile=f"{generation}{config.fileNames['generationDirectorySuffix']}.csv"
	if not os.path.exists(trainingScoresFile):
		raise FileNotFoundError(f"Training results file not found: {trainingScoresFile}")

	# Load results into DataFrame
	df = pd.read_csv(trainingScoresFile)
	if "Accuracy" not in df.columns or "AUC" not in df.columns:
		raise ValueError("CSV must contain Accuracy and AUC columns.")
	
	# Composite scoring
	w_acc = config.training["scoringWeights"]["accuracy"]
	w_auc = config.training["scoringWeights"]["auc"]
	df["Score"] = w_acc * df["Accuracy"] + w_auc * df["AUC"]

	# Sort by Score
	df_sorted = df.sort_values("Score", ascending=False)

	# Smart selection parameters (with safe defaults)
	smart = config.training.get("smartSelection", {})
	knee_sens = float(smart.get("kneeSensitivity", 1.0))
	min_rel_top = float(smart.get("minRelativeToTop", 0.88))
	min_pct = float(smart.get("minCompositePercentile", 0.60))
	explore_frac = float(smart.get("exploreFrac", 0.10))
	per_att_floor = int(smart.get("perAttentionFloor", 0))

	# Compute adaptive thresholds
	scores = df_sorted["Score"].values
	top_score = float(scores[0])
	rel_thresh = top_score * min_rel_top
	pct_thresh = float(np.quantile(scores, min_pct))
	hard_thresh = max(rel_thresh, pct_thresh)
	
	# Knee (plateau) cut
	knee = knee_index(scores, sensitivity=knee_sens)

	print("📊 Selection thresholds:")
	print(f"   • Top score: {top_score:.4f}")
	print(f"   • Relative threshold ({min_rel_top:.2f} of top): {rel_thresh:.4f}")
	print(f"   • Percentile threshold ({min_pct:.2f}): {pct_thresh:.4f}")
	print(f"   • Hard threshold (max of above): {hard_thresh:.4f}")
	print(f"   • Knee cutoff index: {knee} (≈ {knee/len(scores):.1%} of candidates)")

	# Core candidates: above threshold, up to knee
	core_mask = (df_sorted["Score"] >= hard_thresh)
	core_df = df_sorted[core_mask].iloc[:knee].copy()
	print(f"   • Core candidates after cutoff: {len(core_df)}")

	# Ensure a minimum number of survivors in early gens
	hard_min = int(smart.get("hardMinimum", 8))  # configurable in config
	if len(core_df) < hard_min:
		core_df = df_sorted.iloc[:min(hard_min, len(df_sorted), number_of_tests)].copy()
		print(f"   • Adjusted core candidates to hard minimum: {len(core_df)}")

	# Small random explore tail (from the remainder)
	remaining = df_sorted[~df_sorted["ID"].isin(core_df["ID"])]
	k_explore = int(max(0, round(explore_frac * len(core_df))))
	if k_explore > 0 and not remaining.empty:
		core_df = pd.concat([core_df, remaining.sample(min(k_explore, len(remaining)), random_state=42)], ignore_index=True)

	# Enforce one-per-Indicators (best Score wins) and cap by number_of_tests
	seen_feats = set()
	selected_rows = []
	for _, row in core_df.sort_values("Score", ascending=False).iterrows():
		feats = row["Indicators"]
		if feats in seen_feats:
			continue
		seen_feats.add(feats)
		selected_rows.append(row)
		if len(selected_rows) >= number_of_tests:
			break

	selected_df = pd.DataFrame(selected_rows)
	rankedFileName=f"{generation}{config.fileNames['rankedTrainingResultSuffix']}"
	selected_df.to_csv(rankedFileName, index=False)

	print(f"✅ Ranked {len(df)} networks for Gen {generation}.")
	print(f"📊 Selected {len(selected_df)} unique feature sets (cap {number_of_tests}).")
	print(f"💾 Backtest list → {rankedFileName}")


if __name__ == '__main__':
	number_of_tests=config.simulationParameters['numberOfTests']+1
	rank_training_results(generationNumber, number_of_tests)

