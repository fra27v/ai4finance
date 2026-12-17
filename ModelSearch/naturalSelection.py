import pandas as pd
import numpy as np
import sys
import config
import gc
from datetime import datetime

import nnEncoding

# --- Normalization helpers ---
def normalize(series):
    if series.max() == series.min():
        return series.apply(lambda _: 0.5)  # neutral if no variance
    return (series - series.min()) / (series.max() - series.min())

# --- Utility: normalize weights ---
def normalize_weights(weights: dict) -> dict:
    total = sum(weights.values())
    if total == 0:
        return weights
    return {k: v / total for k, v in weights.items()}

def _safe_div(num, den):
    den = den.replace(0, np.nan).fillna(np.nan)
    out = num.clip(lower=0) / den
    return out.fillna(0)

# --- Extract durations from config.temporalSplits ---
def parse_date(date_str):
    if date_str is None:
        return None
    try:
        return datetime.strptime(date_str, "%Y.%m.%d")
    except Exception:
        return None
    

# Main execution
def selection(currentGenerationNumber):
    print("\n" + "=" * 60)
    print(f"STARTING SELECTION FOR GENERATION {currentGenerationNumber}")
    resFile=config.fileNames['simulationResults']

    # Load expert features from ranked training results
    expert_features= {}
    nnRankedFile=str(currentGenerationNumber)+config.fileNames['rankedTrainingResultSuffix']
    csv_data_expert = pd.read_csv(nnRankedFile, header=0)
    totFeatures=len(csv_data_expert)
    for i in range(totFeatures):
        id_value = csv_data_expert.loc[i, 'ID']  # ID column
        expert_features[id_value] = {
            'Indicators': csv_data_expert.loc[i, 'Indicators'],
            'Model': csv_data_expert.loc[i, 'Model'],
            'Attention': csv_data_expert.loc[i, 'Attention']  # Attention column
        }

    # Load seeds from previous generation
    seedFileOld=str(currentGenerationNumber)+config.fileNames['seedFileSuffix']
    old_seed_data = pd.read_csv(seedFileOld, header=0)
    totFeatures = len(old_seed_data)
    print("getting old seeds from " + seedFileOld)
    for i in range(totFeatures):
        id_value = old_seed_data.loc[i, 'ID']  # ID column
        expert_features[id_value] = {
            'Indicators': old_seed_data.loc[i, 'Indicators'],
            'Model': old_seed_data.loc[i, 'Model'],
            'Attention': old_seed_data.loc[i, 'Attention']  # Attention column
        }


    # Load backtest results
    print("\nLoading backtest results from " + resFile)
    csv_data_results = pd.read_csv(resFile, header=0)

    # Filter out networks with no trades in any period
    print("\n" + "=" * 60)
    print("FILTERING NETWORKS")
    print("=" * 60)

    initial_count = len(csv_data_results)
    print(f"Initial networks: {initial_count}")

    # Calculate diversity bonuses
    # Import diversity functions
    from diversityEstimation import add_diversity_scoring
    indicators=nnEncoding.load_indicators()
    csv_data_results = add_diversity_scoring(csv_data_results, expert_features, indicators)

    # GA phase parameters
    phase = None
    sel_cfg = config.resultsSelection
    for name, p in sel_cfg["phases"].items():
        if currentGenerationNumber >= p["start"] and currentGenerationNumber <= p["end"]:
            phase = name
            break
    if not phase:
        phase = "late"  # default

    weights = sel_cfg["scoringSchedule"][phase].copy()
    print(f"📌 Base weights from phase '{phase}': {weights}")

    # Compute extra stats
    rf_var = csv_data_results["RecoveryFactor"].var()
    med_sharpe = csv_data_results["SharpeValidation"].median()
    div_mean = csv_data_results["DiversityBonus"].mean()

    print("\n" + "-" * 40)
    print("Current performance metrics:")
    print(f"📊 Recovery Factor variance: {rf_var:.4f}")
    print(f"📊 Median Sharpe ratio: {med_sharpe:.4f}")
    print(f"📊 Diversity mean: {div_mean:.4f}")
    print("\n" + "-" * 40)

    # Adjust rules
    adjustments = {}
    weightAdjustmentStep = sel_cfg.get("weightAdjustmentStep", 0.05)
    if div_mean < sel_cfg["adjustmentTriggers"]["min_div_mean"]:
        weights["diversity"] += weightAdjustmentStep
        weights["rf"] -= weightAdjustmentStep
        adjustments["low_diversity"] = f"+diversity, -rf ({weightAdjustmentStep}) - Diversity mean {div_mean:.4f}"

    if rf_var > sel_cfg["adjustmentTriggers"]["max_rf_var"]:
        weights["stability"] += weightAdjustmentStep
        weights["validationProfit"] -= weightAdjustmentStep
        adjustments["high_rf_var"] = f"+stability, -validationProfit ({weightAdjustmentStep}) - RF variance {rf_var:.4f}"

    if med_sharpe < sel_cfg["adjustmentTriggers"]["min_med_sharpe"] and phase != "early":
        sel_cfg["minCompositeRF"] = max(sel_cfg["increasedMinCompositeRF"], 0.2)
        adjustments["neg_sharpe"] = f"raised minCompositeRF - Median Sharpe {med_sharpe:.4f}"

    # Normalize back to sum = 1
    weights = normalize_weights(weights)

    print(f"⚖️ Adjusted weights after overrides: {weights}")
    if adjustments:
        print("📝 Adjustments applied:", adjustments)
    else:
        print("✅ No dynamic adjustments needed.")

    # Filter 1: Remove networks with 0 trades in any period
    csv_data_results = csv_data_results[
        (csv_data_results['TrainTrades'] > 0) &
        (csv_data_results['TestTrades'] > 0) &
        (csv_data_results['ValidationTrades'] > 0)
    ]
    after_trades_filter = len(csv_data_results)
    print(f"After removing 0-trade networks: {after_trades_filter} ({initial_count - after_trades_filter} removed)")

    # Filter 2: Minimum profit thresholds per period
    min_train_profit = config.resultsSelection['minTrainProfit']
    min_test_profit = config.resultsSelection['minTestProfit']
    min_total_profit = config.resultsSelection['minimumTotalGain']

    csv_data_results = csv_data_results[
        (csv_data_results['TrainProfit'] >= min_train_profit) &
        (csv_data_results['TestProfit'] >= min_test_profit) &
        (csv_data_results['TotalNetProfit'] >= min_total_profit)
    ]
    after_profit_filter = len(csv_data_results)
    print(f"After profit thresholds (Train>={min_train_profit}, Test>={min_test_profit}, Total>={min_total_profit}): {after_profit_filter} ({after_trades_filter - after_profit_filter} removed)")

    # Filter 2.5: MINIMUM TRADE FREQUENCY
    # Calculate trades per day for each period
    from datetime import datetime

    def days_between(date_str1, date_str2):
        d1 = datetime.strptime(date_str1, '%Y.%m.%d')
        d2 = datetime.strptime(date_str2, '%Y.%m.%d')
        return abs((d2 - d1).days)

    train_days = days_between(config.temporalSplits['train_start'], config.temporalSplits['train_end'])
    test_days = days_between(config.temporalSplits['test_start'], config.temporalSplits['test_end'])
    validation_days = days_between(config.temporalSplits['validation_start'], config.temporalSplits['validation_end'])

    csv_data_results['TrainTradesPerDay'] = csv_data_results['TrainTrades'] / train_days
    csv_data_results['TestTradesPerDay'] = csv_data_results['TestTrades'] / test_days
    csv_data_results['ValidationTradesPerDay'] = csv_data_results['ValidationTrades'] / validation_days
    csv_data_results['AvgTradesPerDay'] = (csv_data_results['TrainTradesPerDay'] + 
                                            csv_data_results['TestTradesPerDay'] + 
                                            csv_data_results['ValidationTradesPerDay']) / 3

    min_trades_per_day = config.resultsSelection.get('minTradesPerDay', 0.05)  # At least 1 trade per 20 days

    csv_data_results = csv_data_results[csv_data_results['AvgTradesPerDay'] >= min_trades_per_day]
    after_frequency_filter = len(csv_data_results)
    print(f"After trade frequency filter (≥{min_trades_per_day} trades/day): {after_frequency_filter} ({after_profit_filter - after_frequency_filter} removed)")

    if after_frequency_filter == 0:
        print("\n❌ ERROR: No networks passed trade frequency filter!")
        print("All strategies are too conservative. Consider:")
        print("  - Lowering NN threshold in strategy code")
        print("  - Relaxing minTradesPerDay in config.py")
        print("  - Checking if indicators are too restrictive")
        sys.exit(1)

    # Filter 3: Recovery factor threshold
    min_rf = config.resultsSelection['minCompositeRF']
    csv_data_results = csv_data_results[csv_data_results['RecoveryFactor'] >= min_rf]
    after_rf_filter = len(csv_data_results)
    print(f"After RF threshold (>={min_rf}): {after_rf_filter} ({after_profit_filter - after_rf_filter} removed)")


    # Filter 5: ADAPTIVE threshold on Recovery Factor
    # Take top N networks and use the Nth network's RF as dynamic minimum
    # This raises the bar when you have many good performers
    max_networks_to_select = config.resultsSelection.get('maximumNumberOfNetworksToRFSelection', 55)

    # Sort by RF first to find the adaptive threshold
    csv_data_results_sorted_by_rf = csv_data_results.sort_values(by=['RecoveryFactor'], ascending=False).reset_index(drop=True)

    adaptive_rf_threshold = config.resultsSelection['minCompositeRF']  # Start with static minimum
    if len(csv_data_results_sorted_by_rf) > max_networks_to_select:
        # If we have more networks than we want, use the Nth network's RF as threshold
        adaptive_rf_threshold = max(
            adaptive_rf_threshold,
            csv_data_results_sorted_by_rf.iloc[max_networks_to_select - 1]['RecoveryFactor']
        )
        print(f"\n📊 Adaptive RF threshold: {adaptive_rf_threshold:.2f} (top {max_networks_to_select} network's RF)")
    else:
        print(f"\n📊 Using static RF threshold: {adaptive_rf_threshold:.2f} (fewer than {max_networks_to_select} networks)")

    del csv_data_results_sorted_by_rf  # No longer needed
    gc.collect()
    #before filtering data results, get sorted by validation period profit for next adaptive filter
    csv_data_results_sorted_by_validation = csv_data_results.sort_values(by=['ValidationProfit'], ascending=False).reset_index(drop=True)

    #now filter data results by adaptive RF threshold
    csv_data_results = csv_data_results[csv_data_results['RecoveryFactor'] >= adaptive_rf_threshold]
    after_adaptive_rf = len(csv_data_results)
    print(f"After adaptive RF threshold: {after_adaptive_rf} networks")


    # Filter 6: ADAPTIVE threshold on Validation Profit
    # Among networks that passed RF filter, ensure validation profit is reasonable
    # Sort by validation profit to find adaptive threshold

    # use sorted by validation profit from before csv_data_results_sorted_by_validation
    min_validation_profit_static = config.resultsSelection['minValidationProfit']  # Can be 0 or negative in some cases
    adaptive_validation_threshold = min_validation_profit_static

    max_networks_to_select = config.resultsSelection.get('maximumNumberOfNetworksToValidationProfitSelection', 44)
    if len(csv_data_results_sorted_by_validation) > max_networks_to_select:
        # Use the Nth network's validation profit as adaptive minimum
        adaptive_validation_threshold = max(
            min_validation_profit_static,
            csv_data_results_sorted_by_validation.iloc[max_networks_to_select - 1]['ValidationProfit']
        )
        print(f"📊 Adaptive Validation Profit threshold: {adaptive_validation_threshold:.2f} (top {max_networks_to_select} network)")
    else:
        print(f"📊 Using static Validation Profit threshold: {adaptive_validation_threshold:.2f}")

    del csv_data_results_sorted_by_validation  # No longer needed
    gc.collect()
    csv_data_results = csv_data_results[csv_data_results['ValidationProfit'] >= adaptive_validation_threshold]
    after_adaptive_validation = len(csv_data_results)
    print(f"After adaptive Validation Profit threshold: {after_adaptive_validation} networks")

    if after_adaptive_validation == 0:
        print("\n❌ ERROR: No networks passed adaptive filters!")
        print("This shouldn't happen - check adaptive threshold logic")
        sys.exit(1)


    # Final ranking: Composite score combining RF (primary) and Validation Profit (secondary)
    # This ensures we select networks that are both robust AND perform well on validation data
    # Final ranking: Composite score combining multiple factors
    # This ensures we select networks that are robust, profitable, active, AND diverse
    csv_data_results['NormalizedRF'] = csv_data_results['RecoveryFactor'] / csv_data_results['RecoveryFactor'].max()
    csv_data_results['NormalizedValidationProfit'] = csv_data_results['ValidationProfit'] / csv_data_results['ValidationProfit'].max()

    # Non-linear trade frequency scoring: penalize very low activity more harshly
    # Uses sigmoid to create steep penalty below target frequency
    target_trades_per_day = config.resultsSelection.get('targetTradesPerDay', 0.2)
    csv_data_results['FrequencyScore'] = csv_data_results['AvgTradesPerDay'].apply(
        lambda x: 1.0 / (1.0 + np.exp(-10 * (x - target_trades_per_day)))  # Sigmoid centered at target
    )

    # Calculate stability bonuses

    # Add BrierGlobal as a calibration penalty (lower is better)
    # Normalize it and invert so that well-calibrated models score higher
    if "BrierGlobal" in csv_data_results.columns:
        brier_norm = 1 - normalize(csv_data_results["BrierGlobal"])
    else:
        brier_norm = 0.5  # default neutral value if missing

    # Normalize Sharpe separately to [0,1]
    sharpe_val_norm = normalize(csv_data_results["SharpeValidation"].fillna(0)) #before: added to stability score (0.2)
    sharpe_test_norm = normalize(csv_data_results["SharpeTest"].fillna(0)) #before: added to stability score (0.2)

    ppt_val = csv_data_results["ValidationProfit"] / (csv_data_results["ValidationTrades"].replace(0, 1))
    ppt_test = csv_data_results["TestProfit"] / (csv_data_results["TestTrades"].replace(0, 1))
    # Sign consistency: both profitable or both losing
    sign_consistency = ((ppt_val * ppt_test) > 0).astype(float)
    # Ratio of magnitudes (in [0,1])
    den = np.maximum(np.maximum(abs(ppt_val), abs(ppt_test)), 1e-12)
    ppt_ratio = (np.minimum(abs(ppt_val), abs(ppt_test)) / den)
    # Combined stability per trade
    ppt_stability = (0.7 * ppt_ratio + 0.3 * sign_consistency).clip(0, 1)
    csv_data_results["PPTStability"] = ppt_stability  # temporarily repurpose column

    # Avoid division by zero
    wf_stability = csv_data_results["Val_WF_Stability"].fillna(0)
    mc_ratio     = (csv_data_results["Val_MC_PF_p05"] / csv_data_results["Val_MC_PF_Median"].replace(0,1)).fillna(0)
    # Combine WF and MC stability into single stability score
    dd_penalty = 1 / (1 + csv_data_results["Val_MC_DD_p95"].fillna(0))
    stability_score = (
        0.3 * wf_stability +
        0.3 * mc_ratio +
        0.2 * dd_penalty +
        0.2 * ppt_stability
    ).clip(0, 1)


    # Combine into StabilityScore
    stability_score = normalize(stability_score)
    csv_data_results["StabilityScore"] = stability_score


    splits = config.temporalSplits
    test_start  = parse_date(splits["test_start"])
    test_end    = parse_date(splits["test_end"])
    val_start   = parse_date(splits["validation_start"])
    val_end     = parse_date(splits["validation_end"])
    # Compute durations (in days)
    test_days = (test_end - test_start).days
    val_days  = (val_end - val_start).days
    # Normalize to 1.0
    total_days = test_days + val_days
    w_test = test_days / total_days
    w_val  = val_days  / total_days
    # Period RF proxies (profit / MC DD p95)
    rf_val  = _safe_div(csv_data_results["ValidationProfit"], csv_data_results["Val_MC_DD_p95"])
    rf_test = _safe_div(csv_data_results["TestProfit"],       csv_data_results["Test_MC_DD_p95"])
    # Harmonic mean → penalizes imbalance between periods
    # Weighted harmonic mean using durations as weights
    rf_weighted_hmean = 1.0 / ((w_val / (rf_val + 1e-6)) + (w_test / (rf_test + 1e-6)))
    rf_weighted_hmean = rf_weighted_hmean.fillna(0)
    csv_data_results["RF_PeriodBlend"] = normalize(rf_weighted_hmean)

    # Get weights from config
    rf_weight = weights["rf"]
    RF_PeriodBlend_weight = weights["RF_PeriodBlend"]
    validation_weight = weights["validationProfit"]
    frequency_weight = weights["tradeFrequency"]
    diversity_weight = weights["diversity"]
    stabilityWeight = weights["stability"]
    brierWeight = weights.get("brier", 0.0)

    csv_data_results['CompositeScore'] = (
        csv_data_results['NormalizedRF'] * rf_weight +
        csv_data_results['RF_PeriodBlend'] * RF_PeriodBlend_weight +
        csv_data_results['NormalizedValidationProfit'] * validation_weight +
        csv_data_results['FrequencyScore'] * frequency_weight +
        csv_data_results['DiversityBonus'] * diversity_weight +
        csv_data_results['StabilityScore'] * stabilityWeight +
        brier_norm * brierWeight
    )

    # Final sorting for next generation
    csv_data_results = csv_data_results.sort_values(by=['CompositeScore'], ascending=False).reset_index(drop=True)

    print(f"\nFinal selected networks for next generation: {len(csv_data_results)}")
    # Save full scored dataframe for offline analysis
    output_path = f"scored_results_G{currentGenerationNumber}.csv"
    csv_data_results.to_csv(output_path, index=False)
    print("\n" + "=" * 60)	

