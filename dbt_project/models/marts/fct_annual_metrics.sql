-- One row per company x metric x fiscal year, with its source filing.
--
-- Rules (approved in Stage 1):
-- 1. Money values only in the company's reporting currency (SAP also tags
--    some figures in USD; those are dropped).
-- 2. If a company reports two tags for a metric, the lower priority number wins.
-- 3. A value reported again in a later filing: keep the LATEST filed value, so
--    all years sit on the same basis after a restatement. The first reported
--    value and its filing are kept too.
-- 4. is_restated is true when the latest value differs from the first one by
--    more than rounding to millions explains (companies such as Workday later
--    print the same number in millions instead of thousands).

with candidates as (
    select a.*
    from {{ ref('int_annual_metric_facts') }} as a
    join {{ ref('dim_company') }} as d on a.cik = d.cik
    where a.value_kind = 'count' or a.unit = d.currency
),

best_tag as (
    select *
    from candidates
    qualify priority = min(priority) over (partition by cik, metric, fiscal_year)
),

ranked as (
    select
        *,
        row_number() over w_newest_first as newest_rank,
        first_value(value)            over w_oldest_first as first_reported_value,
        first_value(filed_date)       over w_oldest_first as first_filed_date,
        first_value(accession_number) over w_oldest_first as first_accession_number,
        count(distinct accession_number) over (partition by cik, metric, fiscal_year) as n_filings
    from best_tag
    window
        w_newest_first as (partition by cik, metric, fiscal_year order by filed_date desc, accession_number desc),
        w_oldest_first as (partition by cik, metric, fiscal_year order by filed_date, accession_number
                           rows between unbounded preceding and unbounded following)
),

chosen as (
    select * from ranked where newest_rank = 1
)

select
    c.cik,
    d.ticker,
    c.metric,
    c.label,
    c.fiscal_year,
    c.fiscal_year_end,
    c.period_start,
    c.period_end,
    cast(c.value as decimal(20, 2))                as value,
    c.unit,
    c.value_kind,
    d.accounting_standard,
    c.taxonomy || ':' || c.concept                 as source_tag,
    c.form                                         as source_form,
    c.accession_number,
    c.filed_date,
    'https://www.sec.gov/Archives/edgar/data/' || c.cik || '/'
        || replace(c.accession_number, '-', '') || '/' || c.accession_number || '-index.htm' as filing_url,
    cast(c.first_reported_value as decimal(20, 2)) as first_reported_value,
    c.first_filed_date,
    'https://www.sec.gov/Archives/edgar/data/' || c.cik || '/'
        || replace(c.first_accession_number, '-', '') || '/' || c.first_accession_number || '-index.htm' as first_filing_url,
    c.n_filings,
    case
        when c.value_kind = 'count' then c.value <> c.first_reported_value
        else abs(c.value - c.first_reported_value) > 500000
    end                                            as is_restated
from chosen as c
join {{ ref('dim_company') }} as d on c.cik = d.cik
