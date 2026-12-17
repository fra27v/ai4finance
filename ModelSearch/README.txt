Instructions
1. copy the folder and rename it
2. Setup parameters in config.py and config.bat; in particular pay attention to
	a. FromDate
	b. ToDate
	c. Symbol
	d. temporalSplits
3. execute the expert to collect raw data via the scripts in the data collect folder
4. run simplifyDataset.py to isolate meaningful features
5. run dataPreTreatment.py and initGenerations.bat to setup the initial population
6. If there are changes in the code, adapt MQL_Template.txt
7. Create local copy of Metatrader via createAllPortableInstances.bat
8. run "nnLoop.py" to train and select the neural networks
	a. change totalGenerations to change the number of generations tested
9. Once the GA converges, run the bruteForce.py script to create a generation done by top models plus 1 indicator
	a. this should perform local search around top models
	b. run this a couple of times (or unless you see improvements)
10. List top models in liveCandidates.txt and run backtest on future unseen data via runFutureBatch.py
11. Select the top model for live and create an ID card (generate_identity_card.py) 

Utilities:
 - zeroMQCommands.py : used to send custom commands to ZMQ Server
 - monitorGenerations.py : extracts stats on the GA

 Description:
 # Neural Genetic Trading System

## Overview

This project implements a **Genetic Algorithm–driven Neural Architecture Search (NAS)** framework designed for automated discovery, training, and evolution of trading-oriented neural networks.  
It combines **deep learning**, **feature engineering**, and **genetic optimization** to evolve models that are both profitable and stable across market regimes.

The framework is **generic and symbol-agnostic** — adaptable to any instrument, timeframe, or direction — and designed for scalable research and deployment.

---

## System Architecture

Each generation follows a full training–testing–evolution loop coordinated by `nnLoop.py`.

### Pipeline

| Step | Module | Description |
|------|---------|-------------|
| 1 | `nnEncoding.py` | Encodes market data and features into neural-ready tensors |
| 2 | `NN_sequencial.py` | Builds model architectures dynamically from genetic encodings |
| 3 | Training | Trains each network with mixed-precision optimization |
| 4 | Evaluation | Computes accuracy, AUC, and trading metrics |
| 5 | `rankTrainingResults.py` | Ranks networks by composite scores |
| 6 | `testOrchestrator.py` | Backtests selected networks on historical data |
| 7 | `nextGen.py` | Selects survivors and breeds the next generation |
| 8 | `checkpoint.py` | Provides safe resume points across all stages |

Checkpointing ensures robustness and continuity even after interruptions.

---

## Data Management and Encoding

### Temporal Splits

All datasets are divided into distinct time windows for proper generalization testing.

| Period | Purpose | Typical Duration | Used For |
|---------|----------|------------------|----------|
| Train | Model fitting | Multi-year | NN training |
| Test | In-sample validation | 6–12 months | Overfitting control |
| Validation | Out-of-sample testing | ~18 months | Selection scoring |
| Future | Forward/live unseen | Ongoing | Forward evaluation |

Durations are defined in `config.temporalSplits` and are also used to compute duration-weighted metrics such as `RF_PeriodBlend`.

---

### Feature Encoding

Each candidate model’s feature set is encoded as a chromosome string.


This encoding defines:
- Indicator types (volatility, momentum, trend, volume)
- Lookback windows and parameters
- Normalization and scaling
- Feature activation or deactivation
- Transformation mode (SMA, RSI, MACD, ATR, etc.)

`nnEncoding.py` handles:
- Normalization (zero mean, unit variance)
- Temporal alignment between datasets
- Tensor shaping for Keras input `(timesteps, features)`

---

## Smart Initial Population

The first generation is not random.  
A structured initialization mechanism creates a diverse, balanced, and viable population before GA evolution begins.

Population seeds are derived from:
- Distinct indicator clusters (minimizing correlation overlap)
- Variable network shapes (e.g. 15×21, 15×28, 15×15×21)
- Attention depth modes (`S`, `M`, `D`)
- Controlled randomness in dropout, batch norm, and activation

This “smart seeding” prevents the GA from wasting cycles on degenerate architectures and accelerates early convergence.

---

## Neural Network Architecture

Each model is built dynamically in `NN_sequencial.py` based on its chromosome definition.

### Core Design

- Framework: TensorFlow / Keras  
- Layers: Dense hybrids  
- Optional attention layers for sequence learning  
- Tunable dropout and batch normalization  
- Depth and neuron ratios defined by genetic code  

