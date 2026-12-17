## Automatic Trading System with Evolving, Layered Risk Management 🤖

### 🌟 Project Background

AI4Finance is an independent machine learning engineering project that I designed and developed over several years. The system operated in a live trading environment for three years.

Originally developed from 2021 in a private repository, the project was made public in December 2026 to share its architecture, methodology and implementation examples. The original development history, trained models and live trading configurations remain private.

---

### 🌟 Project Overview

This project implements an advanced, automated trading framework in **MetaTrader 5 (MT5)**, significantly enhanced by **neural networks (NNs)** and a multi-tiered system of **layered risk safety nets**.

The core objective is to create a self-learning, self-protecting trading portfolio featuring diversified strategies that trade different instruments, dynamically size risk, and automatically protect against catastrophic drawdowns and immediate re-entry after a loss. The system is built for robustness, including stability across infrastructure issues (e.g., MT5 restarts).

The entire framework is orchestrated by **Python** and moves beyond simple backtesting by integrating a powerful genetic algorithm, neural networks with attention layers, and a custom portfolio management pipeline.

---

### 🏗️ Architecture and Components

The system is structured into three main pipelines.

#### 1. Strategy Generation & Backtesting Pipeline

This acts as the "research and development" arm, responsible for the creation and validation of new trading models.

#### 2. Live Trading

A distributed, client-server system designed for modularity, scalability, and centralized model management.

#### 3. Portfolio Management Pipeline

This external pipeline addresses MT5 limitations by providing a comprehensive, multi-instrument view.

---

### Strategy Generation

### ✅ Workflow Summary

1. **Data collection** (MT5 Strategy Tester → CSV).  
2. **Pre-treatment** (`simplifyDataset.py`, `dataPreTreatment.py`): MI filtering, correlation pruning, Res column handling.  
3. **TFRecord generation** (`nnDataset.py`): Efficient dataset serialization.  
4. **Initial population creation** (`initGenerations*.py`): Diverse, informative seeding.  
5. **GA Evolution Loop** (`nnLoop.py`): Train/test → backtest →  validate → selection → crossover/mutation.  
	**Simulation metrics** (`simulationResults.py`): Rich risk-aware scoring.  
	**Next generation selection** (`nextGen.py`): Composite ranking.  
6. **Final validation period backtest**: Ensures unseen robustness before live trading.  


#### 📊 Data Preparation Pipeline

This initial pipeline automates the generation and cleaning of historical data, which is the necessary input for model training and testing.
Before training or GA execution, datasets undergo simplification.

* **Automated Data Collection (runDataCollect.py):** Uses batch files (MT5\_exec.bat) and INI files to launch parallel MT5 Strategy Tester simulations across various time segments (hour/minute combinations) and historical date ranges. This process extracts the raw indicator data (features) and the resulting binary trade outcome (the target variable) for the targeted fixed TP/SL setup.
* **Data Consolidation and Cleaning (consolidateDatasets.py):** Parses all raw MT5 output files (e.g., train-data\*.csv), combining them into single, unified train-data.csv and test-data.csv files. Crucially, it drops all rows containing any missing (empty/null) value to ensure data quality and then shuffles the final training dataset to eliminate sequence bias during NN training.
* **Dataset Simplification (`simplifyDataset.py`):**
  * Mutual Information (MI)-based filtering: removes features with negligible predictive power relative to the target.
  * Correlation pruning: in case of correlated features, keeps the column with the lower shift; if equal, keeps the one with the higher timeframe.
  * Quick logistic regression model check to discard noisy inputs.
  * Logs all dropped features and the reason into `feature_drops_log.csv`.
  * Behavior: always applies decisions based on **training data** and mirrors the same feature drops into the test dataset for consistency.
* **TFRecord Conversion (`dataPreTreatment.py`, `nnDataset.py`):**
  * Final simplified datasets are serialized into `.tfrecord` files (`train-data.tfrecord`, `test-data.tfrecord`) for performance in TensorFlow pipelines.
  * `Res` (the label column) is always handled consistently, and can be forced to first-column position during preprocessing.

This process typically reduces thousands of indicators into a few hundred strong candidates, improving training stability and GA efficiency.


#### 🧬 Initial Population Seeding (GA)

The first generation is now seeded using three complementary methods:

1. **Weighted Random Seeding (initGenerations.py)**  
   Uses normalized coefficients from a Logistic Regression model to bias feature selection toward informative indicators, while still preserving randomness.

2. **KBest Feature Selection (initGenerationsKbest.py)**  
   Iteratively selects and removes top features, ensuring **non-overlapping feature sets** and stronger baseline diversity.

3. **Hybrid Seeding from TFRecords (initGenerationsHybrid.py)**  
   - Reads features directly from the TFRecord files (fast I/O, no CSV bottlenecks).  
   - Randomly samples feature subsets (`MIN_FEATS`–`MAX_FEATS`).  
   - Encodes DNA with `nnEncoding.encodeDna()` to ensure GA compatibility.  
   - Randomizes **model architectures** (layer sizes, depth).  
   - Randomizes **attention type** (`M` = MultiHead, `S` = SelfAttention, `D` = OnlyDense).

#### Strategy Generation & Backtesting Pipeline

