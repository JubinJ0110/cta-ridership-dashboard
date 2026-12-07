with yearly as (
    select
        year,
        day_type,
        count(*) as days,
        avg(total_rides) as avg_daily_rides
    from {{ ref('int_daily_totals') }}
    group by 1, 2
),
baseline as (
    select
        day_type,
        avg_daily_rides as avg_daily_rides_2019
    from yearly
    where year = 2019
)
select
    cast(y.year as varchar) || '-' || y.day_type as year_day_type,
    y.year,
    y.day_type,
    y.days,
    y.avg_daily_rides,
    y.avg_daily_rides * 100.0
        / nullif(b.avg_daily_rides_2019, 0) as pct_of_2019
from yearly y
join baseline b
    on y.day_type = b.day_type
order by y.year, y.day_type
