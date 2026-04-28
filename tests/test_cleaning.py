"""Unit tests for rainfall_cleaner.cleaning module."""

from __future__ import annotations

import pandas as pd
import pytest

from rainfall_cleaner.cleaning import (
    clean_text_columns,
    deduplicate,
    normalize_numeric,
    parse_dates,
)


# ---------------------------------------------------------------------------
# clean_text_columns
# ---------------------------------------------------------------------------


def test_clean_text_columns_strips_whitespace() -> None:
    """Leading and trailing whitespace is removed from all object columns."""
    df = pd.DataFrame({"Region": ["  North  ", "south "], "Note": [" ok", "error "]})
    result = clean_text_columns(df)
    assert result["Region"].tolist() == ["North", "South"]
    assert result["Note"].tolist() == ["ok", "error"]


def test_clean_text_columns_title_cases_region() -> None:
    """Region column values are title-cased regardless of input casing."""
    df = pd.DataFrame({"Region": ["north", "SOUTH", "east"]})
    result = clean_text_columns(df)
    assert result["Region"].tolist() == ["North", "South", "East"]


def test_clean_text_columns_no_region_col() -> None:
    """Function does not raise when the DataFrame has no Region column."""
    df = pd.DataFrame({"Note": [" ok ", " error "]})
    result = clean_text_columns(df)
    assert result["Note"].tolist() == ["ok", "error"]


def test_clean_text_columns_does_not_mutate_input() -> None:
    """Original DataFrame is not modified."""
    df = pd.DataFrame({"Region": ["  north  "]})
    original_value = df["Region"].iloc[0]
    clean_text_columns(df)
    assert df["Region"].iloc[0] == original_value


# ---------------------------------------------------------------------------
# parse_dates
# ---------------------------------------------------------------------------


def test_parse_dates_converts_to_datetime() -> None:
    """Valid ISO-format dates are converted to datetime64."""
    df = pd.DataFrame({"Date": ["2024-01-01", "2024-01-05"]})
    result = parse_dates(df, "Date")
    assert pd.api.types.is_datetime64_any_dtype(result["Date"])
    assert len(result) == 2


def test_parse_dates_drops_invalid_strings() -> None:
    """Rows with unparseable date strings are dropped."""
    df = pd.DataFrame({"Date": ["2024-01-01", "junk_row", "2024-01-05"]})
    result = parse_dates(df, "Date")
    assert len(result) == 2


def test_parse_dates_drops_empty_strings() -> None:
    """Rows with empty date values are dropped."""
    df = pd.DataFrame({"Date": ["2024-01-01", "", "2024-01-05"]})
    result = parse_dates(df, "Date")
    assert len(result) == 2


def test_parse_dates_drops_nat_values() -> None:
    """Rows with None/NaT date values are dropped."""
    df = pd.DataFrame({"Date": ["2024-01-01", None]})
    result = parse_dates(df, "Date")
    assert len(result) == 1


def test_parse_dates_does_not_mutate_input() -> None:
    """Original DataFrame is not modified."""
    df = pd.DataFrame({"Date": ["2024-01-01", "junk"]})
    original_len = len(df)
    parse_dates(df, "Date")
    assert len(df) == original_len


# ---------------------------------------------------------------------------
# normalize_numeric
# ---------------------------------------------------------------------------


def test_normalize_numeric_comma_to_dot() -> None:
    """Comma-decimal notation is converted to dot-decimal notation."""
    df = pd.DataFrame({"Rainfall(mm)": ["20,3", "12.5"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall(mm)"].tolist() == pytest.approx([20.3, 12.5])


def test_normalize_numeric_strips_whitespace() -> None:
    """Leading and trailing whitespace inside values is removed."""
    df = pd.DataFrame({"Rainfall(mm)": [" 12.5 ", " 20.3 "]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert result["Rainfall(mm)"].tolist() == pytest.approx([12.5, 20.3])


def test_normalize_numeric_nan_imputed_with_median() -> None:
    """Non-numeric values are replaced by the column median."""
    df = pd.DataFrame({"Rainfall(mm)": ["10.0", "NaN", "20.0"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    # median of [10.0, 20.0] = 15.0
    assert result["Rainfall(mm)"].iloc[1] == pytest.approx(15.0)
    assert result["Rainfall(mm)"].isna().sum() == 0


def test_normalize_numeric_result_is_float() -> None:
    """Resulting column dtype is numeric (float)."""
    df = pd.DataFrame({"Rainfall(mm)": ["12.5", "20.3"]})
    result = normalize_numeric(df, "Rainfall(mm)")
    assert pd.api.types.is_numeric_dtype(result["Rainfall(mm)"])


def test_normalize_numeric_does_not_mutate_input() -> None:
    """Original DataFrame is not modified."""
    df = pd.DataFrame({"Rainfall(mm)": ["20,3"]})
    original_value = df["Rainfall(mm)"].iloc[0]
    normalize_numeric(df, "Rainfall(mm)")
    assert df["Rainfall(mm)"].iloc[0] == original_value


# ---------------------------------------------------------------------------
# deduplicate
# ---------------------------------------------------------------------------


def test_deduplicate_removes_exact_duplicates() -> None:
    """Duplicate rows on the specified subset are removed."""
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "Region": ["North", "North", "South"],
            "Rainfall(mm)": [12.5, 12.5, 8.0],
        }
    )
    result = deduplicate(df, subset=["Date", "Region"])
    assert len(result) == 2


def test_deduplicate_keeps_first_occurrence() -> None:
    """When duplicates are found the first occurrence is retained."""
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01", "2024-01-01"],
            "Region": ["North", "North"],
            "Value": [1, 2],
        }
    )
    result = deduplicate(df, subset=["Date", "Region"])
    assert len(result) == 1
    assert result["Value"].iloc[0] == 1


def test_deduplicate_no_duplicates_unchanged() -> None:
    """DataFrame without duplicates is returned unchanged."""
    df = pd.DataFrame({"Date": ["2024-01-01", "2024-01-02"], "Region": ["North", "South"]})
    result = deduplicate(df, subset=["Date", "Region"])
    assert len(result) == 2


def test_deduplicate_resets_index() -> None:
    """The returned DataFrame has a clean zero-based integer index."""
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "Region": ["North", "North", "South"],
        }
    )
    result = deduplicate(df, subset=["Date", "Region"])
    assert result.index.tolist() == list(range(len(result)))
