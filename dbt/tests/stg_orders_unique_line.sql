select order_id, line_id
from {{ ref('stg_orders') }}
group by order_id, line_id
having count(*) > 1
