import os
import re
from datetime import datetime
import config
import sys
import csv
import numpy as np
from math import ceil

# helper functions for performance metrics walkthrough and Monte Carlo
def profit_factor(trade_pnls):
    if not trade_pnls:
        return 0.0
    gross_pos = sum(p for p in trade_pnls if p > 0)
    gross_neg = sum(p for p in trade_pnls if p < 0)
    return (gross_pos / abs(gross_neg)) if gross_neg < 0 else (999.0 if gross_pos > 0 else 0.0)

def max_drawdown_from_pnls(trade_pnls):
    """Compute max DD on cumulative PnL path."""
    if not trade_pnls:
        return 0.0
    cum = np.cumsum(trade_pnls)
    peaks = np.maximum.accumulate(cum)
    drawdowns = peaks - cum
    return float(np.max(drawdowns)) if len(drawdowns) else 0.0

def block_bootstrap_daily(daily_pnl_dict, n_bootstrap=300, block_size_days=1):
    """Returns dict with PF_p05, PF_median, DD_p95 from daily PnL bootstraps."""
    # Convert dict {date: pnl} -> ordered list by date
    if not daily_pnl_dict:
        return dict(PF_p05=0.0, PF_median=0.0, DD_p95=0.0)

    days = sorted(daily_pnl_dict.keys())
    daily = [daily_pnl_dict[d] for d in days]
    n = len(daily)
    if n == 0:
        return dict(PF_p05=0.0, PF_median=0.0, DD_p95=0.0)

    # build contiguous day-blocks
    blocks = []
    i = 0
    while i < n:
        blocks.append(daily[i:i+block_size_days])
        i += block_size_days

    pf_samples = []
    dd_samples = []
    for _ in range(n_bootstrap):
        # sample blocks with replacement to approx original length
        sampled = []
        while len(sampled) < n:
            sampled.extend(blocks[np.random.randint(0, len(blocks))])
        sampled = sampled[:n]

        # derive per-trade proxy from daily pnl? Here we use daily as “trades”
        pf = profit_factor(sampled)
        dd = max_drawdown_from_pnls(sampled)
        pf_samples.append(pf)
        dd_samples.append(dd)

    PF_p05 = float(np.percentile(pf_samples, 5))
    PF_mdn = float(np.median(pf_samples))
    DD_p95 = float(np.percentile(dd_samples, 95))
    return dict(PF_p05=PF_p05, PF_median=PF_mdn, DD_p95=DD_p95)

def safe_cfg(path, default):
    """Get nested config value; fall back to default if missing."""
    cur = globals().get('config', None)
    try:
        val = cur
        for key in path:
            val = val[key]
        return val
    except Exception:
        return default

def compute_walkforward_metrics(pnls, slices=3, min_trades=20, min_pf_gate=1.05):
    """Compute Walk-Forward stats on a list of trade PnLs."""
    if not pnls or len(pnls) < slices:
        return dict(Slices=0, MedianPF=0.0, HitRate=0.0, Stability=0.0)

    chunk_size = max(1, int(ceil(len(pnls) / slices)))
    slice_pfs = []
    for k in range(slices):
        sub = pnls[k*chunk_size:(k+1)*chunk_size]
        sub_pf = profit_factor(sub) if sub else 0.0
        slice_pfs.append(sub_pf)

    if not slice_pfs:
        return dict(Slices=0, MedianPF=0.0, HitRate=0.0, Stability=0.0)

    median_pf = float(np.median(slice_pfs))
    mean_pf = float(np.mean(slice_pfs))
    std_pf = float(np.std(slice_pfs))
    cv = (std_pf / mean_pf) if mean_pf != 0 else 0.0
    stability = 1.0 / (1.0 + cv)
    hits = sum(1 for pf in slice_pfs if pf >= min_pf_gate)
    hit_rate = hits / len(slice_pfs)

    return dict(Slices=len(slice_pfs), MedianPF=median_pf, HitRate=hit_rate, Stability=stability)


