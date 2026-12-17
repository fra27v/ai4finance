import glob
import os
import sys

def purge_intermediate_files(patterns, files_to_keep):
    """
    Finds and deletes files matching specified patterns, 
    while ensuring specific output files are not deleted.

    Args:
        patterns (list): A list of glob patterns for files to target for deletion.
        files_to_keep (list): A list of exact filenames to explicitly preserve.
    """
    files_to_keep_basename = set(files_to_keep)
    total_deleted_count = 0
    print(f"Files to explicitly preserve: {files_to_keep}")
    print("-" * 30)

    for pattern in patterns:
        files_to_delete = glob.glob(pattern)
        
        for filepath in files_to_delete:
            filename = os.path.basename(filepath)
            
            # Check if the file is one of the designated output files
            if filename in files_to_keep_basename:
                print(f"Skipping: {filename} (Designated output file).")
                continue
            
            # Delete the file
            try:
                os.remove(filepath)
                print(f"DELETED: {filename}")
                total_deleted_count += 1
            except OSError as e:
                print(f"Error deleting file {filename}: {e}")
            
    print("-" * 30)
    print(f"Cleanup complete. Total files deleted: {total_deleted_count} 🎉")

# --- Configuration ---

# 1. Patterns for the intermediate files to be deleted
# This targets ALL files matching the original input patterns
DELETE_PATTERNS = [
    'train-data*.csv', 
    'test-data*.csv'
]

# 2. Exact filenames to keep (the final consolidated outputs)
FILES_TO_PRESERVE = [
    'train-data.csv',
    'test-data.csv'
]

# --- Execution ---
if __name__ == "__main__":
    print("--- Starting File Cleanup Utility ---")
    purge_intermediate_files(DELETE_PATTERNS, FILES_TO_PRESERVE)