-- Grain: one row per overdue order at the chosen cutoff.
with settings as (
    select {{ fulfillment_as_of() }} as as_of
)

select orders.order_id, orders.ordered_at, orders.promised_at, settings.as_of
from {{ ref('int_order_delivery') }} as orders
cross join settings
where orders.ordered_at <= settings.as_of
    and orders.promised_at < settings.as_of
    and (orders.delivered_at is null or orders.delivered_at > settings.as_of)
