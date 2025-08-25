# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "pandas",
# ]
# ///
import argparse
import pandas as pd

def process_file(file_path):
    """Process a single JSON file and return columns with no null values."""
    data = pd.read_json(file_path)
    cols = (
        data.isna().sum()
        .reset_index(name="count_null")
        .rename(columns={"index": "parameter"})
        .query("count_null == 0")
        .parameter.tolist()
    )
    return cols

def main():
    parser = argparse.ArgumentParser(description="Process JSON file(s) with pandas")
    parser.add_argument("files", nargs="+", help="Path(s) to the JSON file(s) to process")
    args = parser.parse_args()
    
    for file_path in args.files:
        print(f"Processing {file_path}:")
        try:
            cols = process_file(file_path)
            print(f"  Columns with no null values: {cols}")
        except Exception as e:
            print(f"  Error processing {file_path}: {e}")
        print()

if __name__ == "__main__":
    main()
