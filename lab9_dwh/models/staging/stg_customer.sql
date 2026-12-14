select
    CustomerID                       as customer_id,
    PersonID                         as person_id,
    StoreID                          as store_id,
    coalesce(TerritoryID, 0)         as territory_id,
    coalesce(AccountNumber, 'N/A')   as account_number
from {{ source('sales', 'Customer') }}
