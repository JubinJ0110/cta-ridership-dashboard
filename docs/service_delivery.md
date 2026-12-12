# Service delivery — scheduled vs actual, from CTA's own scorecards

## What item 29 is

The first real scheduled-vs-actual comparison in this repo: CTA's own
monthly "Meeting the Moment" scorecards report the share of scheduled
service actually delivered, bus vs rail, for Jun 2022–May 2023. It is
not an independent trip-level audit (that still needs API keys, below) —
it is the agency's self-reported delivery rate — but it is a genuine
actuals series, not a proxy, and it directly tests whether service cuts
explain part of the rail lag.

## The numbers

| Month | Rail delivered | Bus delivered | Big gaps (bus) |
|-------|---------------|---------------|----------------|
| 2022-06 | 70.4% | 80.1% | 13.3% |
| 2022-07 | 71.8% | 80.4% | 13.4% |
| 2022-08 | 71.8% | 81.8% | 13.7% |
| 2022-09 | 75.3% | 83.1% | 12.9% |
| 2022-10 | 77.2% | 84.2% | 11.7% |
| 2022-11 | 79.5% | 85.0% | 11.3% |
| 2022-12 | 75.4% | 83.4% | 12.3% |
| 2023-01 | 80.6% | 92.7% | 7.5% |
| 2023-02 | 82.6% | 94.1% | 6.1% |
| 2023-03 | 84.8% | 94.9% | 5.6% |
| 2023-04 | 89.7% | 94.5% | 6.6% |
| 2023-05 | 89.4% | 93.6% | 7.2% |
| **Mean** | **79.0%** | **87.3%** | — |

Rail averaged 79.0% delivered vs bus 87.3% — an 8.3-point gap. Worst
month for rail was June 2022 at 70.4%: about 1 in 4 scheduled trains
never ran, against 1 in 5 buses. In the same months rail ridership sat
at 48–53% of 2019 while bus ran at 58–67% of 2019, so the service
shortfall lines up with the ridership lag — the mode that lost the most
service also lost the most riders. That is a correlation, not proof of
causation: remote work also cut rail commuting. But the shortfall is a
real, measured contributor, not a guess.

## Source and method

Source: CTA "Meeting the Moment" monthly scorecard PDFs, linked from
https://www.transitchicago.com/meetingthemoment/ :

- `Meeting_the_Moment_September2022.pdf` (covers Jun–Aug 2022)
- `Meeting_the_Moment_October2022.pdf` (Jul–Sep 2022)
- `Meeting_the_Moment_November2022.pdf` (Aug–Oct 2022)
- `Dec_scorecard.pdf` (Sep–Nov 2022)
- `Meeting_the_Moment_January_2023.pdf` (Oct–Dec 2022)
- `Meeting_the_Moment_February_2023.pdf` (Nov 2022–Jan 2023)
- `Meeting_the_Moment_March_2023.pdf` (Dec 2022–Feb 2023)
- `Meeting_the_Moment_April_2023.pdf` (Jan–Mar 2023)
- `Meeting_the_Moment_May_2023.pdf` (Feb–Apr 2023)
- `Meeting_the_Moment_June_2023.pdf` (Mar–May 2023)

Each scorecard prints a rolling 3-month table. Where a month repeats
across scorecards with a different value, the **latest published value**
is used. Revisions found: Jul 2022 bus 79.9% → 80.4%; Aug 2022 bus
81.3% → 81.8%; Oct 2022 big gaps 11.8% → 11.7%; Dec 2022 big gaps
12.9% → 12.3%; Jan 2023 big gaps 7.8% → 7.5%; Feb 2023 big gaps
6.5% → 6.1%. The delivery percentages themselves were consistent
across scorecards except for the two bus revisions above. The series is
stored as `data/service_delivery.csv` in this repo.

## Definitions (CTA's, not ours)

- **Service delivered, bus:** number of actual trips divided by number
  of scheduled trips.
- **Service delivered, rail:** number of trains passing through rail
  circuits at measured locations divided by scheduled service. The two
  modes are measured differently, so the gap is approximate, not exact.
- **Big gaps, bus:** share of gaps between buses greater than 15 minutes
  AND double the scheduled interval.

## Read the improvement carefully

Both series improve across the window (rail 70.4% → 89.4%, bus 80.1%
→ 93.6%), but part of that is the denominator shrinking, not more trips
running:

- **Oct 2022:** rail schedules optimized (fall schedule from Oct 23,
  2022) to match staffing; the scorecards compare delivery before and
  after optimization.
- **Jan 2023:** bus schedules cut along 52 routes (nearly half) to match
  the available workforce. Bus delivery jumps 83.4% → 92.7% in that
  month — mostly the smaller denominator.
- **Dec 2022 dip:** rail 79.5% → 75.4% and bus 85.0% → 83.4%, a winter
  staffing dip before the January bus optimization.

The series ends May 2023: CTA stopped publishing these monthly PDF
scorecards after June 2023 (the interactive Performance Management
Dashboard replaced them).

## What is still gated

- **Trip-level GTFS-Realtime audit:** polling Vehicle Positions / Trip
  Updates, matching each active trip to its scheduled trip, and reporting
  % of scheduled trips operated and on-time, by line and day type. That
  needs the free Bus Tracker and Train Tracker API keys (see
  `docs/service_baseline.md`), which Jubin has not provided. Nothing
  here claims that audit.
- **Scheduled service by year:** a GTFS-static time series is not
  publicly archivable — the current ZIP only covers the current schedule
  window, and Transitland's feed-version archive requires a plan/account
  to download historical versions. The scorecard series above is the
  available substitute for the 2022–2023 window.

## Keyless actuals that do exist (for a future item)

- **UChicago Mansueto Institute CTA StopWatch**
  (github.com/mansueto-institute/cta-stop-watch): actual bus vehicle
  locations scraped every 5 minutes from the Bus Tracker API, Jun 2022–
  Jul 2024, as public full-day CSVs
  (`https://d2v7z51jmtm0iq.cloudfront.net/cta-stop-watch/full_day_data/YYYY-MM-DD.csv`,
  no key needed; ~31 MB per day, ~165k location rows). A future item
  could count actual bus trips operated per day from these files — but a
  scheduled-vs-actual comparison still needs the historical GTFS
  schedule for those dates, which is the gated part above.
