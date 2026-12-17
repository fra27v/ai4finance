import nnEncoding
import config
import os
import nnDataset
import sys

print("=" * 60)
print("DATA PRE-TREATMENT & VALIDATION")
print("=" * 60)

# Folder initialization
print("\nInitializing directories...")
os.makedirs(config.fileNames['simulationResultsArchiveDir'], exist_ok=True)
os.makedirs(config.fileNames['generationsParentDirectory'], exist_ok=True)
os.makedirs(config.fileNames['archiveTrainingFilesDir'], exist_ok=True)
os.makedirs(config.paths['simulationsDir'], exist_ok=True)
os.makedirs(config.paths['simulationsDirArchive'], exist_ok=True)
os.makedirs(config.paths['zmqAgentsLogDir'], exist_ok=True)
print("✓ Directories initialized")

# Check if CSV files exist
print("\n" + "=" * 60)
print("CHECKING DATA FILES")
print("=" * 60)

train_csv = config.fileNames['trainDataFile']
test_csv = config.fileNames['testDataFile']

if not os.path.exists(train_csv):
    print(f"\n❌ ERROR: Training data file not found: {train_csv}")
    print("\nPlease run the data collection process:")
    print("  1. cd dataCollection")
    print("  2. python runDataCollect.py")
    print("  3. python consolidateDatasets.py")
    sys.exit(1)

if not os.path.exists(test_csv):
    print(f"\n❌ ERROR: Test data file not found: {test_csv}")
    print("\nPlease run the data collection process:")
    print("  1. cd dataCollection")
    print("  2. python runDataCollect.py")
    print("  3. python consolidateDatasets.py")
    sys.exit(1)

print(f"✓ Training data found: {train_csv}")
print(f"✓ Test data found: {test_csv}")

# Export indicators list if it doesn't exist
indicators_file = config.fileNames['indicators']
if not os.path.exists(indicators_file):
    print(f"\nExporting indicators list from training data...")
    nnEncoding.export_indicators()
    print(f"✓ Indicators list created: {indicators_file}")
else:
    print(f"✓ Indicators list exists: {indicators_file}")


indicators=nnEncoding.load_indicators()
num_features = len(indicators)  # Get the number of features
print(f"num_features:{num_features}")

# Create TFRecord files if they don't exist
train_tfrecord = config.fileNames['trainTfDataset']
test_tfrecord = config.fileNames['testTfDataset']

need_to_create = False
if not os.path.exists(train_tfrecord):
    print(f"\n⚠️  Training TFRecord not found: {train_tfrecord}")
    need_to_create = True

if not os.path.exists(test_tfrecord):
    print(f"⚠️  Test TFRecord not found: {test_tfrecord}")
    need_to_create = True

if need_to_create:
    print("\nCreating TFRecord files...")
    success = nnDataset.create_train_and_test_tfrecords()
    if not success:
        print("\n❌ Failed to create TFRecord files")
        sys.exit(1)
else:
    print(f"\n✓ TFRecord files already exist")

# Load and verify datasets
try:
    train_dataset, test_dataset = nnDataset.load_train_test_datasets(num_features)
except Exception as e:
    print(f"\n❌ Error loading datasets: {e}")
    sys.exit(1)

# Display sample data
print("\n" + "=" * 60)
print("DATASET SAMPLES")
print("=" * 60)

print("\nTraining dataset samples:")
for i, (features, label) in enumerate(train_dataset.take(3)):
    print(f"\nSample {i+1}:")
    print(f"  Features shape: {features.shape}")
    print(f"  Label: {label.numpy()}")
    print(f"  First 5 features: {features.numpy()[:5]}")

print("\nTest dataset samples:")
for i, (features, label) in enumerate(test_dataset.take(3)):
    print(f"\nSample {i+1}:")
    print(f"  Features shape: {features.shape}")
    print(f"  Label: {label.numpy()}")
    print(f"  First 5 features: {features.numpy()[:5]}")

# Final verification
print("\n" + "=" * 60)
print("PRE-TREATMENT COMPLETE")
print("=" * 60)