* **Genetic Algorithm (\`nnLoop.py\`):** The core is a genetic algorithm that evolves trading strategies over a predetermined number of generations (up to 256). Strategies are represented by "DNA" (\`nnEncoding.py\`), which defines the neural network's architecture and selected indicators. The system intelligently avoids re-evaluating poor-performing or blacklisted models.
* **Evolving Neural Network Architecture:** The NNs themselves (\`nnCreate.py\`) are not static; their architecture is evolved by the \`nnLoop\` script.
	 	 * Features include multiple dense layers with L1/L2 regularization and LeakyRelu activation.
	 	 * Crucially, models can incorporate **Multi-Head Attention** and **Spatial Dropout** layers, allowing the network to weigh the importance of different indicators in a non-linear way.
	 	 * The final output is a single-node layer with a sigmoid activation, representing a trade signal value.
* **Automated Backtesting (\`orchestrateTestsLib.py\`):** Automates backtesting by launching parallel MT5 Strategy Tester instances on multiple CPU cores using \`subprocess\`. Communication between the Python orchestrator and the MT5 terminals is handled efficiently and robustly using **ZeroMQ**. It includes a timeout mechanism to prevent hung simulations.

### 📈 Simulation Metrics

`simulationResults.py` now goes beyond simple accuracy:

- **Recovery Factor (PF):** Main ranking metric tracked on the overall periods.
- **Profit Factor (PF):** Ratio of gross profits to gross losses. >1 means gains outweigh losses.
- **Sharpe Ratio:** Risk-adjusted return metric.
- **Max Drawdown:** Largest observed peak-to-trough loss.
- **Trade Expectancy:** Average expected return per trade.
- **Walk-Forward Stability (WF):** Consistency across sub-windows of the test set.  
- **Monte Carlo Robustness (MC):** Resampled performance under randomized trade sequences.

Validation metrics are primarily used to detect **overfit models** before live deployment.


---
### Live trading

#### MT5 Architecture

* **Expert Advisor (EA) Design:** Each live trading EA is dedicated to a **specific instrument** (e.g., one for NAS100, one for GOLD), which simplifies risk management and tracking.
* **Model Server (Python/ZMQ):** Neural network models are not loaded directly by the MT5 EAs. Instead, a **Python script acts as a ZMQ server** to centralize the heavy lifting of model inference and management, managing all models (for NAS100, GOLD, EURUSD, and others).
* **Client-Server Communication:** When a tick arrives in an MT5 EA, the \`Strategy\` object gathers the necessary indicator data, uses a **ZMQ client** to send this data as a request to the Python server, and the server runs the data through the appropriate NN model and sends the resulting trade signal value back to the MT5 client.

---

### 🛡️ Enhanced Risk Management

The risk management layer is robust, featuring three distinct tiers of protection.

1. **Dynamic Lot Sizing:** The MT5 expert uses a "ponderated" lot sizing mechanism, adjusting the lot size based on the neural network's **confidence value**.
2. **Per-Strategy Risk Management (\`NnRiskManager\`):** Each \`Strategy\` object is paired with its own \`NnRiskManager\`. This manager provides a safety net by monitoring for three conditions:
	 	 * **Free Fall:** Detects rapid capital erosion within a defined trade window.
	 	 * **Consecutive Losses (Systemic Defense):** Locks the strategy after a defined number of losses. For high-volatility instruments like NAS100, this limit is set conservatively (e.g., locked for 24 hours after 4 consecutive losses) to defend against macroeconomic shocks.
	 	 * **Single Loss Cooldown:** Prevents immediate re-entry during market noise following any single losing trade. The cooldown duration (\`m\_slCooldownMinutes\`) is instrument-optimized and passed to the constructor (e.g., 1 minute for GOLD, 5 minutes for NAS100).
3. **Portfolio Drawdown Control (\`CPortfolioManager\`):** The portfolio's ultimate defense monitors the High-Water Mark (HWM). It triggers a \`PortfolioDrawdownBreak()\` to **close all trades and halt the system** if the total account drawdown exceeds the defined limit (e.g., 5.0%) in a single day. The HWM is stored in an SQLite database called by the ZMQ server.


---

### Portfolio Management Pipeline

This pipeline is run manually for periodic checks on portfolio health.

* **Data Consolidation (\`consolidate\_reports.py\`):** Parses MT5's HTML reports (handling different report languages, e.g., English, French) to extract the full deal history for each backtest. This data is combined into a single, unified, sorted CSV file.
* **Portfolio Simulation (\`portfolio\_simulator.py\`):** Reads the consolidated data and performs analytical, portfolio-level calculations.
	 	 * Generates a **unified equity curve** by chronologically summing profits and losses from all strategies.
	 	 * Calculates the **maximum portfolio drawdown** and the **overall portfolio profit factor**.
	 	 * Performs a **correlation analysis** of daily returns between each instrument, a key metric for evaluating true portfolio diversification.


---

### ⚙️ Hosting and Deployment

* The ZMQ server and the MT5 client are hosted on a **VPS**.
* In case of a major issue (e.g., datacenter incident), a desktop PC is ready to take over.
* All the code, along with the neural network models selected for live trading, is hosted on a separate **GIT server**, so the entire system can be rebuilt anywhere.
