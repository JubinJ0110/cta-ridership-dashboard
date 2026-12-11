#!/usr/bin/env python3
"""Ridership volatility by year: how jumpy is daily ridership?

For each year, the standard deviation and coefficient of variation (CV =
std dev / mean) of daily total_rides — all days, and weekdays only. CV is
the fair comparison across years because the mean level fell by half after
COVID: a raw std dev would look calmer just because fewer people ride.
Population std dev (every day in the year is in the data, not a sample).

The weekday-only series controls for the day-type mix: the all-days CV is
mostly the weekday/weekend gap, so a narrowing weekday/weekend gap
shrinks it even if individual days are no calmer.

Caveat: 2026 covers Jan–Sep only (273 days), so its CV is a partial-year
figure and the seasonal mix differs from full years.

Run: python3 volatility.py  (reads data/ridership.sqlite, writes
charts/volatility_by_year.png, then runs `dbt build` so the new
yearly_volatility mart is validated in the same run)
"""
import os
import statistics
import subprocess
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "data", "ridership.sqlite")
OUT = os.path.join(HERE, "charts", "volatility_by_year.png")


def main():
    import sqlite3

    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT service_date, day_type, total_rides FROM ridership"
    ).fetchall()
    con.close()

    by_year = defaultdict(list)
    by_year_wd = defaultdict(list)
    for d, dt, t in rows:
        by_year[d[:4]].append(t)
        if dt == "W":
            by_year_wd[d[:4]].append(t)

    years = sorted(by_year)
    print(f"{'yr':>4} {'n':>3} {'mean':>9} {'std':>8} {'CV%':>6} | "
          f"{'W mean':>9} {'W std':>8} {'W CV%':>6}")
    cv_all, cv_wd = {}, {}
    for y in years:
        v, w = by_year[y], by_year_wd[y]
        m, s = statistics.mean(v), statistics.pstdev(v)
        mw, sw = statistics.mean(w), statistics.pstdev(w)
        cv_all[y], cv_wd[y] = 100 * s / m, 100 * sw / mw
        print(f"{y:>4} {len(v):>3} {m:>9,.0f} {s:>8,.0f} "
              f"{cv_all[y]:>6.1f} | {mw:>9,.0f} {sw:>8,.0f} "
              f"{cv_wd[y]:>6.1f}")

    print(f"All-days CV: 2019 {cv_all['2019']:.1f}% -> "
          f"2026 {cv_all['2026']:.1f}% (lowest in series); "
          f"2020 spike {cv_all['2020']:.1f}%")
    print(f"Weekday-only CV: 2019 {cv_wd['2019']:.1f}% (pre-COVID peak) "
          f"-> 2026 {cv_wd['2026']:.1f}%")

    xs = [int(y) for y in years]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5))
    ax1.plot(xs, [cv_all[y] for y in years], marker="o", markersize=3,
             color="tab:blue")
    ax1.set_title("All days: CV of daily rides")
    ax1.set_ylabel("Coefficient of variation (%)")
    ax1.set_xlabel("Year")
    ax1.grid(alpha=0.3)
    ax1.annotate(f"2020: {cv_all['2020']:.1f}%\n(the collapse)",
                 xy=(2020, cv_all["2020"]), xytext=(2007, 62),
                 fontsize=10, fontweight="bold", color="tab:red",
                 arrowprops=dict(arrowstyle="->", color="tab:red"))
    ax1.annotate(f"2026: {cv_all['2026']:.1f}%\nlowest in series",
                 xy=(2026, cv_all["2026"]), xytext=(2022.6, 28),
                 fontsize=10, color="tab:blue",
                 arrowprops=dict(arrowstyle="->", color="tab:blue"))
    ax2.plot(xs, [cv_wd[y] for y in years], marker="o", markersize=3,
             color="tab:green")
    ax2.set_title("Weekdays only: CV of daily rides")
    ax2.set_ylabel("Coefficient of variation (%)")
    ax2.set_xlabel("Year")
    ax2.grid(alpha=0.3)
    ax2.annotate(f"2020: {cv_wd['2020']:.1f}%",
                 xy=(2020, cv_wd["2020"]), xytext=(2007, 58),
                 fontsize=10, fontweight="bold", color="tab:red",
                 arrowprops=dict(arrowstyle="->", color="tab:red"))
    ax2.annotate(f"2019: {cv_wd['2019']:.1f}% (pre-COVID peak)\n"
                 f"2026: {cv_wd['2026']:.1f}%",
                 xy=(2019, cv_wd["2019"]), xytext=(2010.5, 30),
                 fontsize=10, color="tab:green",
                 arrowprops=dict(arrowstyle="->", color="tab:green"))
    fig.suptitle("Ridership volatility by year — daily rides are getting "
                 "less jumpy, not more\n2026 is Jan–Sep only",
                 fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")

    # Validate the yearly_volatility mart in the same run (same env
    # handling as dbt_build.py: DuckDB cannot parse credentialed proxies).
    env = {k: v for k, v in os.environ.items()
           if k not in ("http_proxy", "https_proxy", "HTTP_PROXY",
                        "HTTPS_PROXY")}
    dbt = os.path.join(HERE, "dbt", ".venv", "bin", "dbt")
    r = subprocess.run([dbt, "build", "--profiles-dir", "."],
                       cwd=os.path.join(HERE, "dbt"), env=env)
    if r.returncode != 0:
        print("dbt build FAILED")
        return r.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
