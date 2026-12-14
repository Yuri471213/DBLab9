select
    SalesOrderDetailID     as sales_order_detail_id,
    SalesOrderID           as sales_order_id,
    ProductID              as product_id,
    OrderQty               as order_qty,
    coalesce(UnitPrice, 0) as unit_price,
    coalesce(LineTotal, 0) as line_total,
    ModifiedDate           as modified_at
from {{ source('sales', 'SalesOrderDetail') }}
