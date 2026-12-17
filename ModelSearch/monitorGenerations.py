# monitor_generations.py
import pandas as pd
import matplotlib.pyplot as plt
import glob
import os

def plot_metric_over_generations(folder="scores", metrics=None, output_dir="evolution_plots"):
    if metrics is None:
        metrics = [
            "RecoveryFactor",
            "NormalizedValidationProfit",
            "StabilityScore",
            "CompositeScore",
            "DiversityBonus",
        ]

    os.makedirs(output_dir, exist_ok=True)

    files = sorted(glob.glob(os.path.join(folder, "scored_results_G*.csv")))
    if not files:
        print("❌ No scored_results_G*.csv files found in", folder)
        return

    print(f"📂 Found {len(files)} generations to analyze in {folder}")

    # Collect data across generations
    gen_data = {}
    for file in files:
        try:
            gen = int(file.split("scored_results_G")[-1].split(".")[0])
        except:
            continue
        df = pd.read_csv(file)
        df["Generation"] = gen
        gen_data[gen] = df

    all_data = pd.concat(gen_data.values(), ignore_index=True)

    for metric in metrics:
        if metric not in all_data.columns:
            print(f"⚠️ Metric '{metric}' not found in CSVs, skipping...")
            continue

        # --------------------
        # 1. Distribution plots
        # --------------------
        plt.figure(figsize=(10, 6))
        for gen, df in gen_data.items():
            plt.hist(df[metric], bins=30, alpha=0.5, label=f"G{gen}")
        plt.title(f"Distribution of {metric} across generations")
        plt.xlabel(metric)
        plt.ylabel("Count")
        plt.legend()
        hist_path = os.path.join(output_dir, f"{metric}_distribution.png")
        plt.savefig(hist_path)
        plt.close()
        print(f"✅ Saved histogram → {hist_path}")

        # --------------------
        # 2. Trend plots (mean & median)
        # --------------------
        plt.figure(figsize=(10, 6))
        trend = all_data.groupby("Generation")[metric].agg(["mean", "median"])
        plt.plot(trend.index, trend["mean"], marker="o", label="Mean")
        plt.plot(trend.index, trend["median"], marker="s", label="Median")
        plt.title(f"Evolution of {metric} (mean & median)")
        plt.xlabel("Generation")
        plt.ylabel(metric)
        plt.legend()
        line_path = os.path.join(output_dir, f"{metric}_trend.png")
        plt.savefig(line_path)
        plt.close()
        print(f"✅ Saved trend plot → {line_path}")

if __name__ == "__main__":
    plot_metric_over_generations()
