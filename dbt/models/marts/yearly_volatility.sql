with yearly as (
    select
        year,
        count(*) as days,
        avg(total_rides) as mean_daily_rides,
        stddev_pop(total_rides) as stddev_daily_rides,
        avg(case when day_type = 'W' then total_rides end)
            as weekday_mean_daily_rides,
        stddev_pop(case when day_type = 'W' then total_rides end)
            as weekday_stddev_daily_rides
    from {{ ref('int_daily_totals') }}
    group by 1
)
select
    year,
    days,
    round(mean_daily_rides, 0) as mean_daily_rides,
    round(stddev_daily_rides, 0) as stddev_daily_rides,
    round(100.0 * stddev_daily_rides / nullif(mean_daily_rides, 0), 1)
        as cv_pct,
    round(weekday_mean_daily_rides, 0) as weekday_mean_daily_rides,
    round(weekday_stddev_daily_rides, 0) as weekday_stddev_daily_rides,
    round(100.0 * weekday_stddev_daily_rides
        / nullif(weekday_mean_daily_rides, 0), 1) as weekday_cv_pct
from yearly
order by year
