-- Grain: one row per event_id.
with accepted as (
    select * from {{ source('landing', 'carrier') }}
),

ranked as (
    select
        event_id,
        order_id,
        shipment_id,
        event_type,
        occurred_at,
        ingested_at,
        row_number() over (
            partition by event_id
            order by ingested_at desc, canonical_payload desc
        ) as version_rank
    from accepted
)

select
    event_id,
    order_id,
    shipment_id,
    event_type,
    occurred_at,
    ingested_at
from ranked
where version_rank = 1
