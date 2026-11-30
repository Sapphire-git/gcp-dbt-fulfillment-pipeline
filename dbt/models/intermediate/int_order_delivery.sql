-- Grain: one row per order_id.
with orders as (
    select
        order_id,
        min(ordered_at) as ordered_at,
        case
            when count(promised_at) = count(*) then min(promised_at)
        end as promised_at
    from {{ ref('stg_orders') }}
    group by order_id
),

completions as (
    select orders.order_id, min(events.occurred_at) as delivered_at
    from orders
    inner join {{ ref('stg_carrier') }} as events
        on orders.order_id = events.order_id
    where events.event_type = 'order_delivered'
        and events.occurred_at >= orders.ordered_at
    group by orders.order_id
)

select
    orders.order_id,
    orders.ordered_at,
    orders.promised_at,
    completions.delivered_at,
    case
        when completions.delivered_at is null or orders.promised_at is null then null
        when completions.delivered_at <= orders.promised_at then true
        else false
    end as is_on_time
from orders
left join completions on orders.order_id = completions.order_id
