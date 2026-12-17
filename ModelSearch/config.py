import os

expertName="WTI_IntradayBuy"

userProfile= '' if os.environ.get('USERPROFILE') is None else os.environ.get('USERPROFILE')

systemVars = dict(
    terminalID = 'D0E8209F77C8CF37AD8BF550E51FF075',
    cores=8,
    metaquotesDir=os.path.join(userProfile,'AppData','Roaming','MetaQuotes'),
)

# Temporal splits for data collection and model validation
temporalSplits = dict(
    train_start='2017.01.08',
    train_end='2022.12.20',      # End slightly early to avoid edge effects
    
    test_start='2022.12.21',     # Skip first week of January (low liquidity)
    test_end='2023.12.31',       # NN validation

    validation_start='2024.01.01',   # Out-of-sample period
    validation_end='2025.08.31',     # nn selection

    future_start='2025.09.01',   # truly unseen data
    future_end=None,     # final go/nogo
)

# Data collection configuration
dataCollection = dict(
    trainFromDate=temporalSplits['train_start'],
    trainToDate=temporalSplits['train_end'],
    testFromDate=temporalSplits['test_start'],
    testToDate=temporalSplits['test_end'],
    # Note: Future period is NOT collected for NN training
    # It's only used for MT5 backtesting validation
)

riskData = dict(
    horizonBars = 400,
    fixedPointGrid = [30, 50, 70, 100, 150, 200, 300],
    atrConfigs = [
        dict(
            period = 14,
            tf = "PERIOD_M15",
            multipliers = [1.0, 1.5, 2.0, 2.5, 3.0]
        )
    ],
    minATRpoints = 20,
    maxATRpoints = 400
)


simulationParameters=dict(
    symbol="WTISPOT",
    direction="BUY", # BUY or SELL
    fromDate=temporalSplits['train_start'],  # For MT5 full backtest
    toDate=temporalSplits['validation_end'],     # Includes all periods
    numberOfTests=39, #number of models to test via the Strategy Tester
    mt5Language=1, # 0=English (Default) ; 1=French ; 2=Italian

    # MT5 backtest periods (for multi-period validation)
    trainBacktestFrom=temporalSplits['train_start'],
    trainBacktestTo=temporalSplits['train_end'],
    testBacktestFrom=temporalSplits['test_start'],
    testBacktestTo=temporalSplits['test_end'],
    validationBacktestFrom=temporalSplits['validation_start'],
    validationBacktestTo=temporalSplits['validation_end'],
    futureBacktestFrom=temporalSplits['future_start'],
    futureBacktestTo=temporalSplits['future_end'],

    # risk model configuration for the GA template
    riskModel=dict(
        type="atr",   # "fixed" or "atr"
        fixed=dict(
            tp_points=350,
            sl_points=300
        ),
        atr=dict(
            atr_period=14,
            atr_tf="PERIOD_M15",   # must be a valid MQL timeframe identifier
            tp_mult=2.1,
            sl_mult=1.6,
            min_atr_points=150,
            max_atr_points=500
        )
    ),
)
training = dict(
    prevGensLookForNetworks= 21, #how many previous generations should we look for an already trained network with given parameters
    # composed scoring weights: total must be 1
    scoringWeights=dict(
        accuracy=0.4,
        auc=0.6,
    ),

    smartSelection = dict(
        # keep models until the knee of the score curve
        kneeSensitivity = 2.2,        # 1.0 neutral, 0.8 more aggressive, 1.2 more conservative
        # discard obvious underperformers
        minRelativeToTop = 0.88,      # keep models with Score >= 88% of top score
        minCompositePercentile = 0.60,# and also keep models above the 60th percentile
        # exploration + diversity
        exploreFrac = 0.10,           # add 10% random picks from the remainder
        # minimum models to explore
        hardMinimum = 13,            # at least these models always
    )
)
resultsSelection = dict(
    minimumTotalGain=1,
    newDataStart=temporalSplits['validation_start'],

    # Period-specific minimums (hard filters)
    minTrainProfit=-1000,           # years should generate meaningful profit
    minTestProfit=-1000,           # months, lower threshold
    
    # Composite thresholds (static minimums)
    minCompositeRF=0.1,          # Minimum RF to be considered
    increasedMinCompositeRF=0.2,      # Min RF when media sharpe is low
    minValidationProfit=-1000,           # Minimum validation profit (can be 0 or negative initially)
    
    # Adaptive selection
    maximumNumberOfNetworksToRFSelection=55,  # Top N networks create adaptive for RF threshold
    maximumNumberOfNetworksToValidationProfitSelection=55, # Top N networks create adaptive for Validation Profit threshold
    
    # Phase definitions
    phases = dict(
        early = dict(start=0,    end=14),
        mid   = dict(start=15,   end=25),
        late  = dict(start=26,   end=9999)  # large number = "until the end"
    ),
    # Composite scoring weights
    scoringSchedule = dict(
        early = dict( 
            rf=0.15, 
            RF_PeriodBlend=0.22,
            validationProfit=0.25, 
            stability=0.07, 
            diversity=0.25, 
            tradeFrequency=0.01, 
            brier=0.05
        ),
        mid   = dict( 
            rf=0.15, 
            RF_PeriodBlend=0.25,
            validationProfit=0.30, 
            stability=0.10, 
            diversity=0.10, 
            tradeFrequency=0.05, 
            brier=0.05 
        ),
        late  = dict( 
            rf=0.15, 
            RF_PeriodBlend=0.30,
            validationProfit=0.25, 
            stability=0.20, 
            diversity=0.05, 
            tradeFrequency=0.02, 
            brier=0.03 
        ),
    ),

    weightAdjustmentStep = 0.05,  # step size for weight adjustments
    adjustmentTriggers = dict(
        min_div_mean = 0.35,   # diversity below 35%
        max_rf_var = 3.0,     # RF variance
        min_med_sharpe = 0.0,  # minimum median Sharpe ratio
    ),

    # minimum trade frequency
    minTradesPerDay=0.05,     # at least 1 trade every 20 days on average
)
def build_paths():
    return dict(
        simulationsDir='metatesterReports',
        simulationsDirArchive='metatesterReportsArchive',

        terminalDir=os.path.join(
            systemVars['metaquotesDir'],
            'Terminal',
            systemVars['terminalID']
        ),
        expertsDir=os.path.join(
            systemVars['metaquotesDir'],
            'Terminal',
            systemVars['terminalID'],
            'MQL5',
            'Experts'
        ),
        testerDir=os.path.join(
            systemVars['metaquotesDir'],
            'Tester',
            systemVars['terminalID']
        ),
        brierScoreDataDir='brier',
        scoresDir='scores',
        logsDir='logs',
        zmqAgentsLogDir=os.path.join('logs', 'zmq_agents'),
        pythonCommandTrain='wsl -e bash -ic "/mnt/c/tools/pythonNN/bin/python3"',
    )
