-- Grain: one row per order_id and line_id.
with accepted as (
    select * from {{ source('landing', 'orders') }}
),

ranked as (
    select
        order_id,
        line_id,
        product_id,
        ordered_at,
        promised_at,
        updated_at,
        ordered_qty,
        row_number() over (
            partition by order_id, line_id
            order by updated_at desc, canonical_payload desc
        ) as version_rank
    from accepted
)

select
    order_id,
    line_id,
    product_id,
    ordered_at,
    promised_at,
    updated_at,
    ordered_qty
from ranked
where version_rank = 1
