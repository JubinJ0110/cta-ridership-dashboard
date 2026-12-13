with monthly as (
    select
        date_trunc('month', service_date) as month,
        sum(bus) as bus,
        sum(rail_boardings) as rail,
        sum(total_rides) as total_rides
    from {{ ref('int_daily_totals') }}
    group by 1
)
select
    month,
    bus,
    rail,
    total_rides,
    round(100.0 * bus / nullif(total_rides, 0), 1) as bus_share_pct,
    round(100.0 * rail / nullif(total_rides, 0), 1) as rail_share_pct
from monthly
order by month
