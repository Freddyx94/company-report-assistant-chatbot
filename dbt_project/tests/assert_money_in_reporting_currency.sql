-- Every money value must be in the company's reporting currency (USD for the
-- US companies, EUR for SAP). Returns the rows that break the rule.
select f.ticker, f.metric, f.fiscal_year, f.unit, d.currency
from {{ ref('fct_annual_metrics') }} as f
join {{ ref('dim_company') }} as d on f.cik = d.cik
where f.value_kind = 'money'
  and f.unit <> d.currency
