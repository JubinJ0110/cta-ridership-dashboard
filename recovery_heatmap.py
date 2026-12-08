#!/usr/bin/env python3
"""Recovery heatmap: every month since 2020 as % of the same month in 2019.

One cell per year x month, so the whole recovery story is visible at a
glance: the red 2020 trough, the slow climb through 2021-2023, and the
greenest months in 2025-2026. Monthly totals are compared to the same
month in 2019 (the pre-COVID baseline); 2019 and the compared year have
the same number of days in every month except February in leap years.

Run: python3 recovery_heatmap.py  (reads data/ridership.sqlite, writes
charts/recovery_heatmap.png)
"""
import os
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "data", "ridership.sqlite")
OUT = os.path.join(HERE, "charts", "recovery_heatmap.png")
YEARS = list(range(2020, 2027))
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def main():
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT service_date, total_rides FROM ridership").fetchall()
    con.close()

    def mt(y, m):
        return sum(t for d, t in rows if d.startswith(f"{y}-{m:02d}"))

    base = {m: mt(2019, m) for m in range(1, 13)}
    grid = np.full((len(YEARS), 12), np.nan)
    for i, y in enumerate(YEARS):
        for m in range(1, 13):
            tot = mt(y, m)
            if tot:
                grid[i, m - 1] = 100.0 * tot / base[m]

    worst = np.nanmin(grid)
    wy, wm = np.unravel_index(np.nanargmin(grid), grid.shape)
    best26 = np.nanmax(grid[-1])
    bm = int(np.nanargmax(grid[-1])) + 1
    print(f"Worst month: {MONTHS[wm]} {YEARS[wy]} — {worst:.1f}% of "
          f"{MONTHS[wm]} 2019")
    print(f"Best 2026 month: {MONTHS[bm - 1]} 2026 — {best26:.1f}% of 2019")
    print(f"2026 row (Jan-Sep): "
          + ", ".join(f"{v:.0f}%" for v in grid[-1] if not np.isnan(v)))

    fig, ax = plt.subplots(figsize=(11, 6))
    masked = np.ma.masked_invalid(grid)
    im = ax.imshow(masked, cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(12))
    ax.set_xticklabels(MONTHS)
    ax.set_yticks(range(len(YEARS)))
    ax.set_yticklabels([str(y) for y in YEARS])
    ax.set_title("Recovery heatmap: monthly rides as % of the same month "
                 "in 2019")
    for i in range(len(YEARS)):
        for j in range(12):
            v = grid[i, j]
            if np.isnan(v):
                continue
            # RdYlGn is dark at both ends (deep red, deep green) and
            # light in the middle (yellow): white text at the ends.
            color = "white" if (v < 40 or v > 70) else "black"
            ax.text(j, i, f"{v:.0f}%", ha="center", va="center",
                    fontsize=9, color=color)
    cbar = fig.colorbar(im, ax=ax, shrink=0.9)
    cbar.set_label("% of same month in 2019")
    ax.text(0.01, -0.14,
            "Monthly totals vs the same month in 2019. Feb 2020 had 29 days "
            "vs 28 in Feb 2019, so its cell is flattered ~4%.\n"
            "2026 is Jan–Sep only — Oct–Dec are blank until the data lands.",
            transform=ax.transAxes, va="top", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                      alpha=0.85))
    fig.tight_layout()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
