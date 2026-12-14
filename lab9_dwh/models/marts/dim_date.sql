select distinct
    order_date,
    year(order_date)              as order_year,
    datepart(quarter, order_date) as order_quarter,
    month(order_date)             as month_num,
    datename(month, order_date)   as month_name
from {{ ref('stg_sales_order_header') }}
