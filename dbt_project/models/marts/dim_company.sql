-- One row per company: who it is and how it reports. Everything except the
-- ticker and display name is read from the SEC data, not typed by hand.

with revenue_facts as (
    select cik, taxonomy, unit
    from {{ ref('int_annual_metric_facts') }}
    where metric = 'revenue'
),

reporting as (
    select
        cik,
        mode(taxonomy) as taxonomy,
        mode(unit)     as currency   -- the currency revenue is reported in
    from revenue_facts
    group by cik
),

forms as (
    -- the annual form the company files (amendments not counted)
    select cik, mode(form) as form_type
    from {{ ref('stg_sec__company_facts') }}
    where form in ('10-K', '20-F')
    group by cik
),

years as (
    select
        cik,
        min(fiscal_year)     as first_fiscal_year,
        max(fiscal_year)     as latest_fiscal_year,
        max(fiscal_year_end) as latest_fiscal_year_end
    from {{ ref('int_fiscal_year_ends') }}
    where is_in_scope
    group by cik
),

names as (
    select distinct cik, entity_name
    from {{ ref('stg_sec__company_facts') }}
)

select
    c.cik,
    c.ticker,
    c.display_name,
    n.entity_name                                  as sec_name,
    f.form_type,
    r.taxonomy,
    case r.taxonomy when 'us-gaap' then 'US GAAP' when 'ifrs-full' then 'IFRS' end as accounting_standard,
    r.currency,
    month(y.latest_fiscal_year_end)                as fiscal_year_end_month,
    y.latest_fiscal_year_end,
    y.first_fiscal_year,
    y.latest_fiscal_year
from {{ source('raw', 'companies') }} as c
left join names     as n on c.cik = n.cik
left join forms     as f on c.cik = f.cik
left join reporting as r on c.cik = r.cik
left join years     as y on c.cik = y.cik
