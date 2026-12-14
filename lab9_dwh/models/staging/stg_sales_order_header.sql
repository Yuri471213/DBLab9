select
    SalesOrderID             as sales_order_id,
    CustomerID               as customer_id,
    coalesce(TerritoryID, 0) as territory_id,
    cast(OrderDate as date)  as order_date,
    coalesce(TotalDue, 0)    as total_due,
    ModifiedDate             as modified_at
from {{ source('sales', 'SalesOrderHeader') }}
