#!/usr/bin/env python3
"""Monthly bus-vs-rail mode share: is rail's lag seasonal?

Bus share of boardings for every calendar month (sum(bus) /
sum(total_rides) within the month), 2001-01 to 2026-09, plus the
seasonal shape: average monthly bus share by calendar month for
2015-2019 (pre-COVID) vs 2023-2026 (post-COVID). The seasonal
averages weight each month-year equally (average of monthly shares,
not pooled boardings), so they describe a typical February, a
typical August, and so on.

Boardings, not linked trips: a bus-to-rail transfer counts once in
each mode, so this is share of boardings, not share of riders or
trips, and it shows where the mix moved, not why.

Caveat: 2026 covers Jan-Sep only, so Oct/Nov/Dec in the 2023-2026
window average three years, the other months four.

Run: python3 monthly_mode_share.py  (reads data/ridership.sqlite,
writes charts/monthly_mode_share.png, then runs `dbt build` so the
new monthly_mode_share mart is validated in the same run)
"""
import os
import subprocess
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "data", "ridership.sqlite")
OUT = os.path.join(HERE, "charts", "monthly_mode_share.png")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def seasonal(monthly, years):
    by_cal = defaultdict(list)
    for ym, share in monthly.items():
        if int(ym[:4]) in years:
            by_cal[int(ym[5:7])].append(share)
    return {m: sum(v) / len(v) for m, v in by_cal.items()}


def main():
    import sqlite3

    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT substr(service_date, 1, 7), sum(bus), sum(total_rides) "
        "FROM ridership GROUP BY 1 ORDER BY 1"
    ).fetchall()
    annual = con.execute(
        "SELECT substr(service_date, 1, 4), sum(bus), sum(total_rides) "
        "FROM ridership GROUP BY 1 ORDER BY 1"
    ).fetchall()
    con.close()

    monthly = {ym: 100.0 * b / t for ym, b, t in rows}
    annual_share = {y: 100.0 * b / t for y, b, t in annual}
    print(f"{len(monthly)} months, {rows[0][0]} to {rows[-1][0]}")
    print(f"Annual bus share anchors: 2019 {annual_share['2019']:.1f}%, "
          f"2025 {annual_share['2025']:.1f}%, "
          f"2026 Jan-Sep {annual_share['2026']:.1f}% "
          f"(2001 {annual_share['2001']:.1f}%, "
          f"2010 {annual_share['2010']:.1f}%)")
    peak = max(monthly, key=monthly.get)
    trough = min(monthly, key=monthly.get)
    print(f"Highest month: {peak} {monthly[peak]:.1f}%; "
          f"lowest month: {trough} {monthly[trough]:.1f}%")
    print(f"2020 break: Feb {monthly['2020-02']:.1f}% -> "
          f"Mar {monthly['2020-03']:.1f}% -> "
          f"Apr {monthly['2020-04']:.1f}% -> "
          f"May {monthly['2020-05']:.1f}%")

    pre = seasonal(monthly, range(2015, 2020))
    post = seasonal(monthly, range(2023, 2027))
    print(f"\n{'mo':>4} {'2015-19':>8} {'2023-26':>8} {'gain':>6}")
    for m in range(1, 13):
        print(f"{MONTHS[m - 1]:>4} {pre[m]:>7.1f}% {post[m]:>7.1f}% "
              f"{post[m] - pre[m]:>+5.1f}")
    pre_avg = sum(pre.values()) / 12
    post_avg = sum(post.values()) / 12
    print(f"avg  {pre_avg:>7.1f}% {post_avg:>7.1f}% "
          f"{post_avg - pre_avg:>+5.1f}")
    print(f"Seasonal spread (max-min month): pre "
          f"{max(pre.values()) - min(pre.values()):.1f} pts, post "
          f"{max(post.values()) - min(post.values()):.1f} pts")
    for label, ms in [("Winter DJF", [12, 1, 2]),
                      ("Summer JJA", [6, 7, 8])]:
        print(f"{label}: pre {sum(pre[m] for m in ms) / 3:.1f}% -> "
              f"post {sum(post[m] for m in ms) / 3:.1f}% "
              f"({sum(post[m] - pre[m] for m in ms) / 3:+.1f})")

    xs = [int(ym[:4]) + (int(ym[5:7]) - 1) / 12 for ym in sorted(monthly)]
    ys = [monthly[ym] for ym in sorted(monthly)]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5))
    ax1.plot(xs, ys, color="tab:blue", linewidth=1.2)
    ax1.set_title("Monthly bus share of boardings, 2001-2026")
    ax1.set_ylabel("Bus share (%)")
    ax1.set_xlabel("Year")
    ax1.grid(alpha=0.3)
    ax1.annotate(f"May 2020: {monthly['2020-05']:.1f}%\n"
                 f"(rail collapsed hardest)",
                 xy=(2020 + 4 / 12, monthly["2020-05"]),
                 xytext=(2008.5, 71),
                 fontsize=10, fontweight="bold", color="tab:red",
                 arrowprops=dict(arrowstyle="->", color="tab:red"))
    ax1.annotate(f"2019: {annual_share['2019']:.1f}%",
                 xy=(2019.5, annual_share["2019"]), xytext=(2011.5, 49.0),
                 fontsize=10, color="tab:blue",
                 arrowprops=dict(arrowstyle="->", color="tab:blue"))
    ax1.annotate(f"2025: {annual_share['2025']:.1f}%",
                 xy=(2025.5, annual_share["2025"]), xytext=(2021.8, 63),
                 fontsize=10, color="tab:blue",
                 arrowprops=dict(arrowstyle="->", color="tab:blue"))
    cal = list(range(1, 13))
    ax2.plot(cal, [pre[m] for m in cal], marker="o", markersize=4,
             color="tab:gray", label="2015-2019")
    ax2.plot(cal, [post[m] for m in cal], marker="o", markersize=4,
             color="tab:blue", label="2023-2026")
    ax2.set_title("Average bus share by calendar month")
    ax2.set_ylabel("Bus share (%)")
    ax2.set_xticks(cal)
    ax2.set_xticklabels(MONTHS, rotation=45)
    ax2.grid(alpha=0.3)
    ax2.legend()
    ax2.annotate(f"Feb {pre[2]:.1f}% -> {post[2]:.1f}% "
                 f"({post[2] - pre[2]:+.1f}, biggest gain)",
                 xy=(2, post[2]), xytext=(2.6, 60.6),
                 fontsize=10, color="tab:blue",
                 arrowprops=dict(arrowstyle="->", color="tab:blue"))
    ax2.annotate(f"Sep {pre[9]:.1f}% -> {post[9]:.1f}% "
                 f"({post[9] - pre[9]:+.1f}, smallest gain)",
                 xy=(9, post[9]), xytext=(6.2, 54.6),
                 fontsize=10, color="tab:blue",
                 arrowprops=dict(arrowstyle="->", color="tab:blue"))
    fig.suptitle("Bus share is seasonal, and rail lost the most "
                 "share in winter\n2023-2026 Oct-Dec average three "
                 "years (2026 is Jan-Sep)", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")

    # Validate the monthly_mode_share mart in the same run (same env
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