def compute_mc_metrics(daily_pnl_dict, n_bootstrap=300, block_size=1):
    """Compute Monte Carlo stats (PF_p05, PF_median, DD_p95) from daily PnL dict."""
    if not daily_pnl_dict:
        return dict(PF_p05=0.0, PF_median=0.0, DD_p95=0.0)
    return block_bootstrap_daily(daily_pnl_dict, n_bootstrap=n_bootstrap, block_size_days=block_size)


# --- 1. Configuration and Language Setup ---
simulationsDir = config.paths['simulationsDir']
language = config.simulationParameters['mt5Language']
brierScoreDataDir = config.paths['brierScoreDataDir'] # files in format brierScore_(nnId).csv, columns: ticket,nnValue

# Define MT5 report search strings based on language
if language == 1:  # French
    preResultString = "Profit Total Net:"
    preRateString = "Positions gagnantes"
    preFallString = "Solde Drawdown Maximal:"
    transactionsListString = "<b>Transactions</b>"
elif language == 2:  # Italian
    preResultString = "Profitto Totale Netto:"
    preRateString = "Operazioni di Trading in Profitto"
    preFallString = "Equità Drawdown Massima:"
    transactionsListString = "<b>Affari</b>"
else:  # Default to English
    preResultString = "Total Net Profit:"
    preRateString = "Profit Trades"
    preFallString = "Equity Drawdown Maximal:"
    transactionsListString = "<b>Deals</b>"

# --- 2. Date Split Configuration ---
# NOTE: Ensure these dates are correctly loaded from your config file!
temporalSplits = config.temporalSplits

# Convert split dates from config (e.g., '2024.01.08') into datetime objects for comparison
TEST_START = datetime.strptime(temporalSplits['test_start'] + " 00:00:00", '%Y.%m.%d %H:%M:%S')
VALIDATION_START = datetime.strptime(temporalSplits['validation_start'] + " 00:00:00", '%Y.%m.%d %H:%M:%S')

# --- Helper Functions for Brier Score ---

def calculate_brier_score(sum_of_squares, count):
    """Calculates the Mean Squared Error (Brier Score) from the sum of squared errors."""
    if count == 0:
        return 0.0
    return sum_of_squares / count

def load_brier_data(nn_id, brier_data_dir):
    """Loads NN probability data from the custom CSV file for quick lookup."""
    brier_file = os.path.join(brier_data_dir, f"brierScore_{nn_id}.csv")
    data = {}
    # Define the known dummy value for MT5/ticket errors
    DUMMY_TICKET_ID = "18446744073709551615"
    try:
        with open(brier_file, mode='r', newline='',encoding='utf-16') as file:
            # Assumes CSV columns: ticket,nnValue
            reader = csv.reader(file)
            # Skip header if present
            next(reader, None) 
            for row in reader:
                # Check if the row is complete (must have at least 2 columns)
                if len(row) < 2:
                    # Skip malformed or empty rows (e.g., blank line at end of file)
                    print(f"Warning: Skipping malformed row in brier score file for {nn_id}: {row}", file=sys.stderr)
                    continue

                # Check for the dummy ID before attempting conversion
                if row[0] == DUMMY_TICKET_ID:
                    # Skip this invalid row
                    continue
                # Key is the openTicket-1 to match your logic
                data[int(row[0])] = float(row[1]) 
    except FileNotFoundError:
        #print(f"Warning: Brier score file not found for {nn_id}", file=sys.stderr)
        pass
    except Exception as e:
        #print(f"Error reading brier score file for {nn_id}: {e}", file=sys.stderr)
        pass
    return data

# Function to calculate Sharpe Ratio
def calculate_sharpe_ratio(returns):
    """Calculates the Sharpe Ratio assuming a risk-free rate of 0."""
    if len(returns) < 2:
        return -1 # Not enough trades to calculate volatility
    
    import numpy as np
    
    # Calculate the mean (average) return
    mean_return = np.mean(returns)
    
    # Calculate the standard deviation (volatility) of returns
    std_dev_returns = np.std(returns)
    
    if std_dev_returns == 0:
        return np.inf if mean_return > 0 else 0.0 # Perfect consistency (infinite Sharpe)
    
    # Sharpe Ratio = (Mean Return - Risk-Free Rate) / Standard Deviation
    # Assuming Risk-Free Rate (rf) = 0 for trade-by-trade returns
    return mean_return / std_dev_returns

