"""I/O utilities for loading raw CSV data and saving cleaned outputs.

Functions here handle only reading from and writing to the file system;
no cleaning logic lives in this module.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def load_raw(path: Path) -> pd.DataFrame:
    """Load a raw CSV file into a DataFrame.

    Args:
        path: Path to the CSV file to load.

    Returns:
        DataFrame containing the raw CSV data.

    Raises:
        FileNotFoundError: If the file does not exist at ``path``.
    """
    path = Path(path)
    df = pd.read_csv(path)
    logger.info("Loaded %d rows from '%s'.", len(df), path)
    return df


def save_cleaned(df: pd.DataFrame, path: Path) -> None:
    """Save a cleaned DataFrame to a CSV file.

    Parent directories are created automatically if they do not exist.

    Args:
        df: Cleaned DataFrame to save.
        path: Destination path for the CSV file.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Saved cleaned data (%d rows) to '%s'.", len(df), path)


def save_summary(df: pd.DataFrame, path: Path) -> None:
    """Save a descriptive summary of a DataFrame to a text file.

    Writes the output of ``df.describe(include="all")`` as plain text.
    Parent directories are created automatically if they do not exist.

    Args:
        df: DataFrame to summarize.
        path: Destination path for the summary text file.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(df.describe(include="all").to_string(), encoding="utf-8")
    logger.info("Saved summary to '%s'.", path)
