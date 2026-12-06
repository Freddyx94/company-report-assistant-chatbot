-- Every annual value of a mapped tag, in an in-scope fiscal year, from every
-- annual filing that reports it. Still several rows per company/metric/year:
-- choosing one happens in fct_annual_metrics.

select
    f.cik,
    m.metric,
    m.label,
    m.value_kind,
    m.priority,
    y.fiscal_year,
    y.fiscal_year_end,
    f.taxonomy,
    f.concept,
    f.unit,
    f.period_start,
    f.period_end,
    f.value,
    f.accession_number,
    f.form,
    f.filed_date
from {{ ref('stg_sec__company_facts') }} as f
join {{ ref('metric_map') }} as m
    on f.taxonomy = m.taxonomy and f.concept = m.concept
join {{ ref('int_fiscal_year_ends') }} as y
    on f.cik = y.cik and f.period_end = y.fiscal_year_end
where f.is_annual_form
  and y.is_in_scope
  and (
        -- a flow must cover the whole fiscal year...
        (m.period_type = 'duration'
         and f.period_start is not null
         and date_diff('day', f.period_start, f.period_end) between 350 and 380)
        -- ...a balance must be dated on the fiscal year-end
     or (m.period_type = 'instant' and f.period_start is null)
  )
