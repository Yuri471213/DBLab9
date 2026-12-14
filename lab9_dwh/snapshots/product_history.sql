SELECT ProductID, Name, ListPrice, dbt_valid_from, dbt_valid_to
FROM dwh.products_history
WHERE ProductID = 680;