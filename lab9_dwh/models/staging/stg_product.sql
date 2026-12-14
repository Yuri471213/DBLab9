select
    ProductID                        as product_id,
    coalesce(Name, 'N/A')            as product_name,
    coalesce(ProductNumber, 'N/A')   as product_number,
    coalesce(Color, 'N/A')           as color,
    coalesce(ListPrice, 0)           as list_price,
    ProductSubcategoryID             as product_subcategory_id,
    ModifiedDate                     as modified_at
from {{ source('production', 'Product') }}
