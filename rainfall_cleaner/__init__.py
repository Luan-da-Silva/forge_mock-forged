"""rainfall_cleaner — production-ready pipeline for cleaning rainfall CSV data.

Public API
----------
``clean_rainfall(input_path, output_dir)``
    Run the full cleaning pipeline on a raw CSV file and write the
    cleaned CSV and a descriptive summary to ``output_dir``.

Example usage::

    from pathlib import Path
    from rainfall_cleaner import clean_rainfall

    df = clean_rainfall(
        input_path=Path("data/messy_rainfall.csv"),
        output_dir=Path("results"),
    )
    print(df.head())
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from .cleaning import clean_text_columns, deduplicate, normalize_numeric, parse_dates
from .io import load_raw, save_cleaned, save_summary

__all__ = ["clean_rainfall"]

logger = logging.getLogger(__name__)


def clean_rainfall(input_path: Path, output_dir: Path) -> pd.DataFrame:
    """Full pipeline: load -> clean -> save.  Returns the cleaned DataFrame.

    Steps performed:

    1. Load raw CSV from ``input_path``.
    2. Strip whitespace and title-case all string columns.
    3. Parse the ``Date`` column; drop rows with unparseable dates.
    4. Normalise the ``Rainfall(mm)`` column (comma-decimal → dot-decimal,
       whitespace removal, NaN imputation with median).
    5. Deduplicate on ``["Date", "Region"]``.
    6. Sort by date and region, then save ``cleaned_rainfall.csv`` and
       ``summary.txt`` to ``output_dir``.

    Args:
        input_path: Path to the raw input CSV file.
        output_dir: Directory where ``cleaned_rainfall.csv`` and
            ``summary.txt`` will be written (created if absent).

    Returns:
        Cleaned DataFrame with columns ``Date``, ``Region``,
        ``Rainfall(mm)``.
    """
    input_path = Path(input_path)
    output_dir = Path(output_dir)

    df = load_raw(input_path)
    df = clean_text_columns(df)
    df = parse_dates(df, "Date")
    df = normalize_numeric(df, "Rainfall(mm)")
    df = deduplicate(df, subset=["Date", "Region"])

    clean = (
        df[["Date", "Region", "Rainfall(mm)"]]
        .sort_values(["Date", "Region"])
        .reset_index(drop=True)
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    save_cleaned(clean, output_dir / "cleaned_rainfall.csv")
    save_summary(clean, output_dir / "summary.txt")

    logger.info("Pipeline complete — %d clean rows written to '%s'.", len(clean), output_dir)
    return clean
