"""The assistant's tools: fixed, read-only lookups the language model can ask for.

    find_company    name or ticker -> form, accounting standard, currency, fiscal-year end, years
    get_metric      one company, one metric, one fiscal year -> value, unit, source filing
    compare_metric  several companies and/or years -> a table of values, with warnings
    calculate       an arithmetic expression on returned values -> the result
    search_reports  a question -> the best report passages (company, year, section, link)

Why fixed tools and not free SQL (as in the data-analyst agent): there the model
wrote any query it liked, which is flexible but can join the wrong tables, mix
annual and quarterly values or drop the currency, and nothing stops it. Here the
model can only choose from five questions we wrote and tested; each answer
carries its unit, fiscal year and source. Less flexible, but every number can
be traced, and a question the tools cannot answer gets "not available" instead
of a creative query.

Try them without any model:
    .venv/bin/python -m analyst.tools find_company Salesforce
    .venv/bin/python -m analyst.tools get_metric SAP revenue 2024
    .venv/bin/python -m analyst.tools compare_metric SAP,Oracle operating_income 2024,2025
    .venv/bin/python -m analyst.tools calculate "(36800 - 34176) / 34176 * 100"
    .venv/bin/python -m analyst.tools search_reports "AI regulation risk" --company WDAY
"""

from __future__ import annotations

import argparse
import json
import re
from decimal import Decimal
from typing import Any, Callable

from analyst import db
from analyst.calculate import CalculationError, calculate
from analyst.citations import SourceRegistry
from analyst.config import load_config
from analyst.search import label as chunk_label
from analyst.search import load_index, search

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# What each metric means, shown to the model in the tool description.
METRICS = {
    "revenue": "total revenue",
    "gross_profit": "gross profit (not reported in XBRL by Oracle and Workday)",
    "operating_income": "operating income (operating profit)",
    "net_income": "net income attributable to shareholders",
    "rnd_expense": "research and development expense",
    "total_assets": "total assets at fiscal year end",
    "total_liabilities": "total liabilities at fiscal year end (not reported in XBRL by Oracle)",
    "cash": "cash and cash equivalents at fiscal year end",
    "operating_cash_flow": "net cash from operating activities",
    "employees": "number of employees at year end (in XBRL only for SAP; the US companies state it in the report text)",
}


class ToolError(ValueError):
    """A tool could not run with these inputs; the message tells the model why and what to do."""


# ---------- company lookup ----------

_COMPANIES_SQL = """
    select ticker, display_name, sec_name, cik, form_type, accounting_standard, currency,
           fiscal_year_end_month, first_fiscal_year, latest_fiscal_year
    from dim_company order by ticker
"""


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^\w&]+", " ", text.lower().replace("’", "'").replace("'s", "")).split())


def all_companies(config: dict) -> list[dict]:
    return db.query(config["paths"]["duckdb"], _COMPANIES_SQL)


def in_scope_text(config: dict) -> str:
    return ", ".join(f"{c['display_name']} ({c['ticker']})" for c in all_companies(config))


def resolve_company(name: str, config: dict) -> dict:
    """The company row for a name or ticker ("Salesforce", "crm", "SAP SE"), or a ToolError."""
    query = _norm(name)
    companies = all_companies(config)
    for c in companies:
        if query in {c["ticker"].lower(), _norm(c["display_name"]), _norm(c["sec_name"])}:
            return c
    for c in companies:  # "Microsoft Corporation", "salesforce.com"
        if re.search(rf"\b{re.escape(_norm(c['display_name']))}\b", query):
            return c
    raise ToolError(f"'{name}' is not a company in scope. Companies in scope: {in_scope_text(config)}.")


def _company_info(c: dict) -> dict:
    month = MONTHS[c["fiscal_year_end_month"] - 1]
    return {
        "company": c["display_name"], "ticker": c["ticker"], "sec_name": c["sec_name"],
        "annual_report_form": c["form_type"], "accounting_standard": c["accounting_standard"],
        "currency": c["currency"], "fiscal_year_ends": month,
        "fiscal_years_available": f"{c['first_fiscal_year']} to {c['latest_fiscal_year']}",
        "fiscal_year_rule": ("A fiscal year is named after the calendar year in which it ends"
                             + ("." if month == "Dec" else f", so fiscal {c['latest_fiscal_year']} "
                                f"ended in {month} {c['latest_fiscal_year']}.")),
    }


def find_company(args: dict, config: dict, registry: SourceRegistry) -> dict:
    return _company_info(resolve_company(args["query"], config))


# ---------- reported values ----------

