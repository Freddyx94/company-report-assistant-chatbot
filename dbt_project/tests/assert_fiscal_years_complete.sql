-- Every company must have exactly n_years fiscal years in scope, and a revenue
-- value in each of them. Returns one row per problem found.

with in_scope as (
    select cik, fiscal_year
    from {{ ref('int_fiscal_year_ends') }}
    where is_in_scope
),

years_per_company as (
    select d.cik, d.ticker, count(s.fiscal_year) as n_years_found
    from {{ ref('dim_company') }} as d
    left join in_scope as s on d.cik = s.cik
    group by d.cik, d.ticker
)

select ticker, 'expected {{ var("n_years") }} fiscal years, found ' || n_years_found as problem
from years_per_company
where n_years_found <> {{ var('n_years') }}

union all

select d.ticker, 'no revenue for fiscal year ' || s.fiscal_year as problem
from in_scope as s
join {{ ref('dim_company') }} as d on s.cik = d.cik
left join {{ ref('fct_annual_metrics') }} as f
    on f.cik = s.cik and f.fiscal_year = s.fiscal_year and f.metric = 'revenue'
where f.cik is null
