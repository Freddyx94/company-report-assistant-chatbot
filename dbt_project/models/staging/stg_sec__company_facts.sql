-- One row per reported fact: the nested company facts files unpacked into a flat table.
-- No business rules here; only renaming and types.

with taxonomies as (
    select cik, entity_name, unnest(map_entries(facts)) as tax
    from {{ source('raw', 'companyfacts') }}
),

concepts as (
    select cik, entity_name, tax.key as taxonomy, unnest(map_entries(tax.value)) as con
    from taxonomies
),

units as (
    select cik, entity_name, taxonomy, con.key as concept, unnest(map_entries(con.value.units)) as u
    from concepts
),

facts as (
    select cik, entity_name, taxonomy, concept, u.key as unit, unnest(u.value) as f
    from units
)

select
    cik,
    entity_name,
    taxonomy,
    concept,
    unit,
    f."start"                                     as period_start,  -- null for a balance (one date)
    f."end"                                       as period_end,
    f.val                                         as value,
    f.accn                                        as accession_number,
    f.form                                        as form,
    f.filed                                       as filed_date,
    -- The SEC's fiscal year/period label of the *filing*, not of this value.
    -- Not reliable for the value's year (Salesforce FY ending Jan 2026 is labelled 2025);
    -- int_fiscal_year_ends derives the fiscal year from the period end date instead.
    f.fy                                          as sec_fiscal_year,
    f.fp                                          as sec_fiscal_period,
    f.frame                                       as frame,
    f.form in ('10-K', '10-K/A', '20-F', '20-F/A') as is_annual_form
from facts
