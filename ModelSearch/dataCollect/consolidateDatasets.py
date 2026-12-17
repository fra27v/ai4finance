import pandas as pd
import glob
import os
import sys

# Ensure the path is correct if 'config' is not in the same directory
sys.path.append("..") 
import config # Assuming this import is correct based on your context


def combine_and_save_csv(file_pattern, output_filename, shuffle_data=False, encoding='utf-16'):
    """
    Combines multiple CSV files matching a pattern into a single CSV file, 
    skipping the output file and any empty input files.
    
    CRITICAL CHANGE: Now drops all rows that have ANY empty value across all columns.

    Args:
        file_pattern (str): The glob pattern to find files (e.g., 'train-data*.csv').
        output_filename (str): The name for the resulting combined CSV file.
        shuffle_data (bool): If True, randomly shuffles the combined data rows.
        encoding (str): The character encoding of the input files (e.g., 'utf-16').
    """
    # 1. Find all files matching the pattern
    all_files = glob.glob(file_pattern)

    if not all_files:
        print(f"No files found matching pattern: {file_pattern}")
        return

    # Filter out the output file itself
    files_to_process = [f for f in all_files if os.path.basename(f) != output_filename]
    
    if not files_to_process:
        print(f"No files left to process after excluding the output file '{output_filename}'.")
        return

    print(f"Found {len(files_to_process)} files for pattern: {file_pattern} (excluding output).")

    # 2. Read all files into a list of pandas DataFrames
    list_of_dataframes = []
    
    for filename in files_to_process:
        try:
            # Read the file
            df = pd.read_csv(filename, encoding=encoding)
            
            # --- NEW CHANGE: Drop rows having ANY empty value in ANY column ---
            original_row_count = len(df)
            
            # df.dropna(how='any') removes a row if *any* value in that row is NaN/null.
            df = df.dropna(how='any')
            
            rows_dropped = original_row_count - len(df)

            if rows_dropped > 0:
                print(f"  > Dropped {rows_dropped} rows from {filename} due to empty values in one or more columns.")
            # ----------------------------------------------------------------------------------

            # Skip empty datasets (DataFrames) - now checks after potential row dropping
            if df.empty:
                print(f"  > Warning: File {filename} is empty or only contains a header/empty rows. Skipping.")
                continue

            list_of_dataframes.append(df)
            
        except UnicodeDecodeError as e:
            print(f"  > CRITICAL ERROR: Failed to read {filename} with confirmed '{encoding}'. Exiting.")
            print(f"  > Error detail: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"  > General error reading file {filename}: {e}. Skipping.")


    if not list_of_dataframes:
        print(f"\nCould not read any non-empty data for pattern: {file_pattern}. Stopping.")
        return

    # 3. Concatenate all DataFrames
    combined_df = pd.concat(list_of_dataframes, ignore_index=True)
    print(f"\nTotal rows combined: {len(combined_df)}")

    # 4. Optional: Shuffle the data
    if shuffle_data:
        combined_df = combined_df.sample(frac=1).reset_index(drop=True)
        print("Data rows shuffled.")
    else:
        print("Data rows kept in original order.")

    # 5. Save the combined DataFrame to the new CSV file (using portable UTF-8)
    combined_df.to_csv(output_filename, index=False, encoding='utf-8')

    print(f"\nSuccessfully created and saved data to: {output_filename} with {len(combined_df)} rows.")

# ----------------------------------------------------------------------
# --- Execution ---
# ----------------------------------------------------------------------

# Define the file patterns and output names
train_pattern = 'train-data*.csv'
test_pattern = 'test-data*.csv'
# Assuming config.py is correctly providing the file names
try:
    train_output = config.fileNames['trainDataFile']
    test_output = config.fileNames['testDataFile']
except AttributeError:
    print("Error: Could not access fileNames from config. Check config.py structure.")
    # Fallback to defaults if config fails
    train_output = 'train-data.csv'
    test_output = 'test-data.csv'


# Set the options for shuffling
shuffle_train = True
shuffle_test = True

# Confirmed input encoding
INPUT_ENCODING = 'utf-16'

# Process the train files
print("--- Processing Training Data ---")
combine_and_save_csv(train_pattern, train_output, shuffle_data=shuffle_train, encoding=INPUT_ENCODING)

# Process the test files
print("\n--- Processing Test Data ---")
combine_and_save_csv(test_pattern, test_output, shuffle_data=shuffle_test, encoding=INPUT_ENCODING)

print("\nProcess Complete! 🚀")