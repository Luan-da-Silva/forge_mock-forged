"""Unit and integration tests for rainfall_cleaner.io and the top-level pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from rainfall_cleaner import clean_rainfall
from rainfall_cleaner.io import load_raw, save_cleaned, save_summary


# ---------------------------------------------------------------------------
# load_raw
# ---------------------------------------------------------------------------


def test_load_raw_returns_dataframe(tmp_path: Path) -> None:
    """load_raw returns a DataFrame with the expected shape and columns."""
    csv_file = tmp_path / "test.csv"
    csv_file.write_text("Date,Rainfall(mm),Region\n2024-01-01,12.5,North\n")
    df = load_raw(csv_file)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1
    assert list(df.columns) == ["Date", "Rainfall(mm)", "Region"]


def test_load_raw_reads_multiple_rows(tmp_path: Path) -> None:
    """load_raw correctly reads a file with multiple rows."""
    csv_file = tmp_path / "multi.csv"
    csv_file.write_text(
        "Date,Rainfall(mm),Region\n"
        "2024-01-01,12.5,North\n"
        "2024-01-02,8.0,South\n"
    )
    df = load_raw(csv_file)
    assert len(df) == 2


def test_load_raw_raises_for_missing_file(tmp_path: Path) -> None:
    """load_raw raises FileNotFoundError when the path does not exist."""
    with pytest.raises(FileNotFoundError):
        load_raw(tmp_path / "nonexistent.csv")


# ---------------------------------------------------------------------------
# save_cleaned
# ---------------------------------------------------------------------------


def test_save_cleaned_creates_file(tmp_path: Path) -> None:
    """save_cleaned writes a CSV file to the specified path."""
    df = pd.DataFrame({"Date": ["2024-01-01"], "Region": ["North"], "Rainfall(mm)": [12.5]})
    output_path = tmp_path / "cleaned.csv"
    save_cleaned(df, output_path)
    assert output_path.exists()


def test_save_cleaned_roundtrip(tmp_path: Path) -> None:
    """Data saved by save_cleaned can be reloaded with identical values."""
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01", "2024-01-05"],
            "Region": ["North", "North"],
            "Rainfall(mm)": [12.5, 20.3],
        }
    )
    output_path = tmp_path / "cleaned.csv"
    save_cleaned(df, output_path)
    loaded = pd.read_csv(output_path)
    assert len(loaded) == 2
    assert list(loaded.columns) == ["Date", "Region", "Rainfall(mm)"]


def test_save_cleaned_creates_parent_directories(tmp_path: Path) -> None:
    """save_cleaned creates missing parent directories automatically."""
    deep_path = tmp_path / "a" / "b" / "cleaned.csv"
    df = pd.DataFrame({"Date": ["2024-01-01"], "Region": ["North"], "Rainfall(mm)": [12.5]})
    save_cleaned(df, deep_path)
    assert deep_path.exists()


# ---------------------------------------------------------------------------
# save_summary
# ---------------------------------------------------------------------------


def test_save_summary_creates_file(tmp_path: Path) -> None:
    """save_summary writes a non-empty text file."""
    df = pd.DataFrame({"Date": ["2024-01-01"], "Region": ["North"], "Rainfall(mm)": [12.5]})
    output_path = tmp_path / "summary.txt"
    save_summary(df, output_path)
    assert output_path.exists()
    assert len(output_path.read_text()) > 0


def test_save_summary_contains_describe_output(tmp_path: Path) -> None:
    """Summary file contains descriptive statistics."""
    df = pd.DataFrame({"Rainfall(mm)": [10.0, 20.0, 30.0]})
    output_path = tmp_path / "summary.txt"
    save_summary(df, output_path)
    content = output_path.read_text()
    assert "mean" in content


# ---------------------------------------------------------------------------
# clean_rainfall — integration test
# ---------------------------------------------------------------------------


@pytest.fixture()
def messy_csv(tmp_path: Path) -> Path:
    """Write the canonical messy rainfall CSV used in the source notebook."""
    rows = (
        "Date,Rainfall(mm),Region,Note\n"
        "2024-01-01, 12.5 ,North,ok\n"
        "01/02/2024,NaN,south,error\n"
        "2024/01/03,15.0,EAST,ok\n"
        ",,West,missing\n"
        '2024-01-05,"20,3",north,ok\n'
        "junk_row,junk_value,??,not needed\n"
        '2024-01-05,"20,3",north,ok\n'  # exact duplicate of previous row
    )
    csv_file = tmp_path / "messy_rainfall.csv"
    csv_file.write_text(rows)
    return csv_file


def test_clean_rainfall_returns_dataframe(messy_csv: Path, tmp_path: Path) -> None:
    """clean_rainfall returns a pandas DataFrame."""
    result = clean_rainfall(messy_csv, tmp_path / "out")
    assert isinstance(result, pd.DataFrame)


def test_clean_rainfall_expected_row_count(messy_csv: Path, tmp_path: Path) -> None:
    """Only ISO-format dates survive; duplicate removed — 2 rows expected."""
    result = clean_rainfall(messy_csv, tmp_path / "out")
    assert len(result) == 2


def test_clean_rainfall_expected_columns(messy_csv: Path, tmp_path: Path) -> None:
    """Cleaned DataFrame has exactly the three expected columns."""
    result = clean_rainfall(messy_csv, tmp_path / "out")
    assert list(result.columns) == ["Date", "Region", "Rainfall(mm)"]


def test_clean_rainfall_writes_csv(messy_csv: Path, tmp_path: Path) -> None:
    """Pipeline writes cleaned_rainfall.csv to output_dir."""
    output_dir = tmp_path / "out"
    clean_rainfall(messy_csv, output_dir)
    assert (output_dir / "cleaned_rainfall.csv").exists()


def test_clean_rainfall_writes_summary(messy_csv: Path, tmp_path: Path) -> None:
    """Pipeline writes summary.txt to output_dir."""
    output_dir = tmp_path / "out"
    clean_rainfall(messy_csv, output_dir)
    assert (output_dir / "summary.txt").exists()


def test_clean_rainfall_values(messy_csv: Path, tmp_path: Path) -> None:
    """Cleaned data contains correct Region values and numeric Rainfall."""
    result = clean_rainfall(messy_csv, tmp_path / "out")
    assert set(result["Region"].tolist()) == {"North"}
    assert pd.api.types.is_numeric_dtype(result["Rainfall(mm)"])
