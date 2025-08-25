# Comparing pandas and polars for a simple use-case using hyperfine

## Use case

The use-case is simple: given a JSON file with a list of records:

```json
[
    {"a": 1, "c":4, "name":"julie"},
    {"a": 3, "c":5, "name": null}
]
```
I need to list the columns which have **no null values**.

This could very well be done using SQL (SQLite for my specific use-case), but I'm used to the
dataframe primitives so my first instinct was to reach for pandas. Using pandas quickly felt slow,
so I wondered if for this simple use-case polars would be much faster.

## Simple test

### Setup and scripts
I downloaded a few JSON files in the [data folder](./data/), and I created two small `uv` based python scripts:

- [Polars](./test_polars.py) loads any json file given as argument, and outputs the list using `df.null_count()` followed by a list comprehension
- [Pandas](./test_pandas.py) loads any json file given as argument, and uses `isna()` together with the `sum()` agg followed by a `.query()`

These might not be the most optimal ways to achieve this goal in pandas, but they're the ones I ended up with after a quick glance at each tool's documentation.

### Running the tests

To compare these using `hyperfine`, you can just do

```bash
hyperfine 'uv run test_polars.py data/*.json' 'uv run test_pandas.py data/*.json' -w 5
```

Additionnally, you can ask hyperfine for a neat table format using the `--export-markdown $FILE` flag:

| Command | Mean [ms] | Min [ms] | Max [ms] | Relative |
|:---|---:|---:|---:|---:|
| `uv run test_polars.py data/*.json` | 69.0 ± 2.2 | 67.1 | 78.0 | 1.00 |
| `uv run test_pandas.py data/*.json` | 184.9 ± 2.7 | 182.5 | 194.1 | 2.68 ± 0.09 |


## Varying the number of records

One thing that `hyperfine` makes easy is running multiple comparison batches for different hyperparameter values.
In my specific case, I'm interested in the performance as the number of records varies from "small" files (dozens of records) to "large"
lists (a few hundred records). In absolute terms, these lists are small, so the difference shouldn't be huge, but I want to make sure
the commands run *quickly*, so that users of my tool can have this "snappy" feeling.

### Synthetic records

I created a small [python script](./generate_synthetic_data.py) that takes a JSON record file as input, and then copies random records
with tiny random transformations to inflate the number of records. Runnning the command

```bash
uv run generate_synthetic_data.py --num-records $NUM_RECORDS
```
will read all the JSON file in the default data folder (here `./data/`) and output `$NUM_RECORDS` modified versions of its records.

### Adding a prepare step

This can be used together with hyperfine's features to create synthetic records *before* running the benchmarks:

```bash
hyperfine --prepare 'uv run generate_synthetic_data.py --num-records 500 --output-dir /tmp/500' \
'uv run test_polars.py /tmp/500/*.json' 'uv run test_pandas.py /tmp/500/*.json'

rm -r /tmp/500
```
this creates synthetic records, stores them in `/tmp/500/`, and compares the performance of both scripts on the contents of
the newly created files.

### Parameter Scanning

The only remaining thing is making sure our hyperfine command does the above for *multiple values* of `$NUM_RECORDS`.
This is where the `-P` and `-D` flags are useful:
* The `-P` flag allows for *parameter scanning*, `-P num_records <MIN> <MAX>` will run tests for `num_records` values between `<MIN>` and `<MAX>`
* The `-D` flag is a *step size*, which allows us to only benchmark values that are meaningfully different from each other

In my specific case, I ended up scanning for lists of records with length ranging from 10 to 500, with a step-size of 50.

### Results

Running the benchmark is done in a single [bash script](./run_benchmark.bash), and the results are unsurprising:

| Command | Mean [ms] | Min [ms] | Max [ms] | Relative |
|:---|---:|---:|---:|---:|
| `uv run test_polars.py /tmp/50/*.json` | 69.8 ± 4.0 | 67.2 | 86.1 | 1.00 |
| `uv run test_pandas.py /tmp/50/*.json` | 185.3 ± 3.1 | 182.9 | 193.8 | 2.65 ± 0.16 |
| `uv run test_polars.py /tmp/100/*.json` | 71.9 ± 6.5 | 68.9 | 100.3 | 1.03 ± 0.11 |
| `uv run test_pandas.py /tmp/100/*.json` | 185.7 ± 1.8 | 184.6 | 191.2 | 2.66 ± 0.15 |
| `uv run test_polars.py /tmp/150/*.json` | 71.8 ± 3.1 | 70.0 | 81.0 | 1.03 ± 0.07 |
| `uv run test_pandas.py /tmp/150/*.json` | 193.0 ± 11.7 | 186.4 | 224.2 | 2.76 ± 0.23 |
| `uv run test_polars.py /tmp/200/*.json` | 71.1 ± 0.4 | 70.3 | 72.1 | 1.02 ± 0.06 |
| `uv run test_pandas.py /tmp/200/*.json` | 190.7 ± 5.1 | 187.5 | 203.3 | 2.73 ± 0.17 |
| `uv run test_polars.py /tmp/250/*.json` | 71.9 ± 1.2 | 71.1 | 76.2 | 1.03 ± 0.06 |
| `uv run test_pandas.py /tmp/250/*.json` | 192.6 ± 7.6 | 188.5 | 214.2 | 2.76 ± 0.19 |
| `uv run test_polars.py /tmp/300/*.json` | 72.1 ± 0.7 | 71.4 | 74.4 | 1.03 ± 0.06 |
| `uv run test_pandas.py /tmp/300/*.json` | 190.0 ± 1.3 | 189.0 | 193.3 | 2.72 ± 0.16 |
| `uv run test_polars.py /tmp/350/*.json` | 74.0 ± 3.6 | 71.8 | 85.4 | 1.06 ± 0.08 |
| `uv run test_pandas.py /tmp/350/*.json` | 194.4 ± 5.6 | 189.9 | 205.0 | 2.78 ± 0.18 |
| `uv run test_polars.py /tmp/400/*.json` | 73.5 ± 1.8 | 72.1 | 78.8 | 1.05 ± 0.06 |
| `uv run test_pandas.py /tmp/400/*.json` | 198.4 ± 6.0 | 190.9 | 211.4 | 2.84 ± 0.18 |
| `uv run test_polars.py /tmp/450/*.json` | 73.2 ± 0.6 | 72.2 | 75.0 | 1.05 ± 0.06 |
| `uv run test_pandas.py /tmp/450/*.json` | 198.0 ± 6.2 | 191.8 | 210.2 | 2.83 ± 0.18 |
| `uv run test_polars.py /tmp/500/*.json` | 74.2 ± 2.3 | 72.5 | 82.4 | 1.06 ± 0.07 |
| `uv run test_pandas.py /tmp/500/*.json` | 193.8 ± 2.7 | 191.9 | 200.1 | 2.77 ± 0.16 |

Within the specified range, the performance is quite stable: from 69ms to 100ms with polars, compared to pandas with range 185ms - 214ms.
The speedup for this simple use-case is roughly a 2.8 multiplier, which is quite nice for a near drop-in replacement !
