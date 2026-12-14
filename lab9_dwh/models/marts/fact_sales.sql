{{ config(
    materialized='incremental',
    unique_key='sales_order_detail_id'
) }}

select
    d.sales_order_detail_id,
    d.sales_order_id,
    d.product_id,
    h.customer_id,
    h.territory_id,
    h.order_date,
    d.order_qty,
    d.unit_price,
    d.line_total,
    d.modified_at
from {{ ref('stg_sales_order_detail') }} as d
join {{ ref('stg_sales_order_header') }} as h
  on h.sales_order_id = d.sales_order_id
{% if is_incremental() %}
where d.modified_at > (select max(modified_at) from {{ this }})
{% endif %}