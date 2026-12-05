#!/usr/bin/env python3
"""Riders per scheduled trip: how full is each scheduled trip?

September 2026 daily boardings by day type and mode (from
data/ridership.sqlite) divided by scheduled trips per day by day type
and mode (from the current CTA GTFS static feed, same method as
service_baseline.py). A scheduled rail trip carries roughly four times
the riders of a scheduled bus trip — rail runs far fewer trips but
each one is far fuller.

CAVEAT (also printed on the chart): the GTFS feed postdates the
ridership month — the feed covers Oct 29–Dec 31, 2026 while the
ridership is September 2026 — so this assumes the schedule was stable
between September and the feed period. Scheduled trips only: actual
service delivered is not measured (needs a Bus/Train Tracker API key).

Run: python3 riders_per_trip.py  (downloads the GTFS ZIP to a temp
dir, reads data/ridership.sqlite, writes
charts/riders_per_scheduled_trip.png)
"""
import csv
import datetime
import io
import os
import sqlite3
import tempfile
import zipfile

import matplotlib.pyplot as plt
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "data", "ridership.sqlite")
OUT = os.path.join(HERE, "charts", "riders_per_scheduled_trip.png")
GTFS_URL = ("https://www.transitchicago.com/downloads/sch_data/"
            "google_transit.zip")
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday",
        "saturday", "sunday"]
TYPES = [("W", "Weekday"), ("A", "Saturday"), ("U", "Sun / holiday")]


def gtfs_trips():
    """Scheduled trips per day by mode, regular weekly pattern."""
    print(f"downloading {GTFS_URL}")
    r = requests.get(GTFS_URL, timeout=180,
                     headers={"User-Agent": "cta-ridership-dashboard"})
    r.raise_for_status()
    print(f"downloaded {len(r.content) / 1e6:.1f} MB")
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "google_transit.zip")
        with open(path, "wb") as f:
            f.write(r.content)
        z = zipfile.ZipFile(path)

        def rows(name):
            return csv.DictReader(
                io.TextIOWrapper(z.open(name), encoding="utf-8-sig"))

        routes = {row["route_id"]: row["route_type"]
                  for row in rows("routes.txt")}
        cal = {c["service_id"]: c for c in rows("calendar.txt")}
        start = min(c["start_date"] for c in cal.values())
        end = max(c["end_date"] for c in cal.values())
        trips = {d: {"bus": 0, "rail": 0} for d in DAYS}
        for t in rows("trips.txt"):
            rt = "rail" if routes[t["route_id"]] == "1" else "bus"
            c = cal[t["service_id"]]
            for d in DAYS:
                if c[d] == "1":
                    trips[d][rt] += 1
    weekday = {m: sum(trips[d][m] for d in DAYS[:5]) / 5
               for m in ("bus", "rail")}
    return ({"Weekday": weekday,
             "Saturday": trips["saturday"],
             "Sunday": trips["sunday"]}, start, end)


def sep_ridership():
    """September 2026 average daily boardings by day type and mode."""
    con = sqlite3.connect(DB)
    out = {}
    for dt, _ in TYPES:
        n, bus, rail = con.execute(
            "SELECT COUNT(*), SUM(bus), SUM(rail_boardings) FROM ridership "
            "WHERE service_date LIKE '2026-09%' AND day_type = ?",
            (dt,)).fetchone()
        out[dt] = {"days": n, "bus": bus / n, "rail": rail / n}
    con.close()
    return out


def fmt(yyyymmdd):
    return datetime.datetime.strptime(yyyymmdd, "%Y%m%d").strftime(
        "%b %d, %Y")


def main():
    trips, start, end = gtfs_trips()
    rides = sep_ridership()
    labels = [name for _, name in TYPES]
    per_trip = {"bus": [], "rail": []}
    for (dt, _), label in zip(TYPES, labels):
        key = {"Weekday": "Weekday", "Saturday": "Saturday",
               "Sun / holiday": "Sunday"}[label]
        for mode in ("bus", "rail"):
            v = rides[dt][mode] / trips[key][mode]
            per_trip[mode].append(v)
            print(f"{label} {mode}: {rides[dt][mode]:,.0f} rides/day / "
                  f"{trips[key][mode]:,.0f} trips/day = {v:.1f} riders/trip")
    print(f"Weekday rail vs bus: "
          f"{per_trip['rail'][0] / per_trip['bus'][0]:.1f}x")

    x = list(range(3))
    w = 0.35
    fig, ax = plt.subplots(figsize=(10, 5))
    b1 = ax.bar([i - w / 2 for i in x], per_trip["bus"], width=w,
                label="Bus", color="tab:blue")
    b2 = ax.bar([i + w / 2 for i in x], per_trip["rail"], width=w,
                label="Rail", color="tab:orange")
    for bars in (b1, b2):
        ax.bar_label(bars, fmt="%.0f", padding=3)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Riders per scheduled trip")
    ax.set_title("A scheduled rail trip carries ~4x the riders of a bus "
                 "trip")
    ax.text(0.01, 0.97,
            f"September 2026: weekday ~{per_trip['rail'][0]:.0f} riders "
            f"per rail trip vs ~{per_trip['bus'][0]:.0f} per bus trip",
            transform=ax.transAxes, va="top", fontsize=10,
            bbox=dict(boxstyle="round,pad=0.4", facecolor="white",
                      alpha=0.85))
    ax.legend()
    ax.set_ylim(0, max(per_trip["rail"]) * 1.25)
    fig.text(0.01, 0.01,
             f"Caveat: schedule is the GTFS feed {fmt(start)} to "
             f"{fmt(end)} (regular weekly pattern); ridership is September "
             f"2026 daily averages.\n"
             "The feed postdates the ridership month, so this assumes the "
             "schedule was stable. Scheduled trips only — actual service "
             "not measured (needs an API key).\n"
             "Day types from the ridership file (W/A/U); Labor Day counts "
             "as Sunday/holiday.",
             fontsize=7.5, va="bottom")
    fig.tight_layout(rect=[0, 0.10, 1, 1])
    fig.savefig(OUT, dpi=150)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
