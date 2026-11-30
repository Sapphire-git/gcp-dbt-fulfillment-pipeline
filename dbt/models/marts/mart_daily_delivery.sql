-- Grain: one row per UTC delivery date.
with delivered as (
    select
        date(delivered_at) as delivery_date,
        is_on_time,
        timestamp_diff(delivered_at, ordered_at, second) as lead_time_seconds
    from {{ ref('int_order_delivery') }}
    where delivered_at is not null
)

select
    delivery_date,
    count(*) as delivered_orders,
    count(is_on_time) as promised_delivered_orders,
    sum(case when is_on_time then 1 else 0 end) as on_time_orders,
    1.0 * sum(case when is_on_time then 1 else 0 end)
        / nullif(count(is_on_time), 0) as on_time_delivery_rate,
    avg(lead_time_seconds) as average_delivery_lead_time_seconds
from delivered
group by delivery_date
