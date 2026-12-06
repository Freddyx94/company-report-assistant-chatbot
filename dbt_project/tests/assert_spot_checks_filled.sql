-- A reminder, not an error: spot checks that nobody has filled in by hand yet.
{{ config(severity='warn') }}
select ticker, fiscal_year, metric
from {{ ref('spot_checks') }}
where expected_millions is null