_FACTS_SQL = """
    select f.ticker, c.display_name, f.metric, f.label, f.fiscal_year, f.fiscal_year_end,
           f.period_start, f.period_end, f.value, f.unit, f.accounting_standard, f.source_tag,
           f.source_form, f.filed_date, f.filing_url, f.is_restated, f.first_reported_value,
           f.first_filed_date
    from fct_annual_metrics f join dim_company c on c.ticker = f.ticker
    where f.ticker = ? and f.metric = ? and list_contains(?, f.fiscal_year)
    order by f.fiscal_year
"""
_YEARS_SQL = "select fiscal_year from fct_annual_metrics where ticker = ? and metric = ? order by fiscal_year"


def _number(value: Decimal) -> int | float:
    return int(value) if value == value.to_integral_value() else float(value)


def _amount(value: Decimal, unit: str) -> tuple[int | float, str, str]:
    """(value, unit, display text). Money in millions, as annual reports show it."""
    if unit in ("USD", "EUR"):
        millions = value / Decimal(1_000_000)
        text = f"{millions:,.6f}".rstrip("0").rstrip(".")
        return _number(millions), f"{unit} million", f"{unit} {text} million"
    if unit == "employee":
        return _number(value), "employees", f"{value:,.0f} employees"
    return _number(value), unit, f"{value:,} {unit}"


def _fact(row: dict, registry: SourceRegistry) -> dict:
    """One reported value, with everything needed to cite it."""
    value, unit, display = _amount(row["value"], row["unit"])
    period = (f"{row['period_start']} to {row['period_end']}" if row["period_start"]
              else f"as of {row['period_end']}")
    # The filing is the latest one that reported the value (often a later year's report), so say which.
    label = (f"{row['display_name']} · FY{row['fiscal_year']} · {row['label']} · "
             f"{row['source_form']} filed {row['filed_date']}")
    detail = (f"{display} ({row['source_tag']}, {row['accounting_standard']}), {period}; "
              f"from the {row['source_form']} filed {row['filed_date']}")
    source_id = registry.add("data", f"{row['ticker']}|{row['metric']}|{row['fiscal_year']}",
                             label, row["filing_url"], detail)
    fact = {
        "source_id": source_id, "company": row["display_name"], "ticker": row["ticker"],
        "metric": row["metric"], "fiscal_year": row["fiscal_year"],
        "fiscal_year_end": str(row["fiscal_year_end"]), "period": period,
        "value": value, "unit": unit, "display": display,
        "accounting_standard": row["accounting_standard"], "reported_as": row["source_tag"],
        "source_filing": f"{row['source_form']} filed {row['filed_date']}", "filing_url": row["filing_url"],
    }
    if row["is_restated"]:
        _, _, first = _amount(row["first_reported_value"], row["unit"])
        fact["restated"] = (f"A later report changed this value. First reported as {first} "
                            f"(filed {row['first_filed_date']}); this is the latest reported value.")
    return fact


def _check_metric(metric: str) -> None:
    if metric not in METRICS:
        raise ToolError(f"Unknown metric '{metric}'. Metrics: {', '.join(METRICS)}.")


def _missing(company: dict, metric: str, year: int, config: dict) -> str:
    """Why a value is not there: never reported, or a year outside the data."""
    years = [r["fiscal_year"] for r in db.query(config["paths"]["duckdb"], _YEARS_SQL, [company["ticker"], metric])]
    name = company["display_name"]
    if not years:
        hint = " It may be stated in the report text (search_reports)." if metric == "employees" else ""
        return f"{name} does not report {metric} in its XBRL data, so the database has no value.{hint}"
    return (f"{name} {metric} for fiscal year {year} is not in the database. "
            f"Available fiscal years: {', '.join(map(str, years))}.")


def _lookup(company: dict, metric: str, years: list[int], config: dict,
            registry: SourceRegistry) -> tuple[list[dict], list[str]]:
    rows = db.query(config["paths"]["duckdb"], _FACTS_SQL, [company["ticker"], metric, years])
    facts = [_fact(r, registry) for r in rows]
    found = {f["fiscal_year"] for f in facts}
    return facts, [_missing(company, metric, y, config) for y in years if y not in found]


def get_metric(args: dict, config: dict, registry: SourceRegistry) -> dict:
    _check_metric(args["metric"])
    company = resolve_company(args["company"], config)
    facts, missing = _lookup(company, args["metric"], [args["fiscal_year"]], config, registry)
    if missing:
        return {"found": False, "message": missing[0]}
    return {"found": True, **facts[0]}


