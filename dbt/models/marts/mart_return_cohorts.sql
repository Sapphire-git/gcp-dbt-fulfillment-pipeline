-- Grain: one row per UTC order date and product at the chosen cutoff.
with settings as (
    select {{ fulfillment_as_of() }} as as_of
),

mature_lines as (
    select
        orders.order_id,
        orders.line_id,
        orders.product_id,
        orders.ordered_at,
        orders.ordered_qty,
        timestamp_add(orders.ordered_at, interval 30 day) as window_end,
        settings.as_of
    from {{ ref('stg_orders') }} as orders
    cross join settings
    where timestamp_add(orders.ordered_at, interval 30 day) <= settings.as_of
),

line_totals as (
    select
        lines.order_id,
        lines.line_id,
        lines.product_id,
        lines.ordered_at,
        lines.ordered_qty,
        lines.as_of,
        coalesce(sum(returns.returned_qty), 0) as returned_qty
    from mature_lines as lines
    left join {{ ref('stg_returns') }} as returns
        on lines.order_id = returns.order_id
        and lines.line_id = returns.line_id
        and returns.received_at >= lines.ordered_at
        and returns.received_at <= lines.window_end
    group by lines.order_id, lines.line_id, lines.product_id,
        lines.ordered_at, lines.ordered_qty, lines.as_of
)

select
    date(ordered_at) as cohort_date,
    product_id,
    as_of,
    sum(ordered_qty) as ordered_units,
    sum(returned_qty) as returned_units,
    1.0 * sum(returned_qty) / nullif(sum(ordered_qty), 0) as unit_return_rate
from line_totals
group by date(ordered_at), product_id, as_of
