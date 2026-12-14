with fact as (
    select count(*) as cnt, sum(line_total) as total_amount
    from {{ ref('fact_sales') }}
),
src as (
    select count(*) as cnt, sum(LineTotal) as total_amount
    from {{ source('sales', 'SalesOrderDetail') }}
)
select
    fact.cnt          as fact_cnt,
    src.cnt           as src_cnt,
    fact.total_amount as fact_total,
    src.total_amount  as src_total
from fact
cross join src
where fact.cnt <> src.cnt
   or abs(fact.total_amount - src.total_amount) > 0.01