def compare_metric(args: dict, config: dict, registry: SourceRegistry) -> dict:
    _check_metric(args["metric"])
    names, years = args["companies"], sorted(set(args["fiscal_years"]))
    if not names or not years:
        raise ToolError("Give at least one company and one fiscal year.")
    if len(names) > 7 or len(years) > 10:
        raise ToolError("At most 7 companies and 10 fiscal years per call.")
    companies = list({c["ticker"]: c for c in (resolve_company(n, config) for n in names)}.values())
    rows, missing = [], []
    for c in companies:
        facts, gaps = _lookup(c, args["metric"], years, config, registry)
        rows += facts
        missing += gaps
    notes = []
    if len({c["currency"] for c in companies}) > 1:
        notes.append("The companies report in different currencies ("
                     + ", ".join(f"{c['display_name']} {c['currency']}" for c in companies)
                     + "). Values are not converted; say so when comparing them.")
    if len({c["accounting_standard"] for c in companies}) > 1:
        notes.append("The companies use different accounting standards ("
                     + ", ".join(f"{c['display_name']} {c['accounting_standard']}" for c in companies)
                     + "), so the same line item can be defined differently.")
    if len({c["fiscal_year_end_month"] for c in companies}) > 1:
        notes.append("Fiscal years end in different months ("
                     + ", ".join(f"{c['display_name']} {MONTHS[c['fiscal_year_end_month'] - 1]}" for c in companies)
                     + "), so the same fiscal year label covers different periods.")
    return {"metric": args["metric"], "rows": rows, "missing": missing, "notes": notes}


# ---------- calculator ----------

def calculate_tool(args: dict, config: dict, registry: SourceRegistry) -> dict:
    try:
        result = calculate(args["expression"])
    except CalculationError as e:
        raise ToolError(f"Cannot calculate {args['expression']!r}: {e}.") from None
    return {"label": args["label"], "expression": args["expression"], "result": result,
            "rounded_to_1_decimal": round(result, 1), "rounded_to_2_decimals": round(result, 2)}


# ---------- report text ----------

def search_reports(args: dict, config: dict, registry: SourceRegistry) -> dict:
    tickers, years = set(), set()
    company = resolve_company(args["company"], config) if args.get("company") else None
    if company:
        tickers = {company["ticker"]}
    if args.get("fiscal_year"):
        years = {args["fiscal_year"]}
    results = search(args["query"], config, tickers=tickers, years=years)
    if not results:
        settings = config["retrieval"]
        index = load_index(config["paths"]["index_dir"], settings["bm25_k1"], settings["bm25_b"])
        have = sorted({c["fiscal_year"] for c in index.chunks if not tickers or c["ticker"] in tickers})
        return {"results": [], "message": f"No report text for these filters. Fiscal years with report text"
                f"{' for ' + company['display_name'] if company else ''}: {', '.join(map(str, have))}."}
    passages = []
    for r in results:
        c = r["chunk"]
        source_id = registry.add("text", c["chunk_id"], chunk_label(c), c["url"], c["text"][:300])
        passages.append({
            "source_id": source_id, "company": c["company"], "form": c["form"],
            "fiscal_year": c["fiscal_year"], "section": f"{c['section_id']} {c['section_name']}",
            "subheading": c["subheading"], "filing_url": c["url"], "text": c["text"],
        })
    searched = "the fiscal year asked for" if years else "the newest report of each company"
    return {"searched": searched, "results": passages}


# ---------- definitions the model sees ----------

def _nullable(kind: str, description: str) -> dict:
    return {"anyOf": [{"type": kind}, {"type": "null"}], "description": description}


