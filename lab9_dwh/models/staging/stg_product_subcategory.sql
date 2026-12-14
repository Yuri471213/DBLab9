select
    ProductSubcategoryID  as product_subcategory_id,
    ProductCategoryID     as product_category_id,
    coalesce(Name, 'N/A') as subcategory_name
from {{ source('production', 'ProductSubcategory') }}
