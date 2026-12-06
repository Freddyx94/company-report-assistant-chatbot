-- Each company's fiscal year-end dates, and which fiscal years are in scope.
--
-- A date is a fiscal year-end when many one-year values in annual reports end
-- on it (at least 20; this ignores the odd stray period). "One year" is
-- 350-380 days because some companies (Adobe) use 52- or 53-week years.
-- The fiscal year is the calendar year in which it ends: this matches how all
-- 7 companies name their years (Microsoft's year ending June 2026 = fiscal 2026).

with year_ends as (
    select
        cik,
        period_end as fiscal_year_end,
        count(*)   as n_one_year_values
    from {{ ref('stg_sec__company_facts') }}
    where is_annual_form
      and period_start is not null
      and date_diff('day', period_start, period_end) between 350 and 380
    group by cik, period_end
    having count(*) >= 20
)

select
    cik,
    year(fiscal_year_end) as fiscal_year,
    fiscal_year_end,
    n_one_year_values,
    row_number() over (partition by cik order by fiscal_year_end desc) <= {{ var('n_years') }} as is_in_scope
from year_ends
