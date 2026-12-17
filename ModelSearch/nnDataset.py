import tensorflow as tf
import numpy as np
import pandas as pd
import gc
import config
import os


def create_dataset_from_csv(file_path):
    """
    Creates a numeric dataset from a CSV file, removing rows with non-numeric values.

    Returns:
        A pandas DataFrame representing the dataset, or None if an error occurs.
    """
    try:
        # Read the CSV file into a pandas DataFrame
        df = pd.read_csv(file_path)

        # Convert all columns to numeric, coercing errors to NaN
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

        # Remove rows with any NaN values (resulting from non-numeric entries)
        df = df.dropna()

        # Release memory if not needed
        gc.collect()

        return df

    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return None
    except pd.errors.ParserError:
        print(f"Error: Could not parse the CSV file at {file_path}")
        return None
    except Exception as e:
        print(f"An error occurred: {e}")
        return None

"""
Transform csv data as TFRecord dataset
"""
def _bytes_feature(value):
    """Returns a bytes_list from a string / byte."""
    if isinstance(value, type(tf.constant(0))):
        value = value.numpy()  # BytesList won't unpack a string from an EagerTensor.
    return tf.train.Feature(bytes_list=tf.train.BytesList(value=[value]))

def _float_feature(value):
    """Returns a float_list from a float / double."""
    return tf.train.Feature(float_list=tf.train.FloatList(value=[value]))

def _int64_feature(value):
    """Returns an int64_list from a bool / enum / int / uint."""
    return tf.train.Feature(int64_list=tf.train.Int64List(value=[value]))

def serialize_example(features, label):
    """Creates a tf.train.Example message ready to be written to a file."""
    feature = {
        'features': tf.train.Feature(float_list=tf.train.FloatList(value=features)),
        'label': _int64_feature(label),
    }
    example_proto = tf.train.Example(features=tf.train.Features(feature=feature))
    return example_proto.SerializeToString()


def csv_to_tfrecord(csv_file, tfrecord_file):
    """
    Converts a CSV file to TFRecord format.
    
    Args:
        csv_file: Path to input CSV file
        tfrecord_file: Path to output TFRecord file
    """
    if not os.path.exists(csv_file):
        print(f"ERROR: CSV file not found: {csv_file}")
        return False
    
    try:
        data = np.loadtxt(csv_file, delimiter=",", skiprows=1)  # Skip header
        labels = data[:, 0].astype(np.int64)  # First column is label
        features = data[:, 1:].astype(np.float32)  # Remaining columns are features

        with tf.io.TFRecordWriter(tfrecord_file) as writer:
            for i in range(len(features)):
                example = serialize_example(features[i], labels[i])
                writer.write(example)
        
        print(f"✓ Created {tfrecord_file} with {len(features)} samples")
        return True
        
    except Exception as e:
        print(f"ERROR converting {csv_file} to TFRecord: {e}")
        return False


def create_train_and_test_tfrecords():
    """
    Creates TFRecord files for both training and test datasets.
    """
    print("\n" + "=" * 60)
    print("CREATING TFRECORD FILES")
    print("=" * 60 + "\n")
    
    # Create training TFRecord
    train_csv = config.fileNames['trainDataFile']
    train_tfrecord = config.fileNames['trainTfDataset']
    train_success = csv_to_tfrecord(train_csv, train_tfrecord)
    
    # Create test TFRecord
    test_csv = config.fileNames['testDataFile']
    test_tfrecord = config.fileNames['testTfDataset']
    test_success = csv_to_tfrecord(test_csv, test_tfrecord)
    
    if train_success and test_success:
        print("\n✓ Both TFRecord files created successfully")
        return True
    else:
        print("\n❌ Failed to create one or more TFRecord files")
        return False

"""
Load TFRecord dataset
"""
def decode_example(example_proto, num_features):
    """Decodes a TFRecord example."""
    feature_description = {
        'features': tf.io.FixedLenFeature([num_features], tf.float32),
        'label': tf.io.FixedLenFeature([], tf.int64),
    }
    example = tf.io.parse_single_example(example_proto, feature_description)
    return example['features'], example['label']

def load_tfrecord(tfrecord_file, num_features):
    """
    Loads a TFRecord file and creates a tf.data.Dataset.
    
    Args:
        tfrecord_file: Path to TFRecord file
        num_features: Number of features in the dataset
        
    Returns:
        tf.data.Dataset
    """
    if not os.path.exists(tfrecord_file):
        raise FileNotFoundError(f"TFRecord file not found: {tfrecord_file}")
    
    raw_dataset = tf.data.TFRecordDataset(tfrecord_file)
    parsed_dataset = raw_dataset.map(lambda x: decode_example(x, num_features))
    return parsed_dataset


def load_train_test_datasets(num_features):
    """
    Loads both training and test datasets.
    
    Args:
        num_features: Number of features in the datasets
        
    Returns:
        tuple: (train_dataset, test_dataset)
    """
    
    # Load training dataset
    train_tfrecord = config.fileNames['trainTfDataset']
    #print(f"Loading training dataset from {train_tfrecord}...")
    train_dataset = load_tfrecord(train_tfrecord, num_features)
    
    # Load test dataset
    test_tfrecord = config.fileNames['testTfDataset']
    #print(f"Loading test dataset from {test_tfrecord}...")
    test_dataset = load_tfrecord(test_tfrecord, num_features)
    
    return train_dataset, test_dataset