Example structure:

```python
Input (shape=(timesteps, features))
 ↓
Dense(23, activation='relu')
 ↓
Dense(51, activation='relu')
 ↓
Dropout(0.3)
 ↓
Dense(1, activation='sigmoid')

### Training Setup

| Parameter      | Setting                                                     |
|----------------|-------------------------------------------------------------|
| Loss           | Binary cross-entropy                                        |
| Optimizer      | Adam (wrapped with LossScaleOptimizer for mixed precision)  |
| Metrics        | BinaryAccuracy, AUC                                         |
| Batch Size     | 128–512 (adaptive via config)                               |
| Epochs         | 30–60 with EarlyStopping on `val_loss`                      |
| Regularization | Dropout (0.2–0.5), optional BatchNorm, L1/L2 on Dense       |
| Precision      | `mixed_float16`                                             |

---

## Evaluation Metrics

After training and backtesting, each model reports:

| Metric                      | Description                                                                 |
|-----------------------------|-----------------------------------------------------------------------------|
| Accuracy, AUC               | Classification quality at the label level                                   |
| Profit / Max Drawdown       | Core trading performance                                                    |
| Recovery Factor (RF)        | Profit / Max Drawdown                                                       |
| Monte Carlo (MC)            | PF distribution (p05/median) and DD p95 under randomization                 |
| Walk-Forward (WF)           | Per-slice PF median, hit rate, and stability (dispersion across slices)     |
| Sharpe (Test & Validation)  | Daily P&L Sharpe per period (computed from daily returns)                   |
| Brier Score                 | Probability calibration error                                               |
| RF_PeriodBlend              | Duration-weighted harmonic mean of period RFs (Test vs Validation)          |
| DiversityBonus              | Genome dissimilarity vs survivor set                                        |
| FrequencyScore              | Trades-per-day normalization                                                |

---

## Composite Scoring
Each model’s fitness is a weighted sum of normalized components:
CompositeScore =
	w_rf * NormalizedRF +
	w_rfblend * RF_PeriodBlend +
	w_valprofit * NormalizedValidationProfit +
	w_stab * StabilityScore +
	w_div * DiversityBonus +
	w_freq * FrequencyScore +
	w_brier * (1 - BrierNorm)

Weights are phase-dependent (early/mid/late) and can be auto-adjusted by population health signals.

---

## Stability Score (Multi-signal)
StabilityScore =
	0.30 * WF_Stability +
	0.30 * (Val_MC_PF_p05 / Val_MC_PF_Median) +
	0.20 * (1 / (1 + Val_MC_DD_p95)) +
	0.10 * normalize(SharpeValidation) +
	0.10 * normalize(SharpeTest)

This blends temporal stability, probabilistic robustness, drawdown resilience, and risk-adjusted return in both Test and Validation.

---

## Period-Balanced RF (RF_PeriodBlend)

Balances Test vs Validation using their actual durations from `config.temporalSplits`:
w_test = days(Test) / (days(Test) + days(Val))
w_val = days(Val) / (days(Test) + days(Val))
RF_Test = TestProfit / Test_MC_DD_p95
RF_Val = ValidationProfit / Val_MC_DD_p95
RF_PeriodBlend = 1 / ( w_val / (RF_Val + ε) + w_test / (RF_Test + ε) )


The harmonic mean penalizes imbalance (good in one period, poor in the other).

---

## Diversity Bonus

Genome-level diversity vs current survivors, scaled to [0,1]. Encourages exploration and reduces crowding on similar feature sets.

---

## Smart Initial Population

First generation uses structured seeding (not fully random):

- Pre-selected, de-correlated indicator clusters
- Multiple architecture families (e.g., `15x21`, `15x28`, `15x15x21`)
- Attention modes: `S` (simple), `M` (multihead), `D` (disabled)
- Controlled randomness on dropout, activations, and regularization

This accelerates early progress and reduces degenerate candidates.

---

## GA Loop & Orchestration

- `nnLoop.py` executes: training → ranking → backtest → selection → breeding
- Checkpointing persists generation steps for safe resume
- `rankTrainingResults.py` selects backtest candidates via composite training score (AUC/Accuracy), with:
  - Knee detection to avoid plateau tails
  - Percentile and relative-to-top thresholds
  - One-per-feature-set cap (most performant per unique Indicators)
- `testOrchestrator.py` runs parallel backtests (MT5), integrates:
  - Timeout detection
  - Retry for untested models (`retryUntested.py`)
  - Crash bookkeeping via ZeroMQ server counters and `untested.log`
- `simulationResults.py` consolidates WF/MC/Sharpe/Brier and per-period stats
- `naturalSelection.py` computes scores, applies filters, logs diagnostics
- `nextGen.py` breeds the next population (crossover/mutation/elitism)

---

## Adaptive Selection & Filters

Hard filters (pre-score):

- Remove zero-trade (optional), negative sanity thresholds
- Minimum trades/day (`minTradesPerDay`)
- Minimum composite RF (`minCompositeRF`, raised if population Sharpe median < 0)

Dynamic weight overrides (population health):

- Low diversity → shift weight from RF to Diversity
- High RF variance → shift from ValidationProfit to Stability
- Negative median Sharpe → raise `minCompositeRF`

Backtest guard (later gens):

- `minPerformance.py`: early stop an EA during backtest if its equity plunges below the per-year minimum of prior survivors (“don’t waste time on doomed runs”).

---

## Data Pipeline & TFRecords

- `dataPreTreatment.py` converts CSV to TFRecords (first column = label)
- `simplifyDataset.py`:
  - Mutual information filter
  - Correlation pruning
  - Timeframe/shift rules (“lowest shift > highest timeframe”)
  - Logs drops to `feature_drops_log.csv`
- Feature naming schema: `Indicator_Timeframe-Shift` (e.g., `RSI_M15-3`)
- Datasets are batched and prefetched with `tf.data` for GPU throughput

---

## Model Builder (`NN_sequencial.py`)

- Parses chromosome:
  - Feature mask and transformations
  - Hidden layer sizes (e.g., `15x21`, `21x19x4`)
  - Attention flag (`S`/`M`/`D`)
- Attention choices:
  - Self-attention over feature tokens (Conv1D(1×1) token embedding)
  - `MultiHeadAttention(num_heads=4, key_dim=16)` on reshaped embeddings
- Mixed precision enabled (`mixed_float16`)
- EarlyStopping on `val_loss`
- Metrics: `BinaryAccuracy`, `AUC`
- Outputs per-model CSV row: `ID,Indicators,Model,Accuracy,AUC,Attention`

---

## Logging & Audit

- Generation summaries: mean/median Composite, RF, Stability, Diversity
- Discrepancy checks (e.g., Sharpe Test vs Validation z-score)
- Plateau and selection diagnostics (knee, thresholds, retained counts)
- Score CSVs archived to `/scores/`
- Backtest reports consolidated and archived per generation

---

## Config Highlights

- Centralized in `config.py`
- Phase schedules (`scoringSchedule`) and generation bounds (`phases`)
- Adaptive triggers (`adjustmentTriggers`) and `weightAdjustmentStep`
- Temporal splits for Train/Test/Validation/Future
- Risk model defaults (fixed or ATR-based)
- Simulation parameters (number of backtests, survivors, etc.)

---

## Runtime Resilience

- `checkpoint.py` step-level resume
- `verifyTraining.needs_restart()` checks completeness of training CSV
- `retryUntested.py` cleans stale MT5 files (`metatesterReports/<ID>.*`) and retries
- ZeroMQ server maintains per-EA request counters; under-threshold EAs are logged for cleanup

---

## Plots Produced

- `RecoveryFactor_trend.png` / `_distribution.png`
- `NormalizedValidationProfit_trend.png` / `_distribution.png`
- `DiversityBonus_trend.png` / `_distribution.png`
- `StabilityScore_trend.png` / `_distribution.png`
- `CompositeScore_trend.png` / `_distribution.png`

---

## Extensibility

- Add indicators by extending the encoding map
- Introduce new architectural genes (e.g., residual blocks, GRU/Transformer)
- Swap risk models (`FixedRiskModel`, `ATRRiskModel`) via strategy constructor
- Add filters or score terms by editing `naturalSelection.py`
- Parallelize training across GPUs or hosts (TPU/cluster ready with minor changes)

---

## TL;DR

A **robust, GA-driven neural search framework** for trading models that:
- Encodes rich market features
- Evolves attention-augmented architectures
- Scores multi-objective robustness (RF, stability, calibration, diversity)
- Adapts selection weights based on population health
- Orchestrates backtests with retries and guardrails
- Produces ranked, audited candidates each generation
