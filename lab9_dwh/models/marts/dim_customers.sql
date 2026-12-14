select
    c.customer_id,
    c.account_number,
    coalesce(
        nullif(ltrim(rtrim(p.first_name + ' ' + p.last_name)), ''),
        'Store #' + cast(c.store_id as varchar(20)),
        'N/A'
    ) as full_name,
    c.territory_id,
    coalesce(p.person_type, 'N/A') as person_type
from {{ ref('stg_customer') }} as c
left join {{ ref('stg_person') }} as p
  on c.person_id = p.person_id
