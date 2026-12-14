select
    BusinessEntityID           as person_id,
    coalesce(FirstName, '')    as first_name,
    coalesce(LastName, '')     as last_name,
    coalesce(PersonType, 'N/A') as person_type
from {{ source('person', 'Person') }}
