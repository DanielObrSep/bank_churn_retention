{{ config(materialized='table', schema='analytics') }}


Select
    try_cast(customer_id as INT ) AS customer_id,
    surname,
    estimated_salary_currency,
    ROUND(try_cast(estimated_salary_value as DOUBLE),2) as estimated_salary_value,
    try_cast(credit_score as INT) as credit_score,
    geography,
    gender,
    try_cast(age as INT)  as age,
    try_cast(tenure as INT) as tenure
from {{ref('clean_customer')}}
