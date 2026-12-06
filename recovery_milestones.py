#!/usr/bin/env python3
"""When does CTA get back to 80% / 90% / 100% of 2019?

SCENARIO, not a forecast: take the 2026 full-year projection (pace
method from pace_tracker.py: Jan-Sep 2026 pace vs Jan-Sep 2025, scaled
by the full 2025 total) and grow it at the Jan-Sep 2026 year-over-year
pace every year, then read off the first year each threshold is
crossed. The scenario says nothing about whether growth actually holds
— it only answers "at the current pace, when?".

Run: python3 recovery_milestones.py  (reads data/ridership.sqlite,
writes charts/recovery_milestones.png)
"""
import math
import os
import sqlite3

import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "data", "ridership.sqlite")
OUT = os.path.join(HERE, "charts", "recovery_milestones.png")
THRESHOLDS = (80, 90, 100)


def main():
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT service_date, total_rides FROM ridership").fetchall()
    con.close()

    def mt(y, m1=1, m2=12):
        return sum(t for d, t in rows
                   if d.startswith(str(y)) and m1 <= int(d[5:7]) <= m2)

    fy19 = mt(2019)
    actuals = {y: mt(y) / 1e6 for y in range(2019, 2026)}
    pace = mt(2026, 1, 9) / mt(2025, 1, 9) - 1
    proj2026 = mt(2026, 1, 9) / mt(2025, 1, 9) * mt(2025) / 1e6
    print(f"2019 total: {fy19 / 1e6:.1f}M")
    print(f"Jan-Sep 2026 pace vs 2025: {pace * 100:+.2f}%")
    print(f"2026 projection: {proj2026:.1f}M "
          f"({100 * proj2026 / (fy19 / 1e6):.1f}% of 2019)")

    # Scenario: constant annual growth at the 2026 pace, from the 2026
    # projection, until the 100% threshold is crossed.
    scen_years = [2026]
    scen = [proj2026]
    while scen[-1] < fy19 / 1e6 and scen_years[-1] < 2045:
        scen_years.append(scen_years[-1] + 1)
        scen.append(scen[-1] * (1 + pace))
    milestones = {}
    for pct in THRESHOLDS:
        target = pct / 100 * fy19 / 1e6
        for y, v in zip(scen_years, scen):
            if v >= target:
                milestones[pct] = (y, v)
                break
        print(f"{pct}% of 2019 ({target:.1f}M): first reached in "
              f"{milestones[pct][0]} ({milestones[pct][1]:.1f}M that year)")

    years = list(range(2019, 2026)) + scen_years
    vals = [actuals[y] for y in range(2019, 2026)] + scen
    colors = ["tab:gray"] + ["tab:blue"] * 6 + ["tab:orange"] * (
        len(years) - 7)  # 2026 projection onward in orange: projected, not actual

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.set_xlim(years[0] - 0.7, years[-1] + 3.2)  # room for threshold labels
    ax.bar(years, vals, color=colors, width=0.7)
    ax.plot(scen_years, scen, "o-", color="tab:orange", linewidth=2,
            label="Scenario: +%.1f%%/yr from 2026 projection" % (pace * 100))
    for pct in THRESHOLDS:
        target = pct / 100 * fy19 / 1e6
        ax.axhline(target, color="tab:green", linestyle="--", linewidth=1)
        ax.text(years[-1] + 0.3, target, f"{pct}% of 2019\n{target:.0f}M",
                va="center", fontsize=9, color="tab:green")
        if pct == 100:
            # No bold annotation: the point sits under the scenario box,
            # and the box already states "100% in 2037".
            continue
        y, v = milestones[pct]
        ax.annotate(f"{pct}% in {y}", (y, v),
                    textcoords="offset points", xytext=(0, 10),
                    ha="center", fontsize=10, fontweight="bold")
    ax.set_xticks(years)
    ax.set_xticklabels([str(y) for y in years], rotation=45, ha="right")
    ax.set_ylabel("Total rides (millions)")
    ax.set_ylim(0, max(vals) * 1.12)
    ax.set_title("When does CTA get back to 80% / 90% / 100% of 2019?")
    ax.text(0.01, 0.97,
            "SCENARIO — not a forecast: assumes the Jan–Sep 2026 pace "
            f"(+{pace * 100:.1f}%/yr) holds every year from the 2026 "
            f"projection ({proj2026:.1f}M, "
            f"{100 * proj2026 / (fy19 / 1e6):.1f}% of 2019).\n"
            f"At that pace: 80% in {milestones[80][0]}, "
            f"90% in {milestones[90][0]}, 100% in {milestones[100][0]}. "
            "If growth slows, every date slips later.",
            transform=ax.transAxes, va="top", fontsize=9,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                      alpha=0.85))
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.62))
    fig.tight_layout()
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
