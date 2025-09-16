{{ config(materialized='table', schema='analytics') }}

WITH c AS (SELECT * FROM {{ ref('stg_clean_customer') }}),
     a AS (SELECT * FROM {{ ref('stg_clean_account') }})

Select
    a.customer_id,
    a.num_of_products,
    a.has_cr_card,
    a.tenure,
    a.is_active_member,
    a.exited,
    a.balance_currency,
    a.balance_value,
    c.surname,
    c.estimated_salary_currency, 
    c.estimated_salary_value,  
    c.credit_score, 
    c.geography,
    c.gender,  
    c.age,
    c.tenure
from a
inner join c using(customer_id)
