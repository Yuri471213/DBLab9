select
    ProductCategoryID     as product_category_id,
    coalesce(Name, 'N/A') as category_name
from {{ source('production', 'ProductCategory') }}
