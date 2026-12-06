-- A metric a company reports must be there in every in-scope year: a single
-- missing year points to a mapping problem (e.g. the company switched tags).
-- A metric a company never tags (Oracle's gross profit) may be missing entirely.
select ticker, metric, count(*) as n_years_found
from {{ ref('fct_annual_metrics') }}
group by ticker, metric
having count(*) <> {{ var('n_years') }}
