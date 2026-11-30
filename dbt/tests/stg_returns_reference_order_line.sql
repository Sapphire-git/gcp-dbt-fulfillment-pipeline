select returns.return_id
from {{ ref('stg_returns') }} as returns
left join {{ ref('stg_orders') }} as orders
    on returns.order_id = orders.order_id and returns.line_id = orders.line_id
where orders.order_id is null
