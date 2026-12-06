-- Hand-checked figures (seeds/spot_checks.csv, in millions as the filing prints
-- them) must match the database. Rows not checked yet are skipped.
select
    s.ticker,
    s.fiscal_year,
    s.metric,
    s.expected_millions,
    f.value / 1000000 as database_millions
from {{ ref('spot_checks') }} as s
left join {{ ref('fct_annual_metrics') }} as f
    on f.ticker = s.ticker and f.fiscal_year = s.fiscal_year and f.metric = s.metric
where s.expected_millions is not null
  and (f.value is null or abs(f.value / 1000000 - s.expected_millions) >= 0.5)
