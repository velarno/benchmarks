#!/bin/bash

# Exit on any error
set -e

# Check if directories exist
if [ ! -d "data" ]; then
    echo "Error: data directory not found" >&2
    exit 1
fi

hyperfine -P num_records 50 500 -D 50 -w 5 --export-markdown ${BENCH_RESULTS_FILE:-"bench_results.md"} \
  --prepare 'uv run generate_synthetic_data.py --num-records {num_records} --output-dir /tmp/{num_records}' \
  'uv run test_polars.py /tmp/{num_records}/*.json' \
  'uv run test_pandas.py /tmp/{num_records}/*.json'

rm -r /tmp/{50..500} 2> /dev/null