# initial build (with default terminalID)
paths = build_paths()

socket=dict(
    testOrchestratorPort=9009,
    testAgentBasePort=9010,
)
attentionTypes=dict(
    MultiHeadAttention="M",
    SelfAttention="S",
    OnlyDense="D",
)

checkpoint=dict(
    gaLoopCheckpointFile="ga_loop_checkpoint.txt", # File to track GA loop progress
    nnCheckpointFile="nn_checkpoint.txt", # File to track NN training progress
)

nextGeneration=dict(
    # Parameters to create the next generation
    nbToPair=34,#original 34  # number of networks to pair with others and to move to the next generation
    nbMutation=21, # number of networks to mutate 
    poligamy=13, # number of top networks to pair with several ones
    poligamyLen=8, # number of networks paired for each top one 
    nbRapidMutation=13, # number of networks submitted to a loop of several mutations 
    nbRapidMutationLoops=5, #number of mutations to execute for the "rapid mutation"
    rapidMutationsPerNN=5, # number of mutation loops for each network

    # parameters on mutations: probability to perform a given change
    # IMPORTANT: the sum of these parameters must be 1
	mutationPbIndicatorChange=0.15,
	mutationPbIndicatorAdd=0.15,
	mutationPbIndicatorDel=0.15,
	mutationPbModelLayerAdd=0.1,
	mutationPbModelLayerDel=0.1,
	mutationPbModelAddNode=0.1,
	mutationPbModelDelNode=0.1,
    mutationPbAttentionChange=0.15,

    addNodesMin=4, # number of neurons min for new nodes in existing layers
    addNodesMax=8, # number of neurons max for new nodes in existing layers

    delNodesMin=4, # number of neurons min for nodes to delete in existing layers
    delNodesMax=8, # number of neurons max for nodes to delete in existing layers
    minNodesKeep=2, # minimum number of nodes to keep in a layer

    newLayerNeuronsMin=4, # number of neurons min for new layers at the end of dense layers
    newLayerNeuronsMax=8, # number of neurons max for new layers at the end of dense layers

    # limits for newly generated networks
    maxLayers=21,
    maxNodes=55,
)
fileNames=dict(
    simulationResults="simulationResults.csv",
    simulationResultsArchiveDir="simulationsResultArchive",
    SingleTesterHeadDirName='SingleTesters',
    rankedTrainingResultSuffix='GRanked.csv',
    generationsParentDirectory='neuralNetwoks',
    generationDirectorySuffix='G',
    populationFileSuffix='Gpopulation.csv',
    seedFileSuffix='Gseed.csv',
    archiveTrainingFilesDir='archiveTrainingFiles',
    minPerformCode='minPerformCode.txt',
    blacklist='blacklist.txt',
    indicators='indicators.csv',
    brierScoreDir='brier',
    scoresDir='scores',
    futureBacktestDir='futureBacktests',
    identityCardsDir='identity_cards',

    # Separate files for train and test datasets
    trainDataFile='train-data.csv',
    testDataFile='test-data.csv',
    trainTfDataset='train-data.tfrecord',
    testTfDataset='test-data.tfrecord',

    MqlTemplate='MQL_Template.txt',
    IniTemplateTesterFile='NAS_MQL_Test_template.txt',
    ZMQErrorLog='ZMQ_Error_Log.txt',
)

# --- Walk-forward & Monte Carlo (optional) ---
walkforward = dict(
    enabled=True,
    test_slices=3,              # split the TEST period into N chronological chunks
    min_trades_per_slice=20,    # skip/penalize slices with fewer trades
    min_pf_per_slice=1.05       # optional gate, use in nextGen if you want
)

montecarlo = dict(
    enabled=True,
    n_bootstrap=300,            # iterations
    block_size_days=1,          # bootstrap by daily PnL blocks; 1=IID-by-day
    entry_jitter_points=0,      # keep 0 for now; you can set 1–2 to stress entries
    slip_spread_value=0.0       # subtract per-trade (currency units) if desired
)

# **Load local overrides if config_local.py exists**
# example of usage
#   import config
#   config.systemVars['terminalID'] = "1234567890ABCDEF1234567890ABCDEF" 
#   #rebuild all dependent values if you changed terminalID
#   config.paths = config.build_paths()
try:
    from config_local import *
except ImportError:
    pass  # No local config, use defaults