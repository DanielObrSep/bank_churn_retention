{{ config(materialized='table', schema='analytics') }}

with base as (
  Select * from {{ ref('mrt_customer_unified_view') }}
)
Select
  base.*,
  printf('%s %.2f', estimated_salary_currency, estimated_salary_value) as estimated_salary_fmt,
  printf('%s %.2f', balance_currency, balance_value) as balance_fmt
from base