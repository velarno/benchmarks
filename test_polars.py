# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "polars",
# ]
# ///

import argparse
import polars as pl

def process_file(file_path):
    """Process a single JSON file and return columns with no null values."""
    df = pl.read_json(file_path)
    dfnc = df.null_count()
    cols = [
        col.name for col in dfnc
        if col.sum() == 0
    ]
    return cols

def main():
    parser = argparse.ArgumentParser(description="Process JSON file(s) with polars")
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