# --- 3. Output Header ---
# New header with professional names and explicit period splits
header = [
    "Network",
    "TotalNetProfit","WinRate","MaxDrawdown","RecoveryFactor",
    "TrainProfit","TrainTrades",
    "TestProfit","TestTrades",
    "ValidationProfit","ValidationTrades",
    "BrierTrain","BrierTest","BrierValidation","BrierGlobal",
    "SharpeValidation","SharpeTest",
    # Walk-Forward + Monte Carlo for Test
    "Test_WF_MedianPF","Test_WF_HitRate","Test_WF_Stability",
    "Test_MC_PF_p05","Test_MC_PF_Median","Test_MC_DD_p95",
    # Walk-Forward + Monte Carlo for Validation
    "Val_WF_MedianPF","Val_WF_HitRate","Val_WF_Stability",
    "Val_MC_PF_p05","Val_MC_PF_Median","Val_MC_DD_p95"
]
print(",".join(header))

# --- 4. Main Processing Loop ---
for file in os.listdir(simulationsDir):
    if file.endswith(".htm"):
        filename = os.path.join(file)
        nnId = filename.replace(".htm", "")
        
        # --- Initialization ---
        total_profit = -999999999.0
        win_rate = 0.0
        max_drawdown = 0.1 
        recovery_factor = 0.0
        
        # Tracking states
        resultFound, rateFound, fallFound = False, False, False
        transactionsListPassed = False
        
        # Per-period data tracking
        period_data = {
            'train': {'start_balance': 0.0, 'end_balance': 0.0, 'profit': 0.0, 'trades': 0, 'active': False, 'brier_sum_sq': 0.0, 'pnls': [], 'daily_profit': {}},
            'test': {'start_balance': 0.0, 'end_balance': 0.0, 'profit': 0.0, 'trades': 0, 'active': False, 'brier_sum_sq': 0.0, 'pnls': [], 'daily_profit': {}},
            'validation': {'start_balance': 0.0, 'end_balance': 0.0, 'profit': 0.0, 'trades': 0, 'active': False, 'brier_sum_sq': 0.0, 'pnls': [], 'daily_profit': {}}
        }
        found_any_transaction = False

        # --- Load Brier Score Data ---
        brier_data = load_brier_data(nnId, brierScoreDataDir)

        try:
            with open(os.path.join(simulationsDir, filename), 'r', encoding='utf16') as fp:
                for line in fp:
                    # --- A. Extract Full-Period Metrics ---
                    
                    # 1. Total Net Profit
                    if resultFound:
                        resultFound = False
                        resultSearch = re.search('<b>(.+)</b>', line)
                        if resultSearch:
                            resultStr = resultSearch.group(1).replace(" ", "")
                            total_profit = float(resultStr)
                    resultFound = preResultString in line
                    
                    # 2. Win Rate (%)
                    if rateFound:
                        rateFound = False
                        # Regex to capture the percentage from the line (e.g., <b>345(53.15%)</b>)
                        # Captures the number inside parenthesis without the %
                        resultSearch = re.search('<b>[0-9]+[^0-9]+([0-9\\.]+)%[^>]*</b>', line)
                        if resultSearch:
                            # Convert to decimal (e.g., 53.15 -> 0.5315)
                            win_rate = float(resultSearch.group(1)) / 100.0 
                    rateFound = preRateString in line 

                    # 3. Max Drawdown (in currency)
                    if fallFound:
                        fallFound = False
                        # Regex to capture the currency value before the percentage in parenthesis
                        resultSearch = re.search('<b>([^(]+)\\(.+\\)</b>', line)
                        if resultSearch:
                            max_drawdown = float(resultSearch.group(1).replace(" ", ""))
                    fallFound = preFallString in line
                    
                    # --- B. Process Transaction List for Period Splits ---
                    
                    if transactionsListString in line:
                        transactionsListPassed = True
                    
                    if transactionsListPassed:
                        # Regex to capture transaction date (Group 1) and Balance (Group 2)
                        resultSearch = re.search(
                            '<tr[^>]+><td>([0-9]{4}\\.[0-9]{2}\\.[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2})</td><td>([0-9]+)</td>.+<td>out</td.+<td>([0-9\\.\\s-]+)</td><td>[^>]*</td></tr>', 
                            line
                        )

                        if resultSearch:
                            dateStr = resultSearch.group(1)
                            openTicket = resultSearch.group(2)
                            balanceStr = resultSearch.group(3)
                            lineDate = datetime.strptime(dateStr, '%Y.%m.%d %H:%M:%S')
                            found_any_transaction = True

                            # the brier data key is openTicket-1: the opening ticket numeber (i.e. the out ticket minus one)
                            brier_data_key = int(openTicket)-1
                            nn_value = brier_data.get(brier_data_key)
                            
                            # Determine the current period
                            period = None
                            if lineDate < TEST_START:
                                period = 'train'
                            elif lineDate >= TEST_START and lineDate < VALIDATION_START:
                                period = 'test'
                            elif lineDate >= VALIDATION_START:
                                period = 'validation'

                            if period:
                                current_balance = float(balanceStr.replace(" ", ""))

                                if not period_data[period]['active']:
                                    # First transaction in this period
                                    period_data[period]['active'] = True
                                    period_data[period]['start_balance'] = current_balance
                                    period_data[period]['end_balance'] = current_balance
                                else:
                                    # Subsequent transaction: Calculate PnL and count as trade
                                    trade_profit = current_balance - period_data[period]['end_balance']
                                    
                                    # Only count and add profit if there was a balance change (i.e., a trade)
                                    if trade_profit != 0.0:
                                        period_data[period]['profit'] += trade_profit
                                        period_data[period]['trades'] += 1
                                        period_data[period]['pnls'].append(trade_profit)

                                        # Track profit by calendar day (lineDate is a datetime object)
                                        trade_date = lineDate.date() # Get YYYY-MM-DD only
                                        # Add the trade profit to the current day's total
                                        period_data[period]['daily_profit'][trade_date] = period_data[period]['daily_profit'].get(trade_date, 0.0) + trade_profit

                                        # --- Brier Score Calculation Logic ---
                                        if nn_value is not None:
                                            # Actual outcome Y: 1 for win (profit>0), 0 for loss/break-even (profit<=0)
                                            # The NN value (nnValue) is the predicted probability P-hat
                                            actual_outcome_y = 1 if trade_profit > 0.0 else 0
                                            # Squared error = (P-hat - Y)^2
                                            squared_error = (nn_value - actual_outcome_y) ** 2
                                            period_data[period]['brier_sum_sq'] += squared_error
                                        
                                    period_data[period]['end_balance'] = current_balance
                                    
        except Exception as e:
            # Print a warning and continue to the next file if an error occurs
            print(f"Error processing file {nnId}: {e}", file=sys.stderr) 
            continue

        # --- 5. Final Calculations and Output ---
        
        # Recovery Factor (Total Net Profit / Max Drawdown)
        if max_drawdown > 0 and total_profit != -999999999.0:
            # Max Drawdown (fall) is reported as a positive value by MT5.
            recovery_factor = total_profit / max_drawdown
        else:
            recovery_factor = 0.0

        # --- Brier Score Final Calculations ---
        brier_train_raw = calculate_brier_score(period_data['train']['brier_sum_sq'], period_data['train']['trades'])
        brier_test_raw = calculate_brier_score(period_data['test']['brier_sum_sq'], period_data['test']['trades'])
        brier_validation_raw = calculate_brier_score(period_data['validation']['brier_sum_sq'], period_data['validation']['trades'])
        
        global_sum_sq = period_data['train']['brier_sum_sq'] + period_data['test']['brier_sum_sq'] + period_data['validation']['brier_sum_sq']
        global_count = period_data['train']['trades'] + period_data['test']['trades'] + period_data['validation']['trades']
        brier_global_raw = calculate_brier_score(global_sum_sq, global_count)
        
        # Check if any Brier data was accumulated (sum_sq > 0). If not, set to -1.0.
        brier_train = brier_train_raw if period_data['train']['brier_sum_sq'] > 0 else -1.0
        brier_test = brier_test_raw if period_data['test']['brier_sum_sq'] > 0 else -1.0
        brier_validation = brier_validation_raw if period_data['validation']['brier_sum_sq'] > 0 else -1.0
        brier_global = brier_global_raw if global_sum_sq > 0 else -1.0

        # --- Calculate Validation Sharpe Ratio using Daily P&L ---
        # Get the list of non-zero daily profits. This is the time series of returns.
        daily_profits_list_val  = list(period_data['validation']['daily_profit'].values())
        # Only calculate if we have at least 2 daily returns for volatility measure
        sharpe_validation = calculate_sharpe_ratio(daily_profits_list_val )
        # --- Calculate Test Sharpe Ratio using Daily P&L ---
        daily_profits_list_test  = list(period_data['test']['daily_profit'].values())
        sharpe_test = calculate_sharpe_ratio(daily_profits_list_test )

        # --- Walk-Forward on TEST: slice pnls into N chronological chunks ---
        wf_enabled = safe_cfg(['walkforward', 'enabled'], True)
        wf_slices = safe_cfg(['walkforward', 'test_slices'], 3)
        wf_min_trades = safe_cfg(['walkforward', 'min_trades_per_slice'], 20)
        wf_min_pf = safe_cfg(['walkforward', 'min_pf_per_slice'], 1.05)

        mc_enabled = safe_cfg(['montecarlo', 'enabled'], True)
        n_boot = safe_cfg(['montecarlo', 'n_bootstrap'], 300)
        blk = safe_cfg(['montecarlo', 'block_size_days'], 1)

        # For TEST
        WF_Test = dict(Slices=0, MedianPF=0.0, HitRate=0.0, Stability=0.0)
        MC_Test = dict(PF_p05=0.0, PF_median=0.0, DD_p95=0.0)
        # For VALIDATION
        WF_Val = dict(Slices=0, MedianPF=0.0, HitRate=0.0, Stability=0.0)
        MC_Val = dict(PF_p05=0.0, PF_median=0.0, DD_p95=0.0)

        if wf_enabled:
            WF_Test = compute_walkforward_metrics(period_data['test']['pnls'],slices=wf_slices,min_trades=wf_min_trades,min_pf_gate=wf_min_pf)
            WF_Val = compute_walkforward_metrics(period_data['validation']['pnls'],slices=wf_slices,min_trades=wf_min_trades,min_pf_gate=wf_min_pf)

        if mc_enabled:
            MC_Test = compute_mc_metrics(period_data['test']['daily_profit'],n_bootstrap=n_boot,block_size=blk)
            MC_Val = compute_mc_metrics(period_data['validation']['daily_profit'],n_bootstrap=n_boot,block_size=blk)

        # Format the output line
        output_line = (
            f"{nnId},"
            f"{total_profit:.2f},"
            f"{win_rate*100:.4f},"
            f"{max_drawdown:.2f},"
            f"{recovery_factor:.4f},"
            f"{period_data['train']['profit']:.2f},"
            f"{period_data['train']['trades']},"
            f"{period_data['test']['profit']:.2f},"
            f"{period_data['test']['trades']},"
            f"{period_data['validation']['profit']:.2f},"
            f"{period_data['validation']['trades']},"
            f"{brier_train:.6f},"
            f"{brier_test:.6f},"
            f"{brier_validation:.6f},"
            f"{brier_global:.6f},"
            f"{sharpe_validation:.4f},"
            f"{sharpe_test:.4f},"
            # WF + MC (Test)
            f"{WF_Test['MedianPF']:.4f},"
            f"{WF_Test['HitRate']:.4f},"
            f"{WF_Test['Stability']:.4f},"
            f"{MC_Test['PF_p05']:.4f},"
            f"{MC_Test['PF_median']:.4f},"
            f"{MC_Test['DD_p95']:.2f},"
            # WF + MC (Validation)
            f"{WF_Val['MedianPF']:.4f},"
            f"{WF_Val['HitRate']:.4f},"
            f"{WF_Val['Stability']:.4f},"
            f"{MC_Val['PF_p05']:.4f},"
            f"{MC_Val['PF_median']:.4f},"
            f"{MC_Val['DD_p95']:.2f}"
        )
        
        print(output_line)