#!/usr/bin/env python3
"""Share of scheduled service actually delivered, bus vs rail.

Reads data/service_delivery.csv — CTA's own monthly "Meeting the Moment"
scorecard figures, Jun 2022–May 2023 (see docs/service_delivery.md for
provenance, definitions, and the revision rule). Bus = actual trips
divided by scheduled trips; rail = trains passing through track circuits
divided by scheduled service. This is CTA's self-reported delivery rate,
not an independent trip-level audit: the GTFS-Realtime comparison still
needs the free Bus Tracker and Train Tracker API keys.

Run: python3 service_delivery.py  (reads data/service_delivery.csv,
writes charts/service_delivery.png)
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.dates as mdates  # noqa: E402
from datetime import datetime  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "data", "service_delivery.csv")
OUT = os.path.join(HERE, "charts", "service_delivery.png")


def main():
    with open(CSV, newline="") as f:
        rows = list(csv.DictReader(f))
    months = [datetime.strptime(r["month"], "%Y-%m") for r in rows]
    rail = [float(r["rail_pct"]) for r in rows]
    bus = [float(r["bus_pct"]) for r in rows]
    gaps = [float(r["big_gaps_bus_pct"]) for r in rows]

    print(f"{'month':>7} {'rail':>6} {'bus':>6} {'big gaps (bus)':>15}")
    for m, ra, b, g in zip(months, rail, bus, gaps):
        print(f"{m.strftime('%Y-%m'):>7} {ra:>5.1f}% {b:>5.1f}% "
              f"{g:>14.1f}%")
    rail_avg = sum(rail) / len(rail)
    bus_avg = sum(bus) / len(bus)
    print(f"Mean over window: rail {rail_avg:.1f}%, bus {bus_avg:.1f}% "
          f"(gap {bus_avg - rail_avg:.1f} pts)")
    print(f"Worst month for rail: {months[rail.index(min(rail))]:%Y-%m} "
          f"at {min(rail):.1f}% — about 1 in 4 scheduled trains never ran")

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(months, rail, marker="o", markersize=4, color="tab:red",
            label="Rail delivered")
    ax.plot(months, bus, marker="o", markersize=4, color="tab:blue",
            label="Bus delivered")
    ax.set_ylim(65, 100)
    ax.set_ylabel("% of scheduled service delivered")
    ax.set_title("Share of scheduled service actually delivered — "
                 "CTA's own scorecards\nJun 2022–May 2023")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right")
    ax.axvline(datetime(2022, 10, 1), color="gray", linestyle="--",
               alpha=0.7)
    ax.text(datetime(2022, 10, 1), 98.5, "Rail schedules\noptimized\nOct 2022",
            fontsize=9, ha="center", va="top", color="dimgray")
    ax.axvline(datetime(2023, 1, 1), color="gray", linestyle="--",
               alpha=0.7)
    ax.text(datetime(2023, 1, 1), 98.5, "Bus schedules cut\nJan 2023\n(denominator shrank)",
            fontsize=9, ha="center", va="top", color="dimgray")
    ax.annotate(f"Rail averaged {rail_avg:.1f}% vs bus {bus_avg:.1f}%",
                xy=(datetime(2022, 6, 1), rail[0]),
                xytext=(datetime(2022, 7, 15), 69),
                fontsize=10, fontweight="bold", color="tab:red",
                arrowprops=dict(arrowstyle="->", color="tab:red"))
    ax.text(0.01, 0.02,
            "Bus = actual trips ÷ scheduled trips. Rail = trains through "
            "track circuits ÷ scheduled service.\nImprovement is partly "
            "denominator shrinkage: fewer scheduled trips after the "
            "optimizations.",
            transform=ax.transAxes, va="bottom", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                      alpha=0.85))
    fig.tight_layout()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
