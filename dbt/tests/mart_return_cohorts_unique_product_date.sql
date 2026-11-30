select cohort_date, product_id
from {{ ref('mart_return_cohorts') }}
group by cohort_date, product_id
having count(*) > 1
