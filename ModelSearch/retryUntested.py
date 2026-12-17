import os, glob, subprocess, sys, shutil, argparse
import nnEncoding

def cleanup_files(model_id, reports_dir="metatesterReports"):
    """Delete old MT5 report files for the given model."""
    patterns = [
        os.path.join(reports_dir, f"{model_id}.*"),
        os.path.join(reports_dir, f"{model_id}-*.*"),
    ]
    for pattern in patterns:
        for file in glob.glob(pattern):
            try:
                os.remove(file)
                print(f"🗑️ Deleted: {file}")
            except Exception as e:
                print(f"⚠️ Could not delete {file}: {e}")

def retry_backtest(model_id, features, backtest_cmd):
    """Run backtest again using runTest.py or provided runner."""
    print(f"🔄 Retrying backtest for {model_id}...")
    try:
        result = subprocess.run(backtest_cmd + [model_id, features, "1","--no-orchestrator"],
                                capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Backtest succeeded for {model_id} on retry.")
            return True
        else:
            print(f"⚠️ Backtest failed again for {model_id}. stderr:\n{result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Retry crashed for {model_id}: {e}")
        return False

def rotate_log(logfile):
    if os.path.exists(logfile):
        backup = f"{logfile}.tmp"
        shutil.move(logfile, backup)
        print(f"📦 Moved {logfile} → {backup}")

def main():
    parser = argparse.ArgumentParser(description="Cleanup and retry untested MT5 models.")
    parser.add_argument("--retry", action="store_true", help="Retry backtests after cleanup")
    args = parser.parse_args()

    untested_file = "untested.log"
    if not os.path.exists(untested_file):
        print(f"❌ File {untested_file} not found")
        return

    with open(untested_file) as f:
        untested_models = [line.strip() for line in f if line.strip()]

    rotate_log(untested_file)  # prevent infinite loops

    if not untested_models:
        print("✅ No untested models found")
        return

    for model_id in untested_models:
        cleanup_files(model_id, reports_dir="metatesterReports")
        if args.retry:
            features = nnEncoding.getFeaturesCurrentGen(model_id)
            retry_backtest(model_id, features, ["python", "runTest.py"])


if __name__ == "__main__":
    main()
