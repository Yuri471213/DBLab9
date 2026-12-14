select
    TerritoryID                         as territory_id,
    coalesce(Name, 'N/A')               as territory_name,
    coalesce(CountryRegionCode, 'N/A')  as country_region_code,
    coalesce([Group], 'N/A')            as territory_group
from {{ source('sales', 'SalesTerritory') }}
