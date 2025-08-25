#!/bin/bash

# Exit on any error
set -e

# Function to generate random number under n
random_under_n() {
    echo "$(( $RANDOM % $1 + 1))"
}

# Function to get a random file from the data array
random_file() {
    local nfiles="${#data[@]}"
    if [ "$nfiles" -eq 0 ]; then
        echo "Error: No data files found" >&2
        return 1
    fi
    local random_index=$(( $RANDOM % $nfiles ))
    echo "${data[$random_index]}"
}

# Check if directories exist
if [ ! -d "data" ]; then
    echo "Error: data directory not found" >&2
    exit 1
fi

if [ ! -d "synthetic_data" ]; then
    echo "Error: synthetic_data directory not found" >&2
    exit 1
fi

# Properly populate arrays with file paths
og_data=()
synth_data=()

# Use array assignment with glob patterns
if ls data/*.json 1> /dev/null 2>&1; then
    og_data=(data/*.json)
else
    echo "Warning: No JSON files found in data directory" >&2
fi

if ls synthetic_data/*.json 1> /dev/null 2>&1; then
    synth_data=(synthetic_data/*.json)
else
    echo "Warning: No JSON files found in synthetic_data directory" >&2
fi

# Properly concatenate arrays
data=("${og_data[@]}" "${synth_data[@]}")

hyperfine -P num_records 50 500 -D 50 -w 5 --export-markdown ${BENCH_RESULTS_FILE:-"bench_results.md"} \
  --prepare 'uv run generate_synthetic_data.py --num-records {num_records} --output-dir /tmp/{num_records}' \
  'uv run test_polars.py /tmp/{num_records}/*.json' \
  'uv run test_pandas.py /tmp/{num_records}/*.json'

rm -r /tmp/{50..500} 2> /dev/null
