# CTA Ridership: How Far Back Is Chicago Transit, Really?

## The question

How has CTA ridership recovered since COVID, and which days and modes are driving it?

Short answer: it hasn't fully come back. Ridership in 2025 was 338 million rides — about 74% of 2019 — and the recovery is uneven. Weekends are back to roughly 80% of 2019 levels while weekdays sit near 65%, and rail is lagging bus. The numbers below come from the CTA's own daily boarding totals, 2001 to the present.

## Findings

All figures computed from the dataset in this repo (see [How to run it](#how-to-run-it)).

**The drop and the climb back**

| Year | Total rides | vs 2019 |
|------|-------------|---------|
| 2019 | 455.7M | — |
| 2020 | 197.5M | −56.6% |
| 2021 | 196.0M | −57.0% |
| 2022 | 243.5M | −46.6% |
| 2023 | 279.1M | −38.7% |
| 2024 | 309.2M | −32.2% |
| 2025 | 338.0M | −25.8% |

- The worst month was **April 2020: 8.1M rides**, about 19% of the best 2019 month (October 2019, 42.4M).
- Monthly ridership did not pass 30M again until **October 2024** — four and a half years after the drop.
- The latest 12 months in the data (Oct 2025–Sep 2026) total **345.1M rides, 75.7% of 2019**.
- Growth is still happening but slow: Jan–Sep 2026 (262.0M) is up 2.7% on the same months in 2025.

**Weekdays lag, weekends lead**

| Daily average | Weekday | Saturday | Sunday / holiday |
|---------------|---------|----------|------------------|
| 2019 | 1,468,731 | 855,270 | 633,502 |
| 2024 | 953,787 | 683,654 | 508,233 |
| 2024 as % of 2019 | 64.9% | 79.9% | 80.2% |

Weekday commuting is the weak spot — consistent with remote and hybrid work cutting the daily commute — while weekend travel has recovered noticeably faster.

**Bus recovered faster than rail**

| Year | Bus share | Rail share |
|------|-----------|------------|
| 2019 | 52.1% | 47.9% |
| 2020 | 61.5% | 38.5% |
| 2023 | 57.9% | 42.1% |
| 2024 | 58.8% | 41.2% |
| 2025 | 59.1% | 40.9% |

Rail fell further in 2020 and has closed the gap more slowly. Bus now carries about 59% of rides, up from 52% before COVID.

**Volatility: the system is getting more predictable**

| Year | CV, all days | CV, weekdays only |
|------|--------------|-------------------|
| 2019 | 29.8% | 11.5% |
| 2020 | 71.2% | 67.2% |
| 2022 | 27.4% | 14.8% |
| 2025 | 23.6% | 11.7% |
| 2026* | 21.9% | 10.4% |

Daily ridership is less jumpy than before COVID, not more. The coefficient of variation (standard deviation divided by the mean — the fair comparison, since the mean level halved) fell from 29.8% in 2019 to 21.9% in January–September 2026, the lowest in the 26-year series. The 2020 spike (71.2%) is the collapse itself. Part of the decline is mechanical — weekends recovered faster than weekdays, narrowing the weekday/weekend gap that drives day-to-day variance — but the weekday-only series, which controls for that mix, tells the same story: 11.5% in 2019, the pre-COVID peak, down to 10.4% in 2026.

\* 2026 covers January–September only.

![Ridership volatility by year](charts/volatility_by_year.png)

**Service cuts hit rail harder**

| Month | Rail delivered | Bus delivered |
|-------|---------------|---------------|
| Jun 2022 | 70.4% | 80.1% |
| Sep 2022 | 75.3% | 83.1% |
| Dec 2022 | 75.4% | 83.4% |
| Jan 2023 | 80.6% | 92.7% |
| May 2023 | 89.4% | 93.6% |
| **Mean** | **79.0%** | **87.3%** |

CTA's own monthly scorecards report the share of scheduled service actually delivered: across June 2022–May 2023 rail averaged 79.0% and bus 87.3%, a gap of 8.3 points. In the worst month, June 2022, only 70.4% of scheduled rail service ran — about 1 in 4 trains never showed — against 80.1% of buses. Rail ridership sat at roughly half of 2019 levels in those same months while bus ran at about 60–67%, so the service shortfall lines up with the ridership lag: the mode that lost the most service also lost the most riders. Both series improved into 2023, but part of that improvement is the denominator shrinking — CTA optimized rail schedules in October 2022 and cut bus schedules in January 2023 to match staffing, so fewer scheduled trips made the percentage look better without more trips running.

This is CTA's self-reported delivery rate, not an independent trip-level audit: bus is actual trips divided by scheduled trips, rail is trains passing through track circuits divided by scheduled service. A trip-level scheduled-vs-actual comparison from the GTFS-Realtime feeds still needs the free Bus Tracker and Train Tracker API keys (see docs/service_delivery.md).

![Share of scheduled service delivered](charts/service_delivery.png)

**The longer view matters too**

Ridership was already falling before COVID. The all-time peak in this data is **2012 at 545.6M rides**; 2019 was already about 16% below that. So the COVID drop hit a system in long-term decline, and "back to 2019" would still be well below the peak.

![Total rides per year](charts/yearly_total_rides.png)

![Monthly rides, 2019 to present](charts/monthly_rides_2019_present.png)

![Bus vs rail share](charts/bus_vs_rail_share.png)

**Recovery by month, weekday, and holiday**

- Summer months recover best: August 2025 hit 78.4% of 2019, and September 2026 is the strongest month yet at 79.9%. February is the weakest (68.8% in 2025).
- Monday is the weakest weekday every year (68.8% of 2019 in 2025 vs 73.0% for Thursday), but the Monday–Thursday gap narrowed from 5.5 points in 2023 to 4.2 in 2025.
- Fixed-date holidays are the quietest days: Christmas Day averages 214,311 rides — about a third of a normal Sunday — followed by New Year's Day (368,054), July 4 (512,006), and New Year's Eve (569,401).

![Monthly recovery](charts/monthly_recovery.png)

![Weekday recovery trend](charts/weekday_recovery_trend.png)

![Holiday effect](charts/holiday_effect.png)

## The data

- **Source:** Chicago Data Portal, [CTA – Ridership – Daily Boarding Totals](https://data.cityofchicago.org/resource/6iiy-9s97.json) (Socrata API, no key needed).
- **Coverage:** daily systemwide boardings, 2001-01-01 to 2026-09-30 (9,404 days).
- **Columns:** `service_date`, `day_type` (W = Weekday, A = Saturday, U = Sunday/Holiday), `bus`, `rail_boardings`, `total_rides`.
- **What it counts:** boardings, not linked trips — a rider who transfers bus-to-rail counts twice. That is how CTA reports it, so year-to-year comparisons are consistent.

**Caveats**

- The data lags: as of late November 2026, the latest date published is 2026-09-30, so 2026 figures are January–September only.
- `day_type = U` mixes Sundays and holidays, so Sunday averages include holiday dips.
- 2020 is a leap year (366 days), which slightly flatters its yearly total.

## How to run it

```bash
python3 fetch_ridership.py   # pulls the data into data/ridership.sqlite
python3 analysis.py          # prints the headline stats, saves charts to charts/
```

`fetch_ridership.py` is incremental: the first run loads the full history, later runs only fetch dates newer than what is already in the database. The SQLite file is not committed to the repo — the fetch script rebuilds it. A one-year sample (`data/sample_2024.csv`) is included so the repo is explorable without running the fetch.

## Pipeline

```
Chicago Data Portal API  →  fetch_ridership.py  →  SQLite (data/ridership.sqlite)
                                                        ↓
                                                  analysis.py
                                                        ↓
                                   printed stats + PNG charts (charts/)
```

Python 3, standard library plus `requests` and `matplotlib` (see `requirements.txt`).

## The same data as a dbt project

The `dbt/` folder rebuilds the same analysis the analytics-engineering way: SQL models (staging → intermediate → marts), tests, and docs, running locally on DuckDB against the same SQLite file — no cloud account needed. It has 11 models and 46 tests, including a `weekday_recovery` mart showing Monday as the weakest recovery (~69% of 2019) and Thursday the strongest (~75%), a `daytype_recovery_by_year` mart showing weekends recovered first (2026 Sundays/holidays 96.8% of 2019 vs weekdays 73.0%), an `annual_mode_totals` mart showing bus share rising from 52.1% in 2019 to 59.1% in 2025, and a `yearly_volatility` mart showing daily rides getting less jumpy (CV 29.8% in 2019 to 21.9% in Jan–Sep 2026). See [dbt/README.md](dbt/README.md). `dbt build` passes 57/57.

## What's next

- Run the trip-level scheduled-vs-actual audit from the GTFS-Realtime feeds once the free Bus Tracker and Train Tracker API keys are in hand — the monthly scorecard series shows rail delivery lagging bus, but a trip-level audit would pin down which lines and times of day lose the most service.
- Track the 2026 pace against 2019 and 2025 as the year closes.
