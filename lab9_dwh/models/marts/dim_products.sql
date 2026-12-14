select
    p.product_id,
    p.product_name,
    p.product_number,
    p.color,
    p.list_price,
    coalesce(s.subcategory_name, 'N/A') as subcategory_name,
    coalesce(c.category_name, 'N/A')    as category_name
from {{ ref('stg_product') }} as p
left join {{ ref('stg_product_subcategory') }} as s
  on p.product_subcategory_id = s.product_subcategory_id
left join {{ ref('stg_product_category') }} as c
  on s.product_category_id = c.product_category_id
