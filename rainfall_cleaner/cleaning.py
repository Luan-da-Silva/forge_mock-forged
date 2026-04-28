"""Core data-cleaning functions for the rainfall pipeline.

Each function operates on a copy of the input DataFrame and returns a new
DataFrame, making the transformations composable and side-effect-free.
"""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace from all object columns and title-case the Region column.

    Args:
        df: Input DataFrame with raw string columns.

    Returns:
        DataFrame with leading/trailing whitespace removed from all object
        columns and the ``Region`` column title-cased (if present).
    """
    result = df.copy()
    obj_cols = result.select_dtypes(include="object").columns
    for col in obj_cols:
        result[col] = result[col].astype(str).str.strip()
    if "Region" in result.columns:
        result["Region"] = result["Region"].str.title()
    logger.debug("Cleaned text columns: %s", list(obj_cols))
    return result


def parse_dates(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Parse a date column and drop rows where parsing fails.

    The named column is converted to ``datetime64`` in-place on a copy.
    Rows where the value cannot be parsed are silently dropped.

    Args:
        df: Input DataFrame containing the date column.
        col: Name of the column to parse as dates.

    Returns:
        DataFrame with ``col`` converted to ``datetime64`` dtype and
        rows with unparseable dates removed.

    Raises:
        KeyError: If ``col`` is not present in the DataFrame.
    """
    result = df.copy()
    result[col] = pd.to_datetime(result[col], errors="coerce")
    before = len(result)
    result = result[result[col].notna()].copy()
    dropped = before - len(result)
    logger.info("Dropped %d rows with invalid dates in column '%s'.", dropped, col)
    return result


def normalize_numeric(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Normalize a numeric column stored as strings.

    Converts comma-decimal notation (e.g. ``"20,3"``) to dot-decimal
    (``"20.3"``), strips whitespace, coerces to ``float``, and fills any
    remaining ``NaN`` values with the column median.

    Args:
        df: Input DataFrame containing the column to normalize.
        col: Name of the column to normalize.

    Returns:
        DataFrame with ``col`` converted to ``float`` and ``NaN`` values
        replaced by the column median.

    Raises:
        KeyError: If ``col`` is not present in the DataFrame.
    """
    result = df.copy()
    result[col] = (
        result[col]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .str.replace(" ", "", regex=False)
    )
    result[col] = pd.to_numeric(result[col], errors="coerce")
    median_val = result[col].median(skipna=True)
    result[col] = result[col].fillna(median_val)
    logger.debug("Normalized column '%s' (median fill: %s).", col, median_val)
    return result


def deduplicate(df: pd.DataFrame, subset: list[str]) -> pd.DataFrame:
    """Remove duplicate rows based on a subset of columns.

    The first occurrence of each duplicate group is kept.

    Args:
        df: Input DataFrame potentially containing duplicate rows.
        subset: Column names to consider when identifying duplicates.

    Returns:
        DataFrame with duplicate rows removed and the index reset.
    """
    before = len(df)
    result = df.drop_duplicates(subset=subset).reset_index(drop=True)
    dropped = before - len(result)
    logger.info("Removed %d duplicate rows on columns %s.", dropped, subset)
    return result
