"""Visualization utilities for rainfall data.

Provides a single public function, ``plot_rainfall``, which generates a
time-series line plot grouped by region and optionally saves it to disk.
"""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

logger = logging.getLogger(__name__)


def plot_rainfall(
    df: pd.DataFrame,
    output_path: Path | None = None,
) -> None:
    """Generate a line plot of rainfall over time, grouped by region.

    Creates a ``matplotlib`` figure with one line per region.  If
    ``output_path`` is supplied the figure is saved to that path at 160 dpi
    and then closed; otherwise it is left open for interactive display.

    Args:
        df: DataFrame with at least ``Date`` and ``Rainfall(mm)`` columns.
            An optional ``Region`` column enables per-region coloring.
        output_path: If provided, the plot is saved to this file path.
            Any format supported by Matplotlib (PNG, PDF, SVG, …) is
            accepted.  Parent directories are created automatically.
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    if "Region" in df.columns:
        for region, group in df.groupby("Region"):
            ax.plot(
                group["Date"],
                group["Rainfall(mm)"],
                marker="o",
                label=str(region),
            )
        ax.legend(title="Region")
    else:
        ax.plot(df["Date"], df["Rainfall(mm)"], marker="o")

    ax.set_title("Rainfall Over Time")
    ax.set_xlabel("Date")
    ax.set_ylabel("Rainfall (mm)")
    plt.tight_layout()

    if output_path is not None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=160)
        logger.info("Saved plot to '%s'.", output_path)
        plt.close(fig)