def tool_definitions() -> list[dict]:
    """JSON schemas of the tools. strict: the model's inputs must match the schema exactly."""
    company = {"type": "string", "description": "Company name or ticker, e.g. 'SAP' or 'Salesforce'."}
    metric = {"type": "string", "enum": list(METRICS),
              "description": "; ".join(f"{k}: {v}" for k, v in METRICS.items())}
    year = {"type": "integer", "description": "Fiscal year: the calendar year in which the fiscal year ends."}
    tools = [
        {
            "name": "find_company",
            "description": ("Look up a company by name or ticker. Returns its annual report form (10-K or "
                            "20-F), accounting standard, reporting currency, fiscal-year end month and the "
                            "fiscal years in the data. Use it when you need these facts or are unsure a "
                            "company is covered; if it is not covered, the result lists the companies that are."),
            "input_schema": {"type": "object", "properties": {"query": company},
                             "required": ["query"], "additionalProperties": False},
        },
        {
            "name": "get_metric",
            "description": ("Get one reported annual value from the SEC XBRL data: one company, one metric, "
                            "one fiscal year. Returns the exact value with unit (money in millions of the "
                            "company's currency), the period, the accounting standard, the filing it comes "
                            "from and a source_id to cite. Use it for every number you state. If the value "
                            "is not available, the result says why."),
            "input_schema": {"type": "object", "properties": {"company": company, "metric": metric, "fiscal_year": year},
                             "required": ["company", "metric", "fiscal_year"], "additionalProperties": False},
        },
        {
            "name": "compare_metric",
            "description": ("Get one metric for several companies and/or several fiscal years in one call. "
                            "Returns one row per company and year (each with a source_id), the values that are "
                            "missing, and notes when currencies, accounting standards or fiscal-year ends differ. "
                            "Use it for comparisons and trends."),
            "input_schema": {"type": "object", "properties": {
                "companies": {"type": "array", "items": company, "description": "Up to 7 companies."},
                "metric": metric,
                "fiscal_years": {"type": "array", "items": year, "description": "Up to 10 fiscal years."},
            }, "required": ["companies", "metric", "fiscal_years"], "additionalProperties": False},
        },
        {
            "name": "calculate",
            "description": ("Compute an arithmetic expression: numbers, + - * / ** and parentheses, and round, "
                            "abs, min, max. Use it for every growth rate, margin, ratio, difference or sum; never "
                            "compute in your head. Write numbers without thousands separators. Examples: growth "
                            "in %: (37895 - 34857) / 34857 * 100; margin in %: 8503 / 49954 * 100; average "
                            "yearly growth over 3 years in %: ((41525 / 31352) ** (1 / 3) - 1) * 100."),
            "input_schema": {"type": "object", "properties": {
                "expression": {"type": "string", "description": "The arithmetic expression."},
                "label": {"type": "string", "description": "What it computes, e.g. 'SAP revenue growth FY2024 to FY2025, %'."},
            }, "required": ["expression", "label"], "additionalProperties": False},
        },
        {
            "name": "search_reports",
            "description": ("Search the text of the annual reports (business description, risk factors, and "
                            "management's discussion of results). Returns the best passages, each with company, "
                            "fiscal year, section, link and a source_id to cite. Use it for explanations, reasons, "
                            "risks, strategy and anything not in get_metric; not for reported numbers. Write the "
                            "query in English with words likely to appear in a report, even when the user writes "
                            "German. Give company and fiscal_year when the question is about them; without "
                            "fiscal_year only each company's newest report is searched."),
            "input_schema": {"type": "object", "properties": {
                "query": {"type": "string", "description": "What to look for, in English."},
                "company": _nullable("string", "Company name or ticker, or null for all companies."),
                "fiscal_year": _nullable("integer", "Fiscal year, or null for each company's newest report."),
            }, "required": ["query", "company", "fiscal_year"], "additionalProperties": False},
        },
    ]
    return [{**t, "strict": True} for t in tools]


TOOLS: dict[str, Callable[[dict, dict, SourceRegistry], dict]] = {
    "find_company": find_company,
    "get_metric": get_metric,
    "compare_metric": compare_metric,
    "calculate": calculate_tool,
    "search_reports": search_reports,
}


def run_tool(name: str, args: dict[str, Any], config: dict, registry: SourceRegistry) -> tuple[str, bool]:
    """Run one tool call. Returns (JSON text for the model, is_error).

    Errors go back to the model as text (with is_error), so it can correct the
    call or tell the user, instead of the whole answer failing.
    """
    if name not in TOOLS:
        return json.dumps({"error": f"Unknown tool '{name}'."}), True
    try:
        result = TOOLS[name](args, config, registry)
    except ToolError as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False), True
    except (KeyError, TypeError) as e:
        return json.dumps({"error": f"Invalid input for {name}: {e}"}, ensure_ascii=False), True
    return json.dumps(result, ensure_ascii=False, default=str), False


def main() -> None:
    parser = argparse.ArgumentParser(description="Call one tool by hand and print what the model would see.")
    sub = parser.add_subparsers(dest="tool", required=True)
    sub.add_parser("find_company").add_argument("query")
    p = sub.add_parser("get_metric")
    p.add_argument("company")
    p.add_argument("metric")
    p.add_argument("fiscal_year", type=int)
    p = sub.add_parser("compare_metric")
    p.add_argument("companies", help="comma-separated, e.g. SAP,Oracle")
    p.add_argument("metric")
    p.add_argument("fiscal_years", help="comma-separated, e.g. 2024,2025")
    p = sub.add_parser("calculate")
    p.add_argument("expression")
    p.add_argument("--label", default="calculation")
    p = sub.add_parser("search_reports")
    p.add_argument("query")
    p.add_argument("--company")
    p.add_argument("--year", type=int, dest="fiscal_year")
    a = vars(parser.parse_args())

    tool = a.pop("tool")
    if tool == "compare_metric":
        a = {"companies": a["companies"].split(","), "metric": a["metric"],
             "fiscal_years": [int(y) for y in a["fiscal_years"].split(",")]}
    text, is_error = run_tool(tool, a, load_config(), SourceRegistry())
    print(("ERROR returned to the model:\n" if is_error else "") + json.dumps(json.loads(text), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
