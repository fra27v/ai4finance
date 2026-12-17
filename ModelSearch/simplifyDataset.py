
import config # Import your config file
import pandas as pd
import numpy as np
import re
from sklearn.feature_selection import mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

# =========================
# CONFIGURATION
# =========================
TRAIN_INPUT   = config.fileNames['trainDataFile']  # e.g., 'train-data.csv'
TEST_INPUT    = config.fileNames['testDataFile']    # e.g., 'test-data.csv'
TRAIN_OUTPUT  = "train-data-simplified.csv"
TEST_OUTPUT   = "test-data-simplified.csv"
LOG_FILE      = "feature_drops_log.csv"

CORR_THRESHOLD   = 0.95   # drop one of a pair if corr > threshold
MI_THRESHOLD     = 0.001  # drop if MI with target < threshold
AUC_SUSPICIOUS   = 0.98   # drop if single-variable AUC > threshold (likely leakage)

# =========================
# HELPERS
# =========================
def parse_feature_name(name):
    """
    Parse feature name of the form indicator_TIMEFRAME-shift.
    Assumes TIMEFRAME is already numeric.
    Returns (indicator, timeframe_int, shift_int).
    """
    match = re.match(r"(.+)_([0-9]+)-(\d+)", name)
    if not match:
        return name, 0, 9999  # fallback if name doesn't match convention
    indicator, tf, shift = match.groups()
    return indicator, int(tf), int(shift)

def better_feature(f1, f2):
    """
    Decide which feature to KEEP between f1 and f2.
    Rule:
      - lower shift is better
      - if equal shift, higher timeframe is better
      - if still equal, lexicographically smaller name is better
    """
    _, tf1, sh1 = parse_feature_name(f1)
    _, tf2, sh2 = parse_feature_name(f2)
    if sh1 < sh2: return f1
    if sh2 < sh1: return f2
    if tf1 > tf2: return f1
    if tf2 > tf1: return f2
    return min(f1, f2)

# =========================
# LOAD DATA
# =========================
df_train = pd.read_csv(TRAIN_INPUT)
df_test  = pd.read_csv(TEST_INPUT)

y_train = df_train['Res']
X_train = df_train.drop(columns=['Res'])
X_test  = df_test.drop(columns=['Res'])

drop_log = []  # will collect (feature, reason, metric, kept)

# =========================
# STEP 1: Drop constant / duplicate features
# =========================
for col in X_train.columns:
    if X_train[col].nunique() <= 1:
        drop_log.append((col, 'constant', None, None))

X_train = X_train.loc[:, X_train.nunique() > 1]
X_train = X_train.T.drop_duplicates().T  # drop exact duplicates

# =========================
# STEP 2: Correlation filtering with custom rule
# =========================
corr = X_train.corr().abs()
upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))

to_drop_corr = set()
for i, col1 in enumerate(upper.columns):
    for j, col2 in enumerate(upper.columns):
        if i < j and upper.iloc[i, j] > CORR_THRESHOLD:
            keep = better_feature(col1, col2)
            drop = col2 if keep == col1 else col1
            drop_log.append((drop, 'high_corr', float(upper.iloc[i, j]), keep))
            to_drop_corr.add(drop)

X_train = X_train.drop(columns=list(to_drop_corr), errors='ignore')

# =========================
# STEP 3: Mutual Information filtering
# =========================
mi = mutual_info_classif(X_train, y_train, discrete_features='auto', random_state=42)
mi_series = pd.Series(mi, index=X_train.columns)

low_mi = mi_series[mi_series < MI_THRESHOLD].index.tolist()
for col in low_mi:
    drop_log.append((col, 'low_MI', float(mi_series[col]), None))
X_train = X_train.drop(columns=low_mi, errors='ignore')

# =========================
# STEP 4: Quick model check (single-feature AUC)
# =========================
for col in list(X_train.columns):  # list() to avoid runtime modification
    try:
        model = LogisticRegression(max_iter=200, solver='lbfgs')
        model.fit(X_train[[col]], y_train)
        probs = model.predict_proba(X_train[[col]])[:, 1]
        auc = roc_auc_score(y_train, probs)
        if auc > AUC_SUSPICIOUS:
            drop_log.append((col, 'suspicious_auc', float(auc), None))
            X_train = X_train.drop(columns=[col], errors='ignore')
    except Exception as e:
        drop_log.append((col, 'auc_check_error', str(e), None))

# =========================
# APPLY DROPS TO TEST
# =========================
X_test = X_test[X_train.columns]  # align features

# =========================
# SAVE SIMPLIFIED DATASETS
# =========================
df_train_out = pd.concat([y_train,X_train], axis=1)
df_test_out  = pd.concat([df_test['Res'],X_test], axis=1)

df_train_out.to_csv(TRAIN_OUTPUT, index=False)
df_test_out.to_csv(TEST_OUTPUT, index=False)

# =========================
# SAVE LOG OF DROPPED FEATURES
# =========================
log_df = pd.DataFrame(drop_log, columns=['feature', 'reason', 'metric', 'kept'])
log_df.drop_duplicates(subset=['feature','reason'], inplace=True)
log_df.to_csv(LOG_FILE, index=False)

print(f"Original features: {df_train.shape[1]-1}, Simplified features: {X_train.shape[1]}")
print(f"Dropped {len(log_df)} features. Log saved to {LOG_FILE}")
