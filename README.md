# rainfall-cleaner

A production-ready Python package for cleaning messy rainfall CSV data.  It
extracts the logic from an exploratory data-science notebook and packages it
as a composable, type-annotated, fully tested pipeline.

## Features

- Strips whitespace and standardises casing in text columns
- Parses dates with `pd.to_datetime`, silently dropping unparseable rows
- Normalises numeric columns (comma-decimal → dot-decimal, NaN → median)
- Deduplicates on configurable column subsets
- Saves cleaned CSV and a descriptive summary to an output directory
- Generates a time-series line plot grouped by region

## Installation

```bash
pip install -e .          # runtime dependencies only
pip install -e ".[dev]"   # adds pytest for running the test suite
```

## Usage

### Full pipeline

```python
from pathlib import Path
from rainfall_cleaner import clean_rainfall

df = clean_rainfall(
    input_path=Path("data/messy_rainfall.csv"),
    output_dir=Path("results"),
)
print(df.head())
```

After the call, `results/` will contain:

| File | Contents |
|------|----------|
| `cleaned_rainfall.csv` | Cleaned data with columns `Date`, `Region`, `Rainfall(mm)` |
| `summary.txt` | Output of `df.describe(include="all")` |

### Individual cleaning steps

```python
import pandas as pd
from rainfall_cleaner.cleaning import (
    clean_text_columns,
    parse_dates,
    normalize_numeric,
    deduplicate,
)

df = pd.read_csv("data/messy_rainfall.csv")
df = clean_text_columns(df)           # strip whitespace, title-case Region
df = parse_dates(df, "Date")          # parse Date → datetime64, drop NaT rows
df = normalize_numeric(df, "Rainfall(mm)")  # comma-decimal, NaN → median
df = deduplicate(df, ["Date", "Region"])    # remove duplicates
```

### Plotting

```python
from pathlib import Path
from rainfall_cleaner.plotting import plot_rainfall

plot_rainfall(df, output_path=Path("results/quick_plot.png"))
```

## API Reference

### `rainfall_cleaner.clean_rainfall(input_path, output_dir)`

Full pipeline entry point.

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_path` | `Path` | Path to the raw input CSV |
| `output_dir` | `Path` | Directory for output files (created if absent) |

**Returns:** cleaned `pd.DataFrame` with columns `Date`, `Region`, `Rainfall(mm)`.

---

### `rainfall_cleaner.cleaning`

| Function | Signature | Description |
|----------|-----------|-------------|
| `clean_text_columns` | `(df) → DataFrame` | Strip whitespace; title-case `Region` |
| `parse_dates` | `(df, col) → DataFrame` | Parse dates; drop unparseable rows |
| `normalize_numeric` | `(df, col) → DataFrame` | Comma-decimal → float; NaN → median |
| `deduplicate` | `(df, subset) → DataFrame` | Drop duplicates on column subset |

### `rainfall_cleaner.io`

| Function | Signature | Description |
|----------|-----------|-------------|
| `load_raw` | `(path) → DataFrame` | Load raw CSV |
| `save_cleaned` | `(df, path) → None` | Save cleaned CSV |
| `save_summary` | `(df, path) → None` | Save descriptive summary as text |

### `rainfall_cleaner.plotting`

| Function | Signature | Description |
|----------|-----------|-------------|
| `plot_rainfall` | `(df, output_path=None) → None` | Time-series line plot by region |

## Running the tests

```bash
pytest tests/ -v
```

## License

MIT
