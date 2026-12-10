with yearly as (
    select
        year,
        sum(bus) as bus,
        sum(rail_boardings) as rail,
        sum(total_rides) as total_rides
    from {{ ref('int_daily_totals') }}
    group by 1
),
baseline as (
    select total_rides as total_2019
    from yearly
    where year = 2019
)
select
    y.year,
    y.bus,
    y.rail,
    y.total_rides,
    round(100.0 * y.bus / nullif(y.total_rides, 0), 1) as bus_share_pct,
    round(100.0 * y.total_rides / nullif(b.total_2019, 0), 1)
        as pct_of_2019
from yearly y
cross join baseline b
order by y.year
