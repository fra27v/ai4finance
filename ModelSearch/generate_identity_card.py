#generate_identity_card.py
import os
import re
import json
import zipfile
import pandas as pd
from bs4 import BeautifulSoup
import config
from decodeNN import decodeIndicators
import nnEncoding


#######################################
# CONFIG
#######################################

DIR_FUTURE = config.fileNames['futureBacktestDir']
DIR_META = config.paths['simulationsDir']
DIR_SCORES = config.paths['scoresDir']
DIR_ARCHIVE = config.fileNames['archiveTrainingFilesDir']
OUTPUT_DIR = config.fileNames['identityCardsDir']

os.makedirs(OUTPUT_DIR, exist_ok=True)

#######################################
# HELPERS
#######################################

def extract_backtest_metrics(html_path):
    """Extract text metrics from MT5 backtest HTML report."""
    if not os.path.exists(html_path):
        return {}

    with open(html_path, "r", encoding="utf-16") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    def find_value(label, default=""):
        td = soup.find("td", string=re.compile(label))
        if td and td.find_next("td"):
            return td.find_next("td").text.strip()
        return default

    return {
        "NetProfit": find_value("Profit Total Net"),
        "GrossProfit": find_value("Profit brut"),
        "GrossLoss": find_value("Perte brut"),
        "MaxDrawdown": find_value("Drawdown Max"),
        "RecoveryFactor": find_value("Facteur de récupération"),
        "ProfitFactor": find_value("Facteur de profit"),
        "SharpeRatio": find_value("Sharpe"),
        "Trades": find_value("Nb trades"),
        "WinRate": find_value("Positions gagnantes"),
    }


def load_training_row(net_id):
    """Load training metrics from the appropriate archiveTrainingFiles/<gen>G.csv."""
    gen = int(re.match(r"(\d+)G", net_id).group(1))
    path = os.path.join(DIR_ARCHIVE, f"{gen}G.csv")
    if not os.path.exists(path):
        return None

    df = pd.read_csv(path)
    row = df[df["ID"] == net_id]
    return None if row.empty else row.iloc[0].to_dict()


def load_ga_score(net_id):
    """Load GA composite score and others from the newest scored_results file."""
    files = sorted(
        [f for f in os.listdir(DIR_SCORES) if f.startswith("scored_results_") and f.endswith(".csv")],
        reverse=True
    )
    for f in files:
        df = pd.read_csv(os.path.join(DIR_SCORES, f))
        row = df[df["Network"] == net_id]
        if not row.empty:
            return row.iloc[0].to_dict()
    return None


def list_backtest_files(directory, net_id):
    """Return list of HTML + PNG charts for a given directory."""
    if not os.path.exists(directory):
        return [], []

    html_path = os.path.join(directory, f"{net_id}.htm")
    pngs = [
        os.path.join(directory, f)
        for f in os.listdir(directory)
        if f.startswith(net_id) and f.endswith(".png")
    ]
    return html_path, pngs


#######################################
# MAIN FUNCTION
#######################################

def generate_identity_card(net_id):

    # -------------------
    # LOAD METADATA
    # -------------------
    training_data = load_training_row(net_id)
    ga_data = load_ga_score(net_id)

    # -------------------
    # LOAD BACKTESTS
    # -------------------
    future_html, future_pngs = list_backtest_files(DIR_FUTURE, net_id)
    hist_html, hist_pngs = list_backtest_files(DIR_META, net_id)

    future_metrics = extract_backtest_metrics(future_html)
    hist_metrics = extract_backtest_metrics(hist_html)

    indicator_mask = training_data.get("Indicators", "") if training_data else ""
    indicators=nnEncoding.load_indicators()
    decoded_indicators = decodeIndicators(indicator_mask, indicators)

    # -------------------
    # BUILD JSON
    # -------------------
    identity = {
        "model_id": net_id,
        "decoded_indicators": decoded_indicators,
        "training": training_data,
        "ga_scores": ga_data,
        "historical_backtest": {
            "metrics": hist_metrics,
            "html": os.path.basename(hist_html) if os.path.exists(hist_html) else None,
            "images": [os.path.basename(p) for p in hist_pngs],
        },
        "future_backtest": {
            "metrics": future_metrics,
            "html": os.path.basename(future_html) if os.path.exists(future_html) else None,
            "images": [os.path.basename(p) for p in future_pngs],
        },
        "notes": {
            "comment": "Automatically generated identity card.",
            "risk_recommendation": "1 or 2% per trade",
            "symbol": config.simulationParameters['symbol'],
            "timeframe": "M1",
        },
    }

    # -------------------
    # WRITE JSON FILE
    # -------------------
    json_path = os.path.join(OUTPUT_DIR, f"{net_id}_identity.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(identity, f, indent=4)

    # -------------------
    # CREATE ZIP ARCHIVE
    # -------------------
    zip_path = os.path.join(OUTPUT_DIR, f"{net_id}_backtests.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:

        # historical
        if os.path.exists(hist_html):
            z.write(hist_html, arcname=f"historical/{os.path.basename(hist_html)}")
        for p in hist_pngs:
            z.write(p, arcname=f"historical/{os.path.basename(p)}")

        # future
        if os.path.exists(future_html):
            z.write(future_html, arcname=f"future/{os.path.basename(future_html)}")
        for p in future_pngs:
            z.write(p, arcname=f"future/{os.path.basename(p)}")

    print("======================================")
    print(f"JSON identity card → {json_path}")
    print(f"Backtest ZIP → {zip_path}")
    print("======================================")


#######################################
# ENTRY POINT
#######################################

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("Usage: python generate_identity_card.py <NetID>")
        exit(1)

    generate_identity_card(sys.argv[1])
