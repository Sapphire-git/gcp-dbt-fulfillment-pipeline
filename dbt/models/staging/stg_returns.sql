-- Grain: one row per return_id.
with accepted as (
    select * from {{ source('landing', 'returns') }}
),

ranked as (
    select
        return_id,
        order_id,
        line_id,
        received_at,
        updated_at,
        returned_qty,
        row_number() over (
            partition by return_id
            order by updated_at desc, canonical_payload desc
        ) as version_rank
    from accepted
)

select
    return_id,
    order_id,
    line_id,
    received_at,
    updated_at,
    returned_qty
from ranked
where version_rank = 1
