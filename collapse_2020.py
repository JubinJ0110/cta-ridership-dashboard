#!/usr/bin/env python3
"""The 2020 collapse: average daily rides by month, 2019 vs 2020 vs 2021.

The monthly shape of the COVID drop, which the yearly totals hide:
January-February 2020 were running *above* 2019, March fell off a
cliff mid-month, April bottomed at about a fifth of April 2019, and
2021 climbed all year without ever reaching half of 2019 until the
autumn. Average daily rides per month (not monthly totals) so months
of different lengths compare fairly.

Run: python3 collapse_2020.py  (reads data/ridership.sqlite, writes
charts/collapse_2020.png)
"""
import os
import sqlite3

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "data", "ridership.sqlite")
OUT = os.path.join(HERE, "charts", "collapse_2020.png")
YEARS = [2019, 2020, 2021]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def main():
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT service_date, total_rides FROM ridership").fetchall()
    con.close()

    def avg_daily(y, m):
        vals = [t for d, t in rows if d.startswith(f"{y}-{m:02d}")]
        return sum(vals) / len(vals) / 1e3 if vals else None

    series = {y: [avg_daily(y, m) for m in range(1, 13)] for y in YEARS}
    apr19, apr20 = series[2019][3], series[2020][3]
    oct19, oct21 = series[2019][9], series[2021][9]
    print(f"Apr 2020: {apr20:.0f}k/day — {100 * apr20 / apr19:.1f}% of "
          f"Apr 2019 ({apr19:.0f}k/day)")
    print(f"Jan 2020: {series[2020][0]:.0f}k/day vs Jan 2019 "
          f"{series[2019][0]:.0f}k/day "
          f"({100 * series[2020][0] / series[2019][0]:.1f}%)")
    print(f"Oct 2021: {oct21:.0f}k/day — {100 * oct21 / oct19:.1f}% of "
          f"Oct 2019 ({oct19:.0f}k/day)")

    fig, ax = plt.subplots(figsize=(11, 5.5))
    colors = {"2019": "tab:blue", "2020": "tab:red", "2021": "tab:orange"}
    for y in YEARS:
        ax.plot(range(1, 13), series[y], marker="o", markersize=4,
                label=str(y), color=colors[str(y)])
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTHS)
    ax.set_ylabel("Thousand rides per day")
    ax.set_title("The 2020 collapse: average daily rides by month, "
                 "2019 vs 2020 vs 2021")
    ax.set_ylim(0, max(series[2019]) * 1.15)
    ax.grid(alpha=0.3)
    ax.legend()
    ax.annotate(f"Apr 2020: {apr20:.0f}k/day\n"
                f"{100 * apr20 / apr19:.0f}% of Apr 2019",
                xy=(4, apr20), xytext=(5.6, apr20 + 260),
                fontsize=10, fontweight="bold", color="tab:red",
                arrowprops=dict(arrowstyle="->", color="tab:red"))
    ax.annotate(f"Oct 2021: {oct21:.0f}k/day\n"
                f"{100 * oct21 / oct19:.0f}% of Oct 2019",
                xy=(10, oct21), xytext=(7.2, oct21 + 320),
                fontsize=10, color="tab:orange",
                arrowprops=dict(arrowstyle="->", color="tab:orange"))
    ax.text(0.01, 0.97,
            "Jan–Feb 2020 ran above 2019 before the drop; March fell "
            "mid-month as lockdowns began.\n2021 climbed all year but "
            "stayed under half of 2019 until the autumn.",
            transform=ax.transAxes, va="top", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                      alpha=0.85))
    fig.tight_layout()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
