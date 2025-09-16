{{ config(materialized='table', schema='analytics') }}

with src as(
    Select
        try_cast(customer_id as INT) as customer_id,
        balance_currency,
        ROUND(TRY_CAST(balance_value AS DOUBLE), 2) AS balance_value,
        try_cast(num_of_products as INT) as num_of_products,
        has_cr_card,
        tenure,
        is_active_member,
        exited
    from {{ref('clean_account')}}
)
Select *
from src
where has_cr_card in ('yes','no') and is_active_member in ('yes','no') and exited in (1,0)
    
