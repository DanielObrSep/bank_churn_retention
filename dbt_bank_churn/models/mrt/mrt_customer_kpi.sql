{{config(materialized= 'table', schema= 'analytics')}}

with base as ( Select* from{{ref('mrt_customer_unified_view')}})

Select
    count(*) as customer_id,
    avg(exited) as churn_rate,
    avg(num_of_products) as avg_products,
    avg(case when is_active_member then 1 else 0 end) as active_rate,
    avg(credit_score) as avg_credit_score,
    avg(balance_value / nullif(estimated_salary_value,0)) as avg_balance_to_salary,
    SUM(CASE WHEN balance_value = 0 THEN 1 ELSE 0 END) AS balance_cero
FROM base