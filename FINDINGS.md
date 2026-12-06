# Findings

## Stage 1: reported numbers from the SEC's XBRL data

**Source:** SEC "company facts" files for the 7 companies, downloaded on 2026-12-06.
Database built with `.venv/bin/python -m ingestion.build_database` (dbt: 45 checks, all
pass, including the hand spot checks below). The tables below come from
`scripts/export_stage1_tables.py`, saved in `results/stage1_revenue_net_income.csv` and
`results/stage1_coverage.csv`.

**How to read the tables**

- Millions, in the company's own reporting currency. SAP reports in **EUR under IFRS**; the
  others in **USD under US GAAP**. Rows are not directly comparable.
- The fiscal year is the calendar year in which it ends. "FY ends" is the month of the last
  year-end. Adobe uses a 52/53-week year that ends in late November or early December
  (3 Dec 2021 ... 28 Nov 2025).
- Each company has its 5 most recent fiscal years, so the columns differ: FY2026 exists only
  for companies whose year ended in the first half of 2026.
- `*` = restated: a later annual report changed the figure. The table shows the latest
  reported value; the first reported value is in the CSV.

### Revenue (millions)

| Company | Currency | Standard | FY ends | FY2021 | FY2022 | FY2023 | FY2024 | FY2025 | FY2026 |
|---|---|---|---|---|---|---|---|---|---|
| Adobe | USD | US GAAP | Nov | 15,785 | 17,606 | 19,409 | 21,505 | 23,769 |  |
| Salesforce | USD | US GAAP | Jan |  | 26,492 | 31,352 | 34,857 | 37,895 | 41,525 |
| Microsoft | USD | US GAAP | Jun |  | 198,270 | 211,915 | 245,122 | 281,724 | 331,839 |
| ServiceNow | USD | US GAAP | Dec | 5,896 | 7,245 | 8,971 | 10,984 | 13,278 |  |
| Oracle | USD | US GAAP | May |  | 42,440 | 49,954 | 52,961 | 57,399 | 67,357 |
| SAP | EUR | IFRS | Dec | 26,953* | 29,520* | 31,207 | 34,176 | 36,800 |  |
| Workday | USD | US GAAP | Jan |  | 5,139 | 6,216 | 7,259 | 8,446 | 9,552 |

### Net income attributable to shareholders (millions)

| Company | Currency | Standard | FY ends | FY2021 | FY2022 | FY2023 | FY2024 | FY2025 | FY2026 |
|---|---|---|---|---|---|---|---|---|---|
| Adobe | USD | US GAAP | Nov | 4,822 | 4,756 | 5,428 | 5,560 | 7,130 |  |
| Salesforce | USD | US GAAP | Jan |  | 1,444 | 208 | 4,136 | 6,197 | 7,457 |
| Microsoft | USD | US GAAP | Jun |  | 72,738 | 72,361 | 88,136 | 101,832 | 133,749 |
| ServiceNow | USD | US GAAP | Dec | 230 | 325 | 1,731 | 1,425 | 1,748 |  |
| Oracle | USD | US GAAP | May |  | 6,717 | 8,503 | 10,467 | 12,443 | 17,087 |
| SAP | EUR | IFRS | Dec | 5,256 | 2,284 | 6,139 | 3,124 | 7,161 |  |
| Workday | USD | US GAAP | Jan |  | 29 | -367 | 1,381 | 526 | 693 |

For SAP, net income is the profit attributable to owners of the parent
(`ifrs-full:ProfitLossAttributableToOwnersOfParent`), the same scope as US GAAP `NetIncomeLoss`.

**Checked against the filing text: 7 of 7 match.** For each company, the revenue of the most
recent fiscal year was read by hand from the annual report on 2026-12-06 and recorded in
`dbt_project/seeds/spot_checks.csv`. A dbt test compares it with the database on every build
(allowed difference: under 0.5 million).

| Company | Year ended | Annual report | Revenue in the report (millions) | Database |
|---|---|---|---|---|
| Adobe | 28 Nov 2025 | [10-K](https://www.sec.gov/Archives/edgar/data/796343/000079634326000003/adbe-20251128.htm) | USD 23,769 | match |
| Salesforce | 31 Jan 2026 | [10-K](https://www.sec.gov/Archives/edgar/data/1108524/000110852426000060/crm-20260131.htm) | USD 41,525 | match |
| Microsoft | 30 Jun 2026 | [10-K](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm) | USD 331,839 | match |
| ServiceNow | 31 Dec 2025 | [10-K](https://www.sec.gov/Archives/edgar/data/1373715/000137371526000007/now-20251231.htm) | USD 13,278 | match |
| Oracle | 31 May 2026 | [10-K](https://www.sec.gov/Archives/edgar/data/1341439/000119312526277521/orcl-20260531.htm) | USD 67,357 | match |
| SAP | 31 Dec 2025 | [20-F](https://www.sec.gov/Archives/edgar/data/1000184/000110465926020058/sap-20251231x20f.htm) | EUR 36,800 | match |
| Workday | 31 Jan 2026 | [10-K](https://www.sec.gov/Archives/edgar/data/1327811/000132781126000014/wday-20260131.htm) | USD 9,552 | match |

The test works in both directions: a first hand entry for SAP (37,800) did not match the
database (36,800), the build failed, and a second reading of the income statement gave 36,800.

### What the data showed

1. **The SEC's fiscal-year label belongs to the filing, not the value, and is sometimes
   wrong.** Salesforce's report for the year ending 31 January 2026 is labelled fiscal 2025,
   like the year before. The database takes the fiscal year from the period end date instead.
2. **Restatements are common at SAP.** 19 of SAP's 50 values in scope were changed by a
   later report (Workday: 1; others: 0). Changes that only round thousands to millions are
   not counted. We keep the latest value so all 5 years are on the same basis, and keep the
   first reported value and its filing for the record.
3. **Companies do not tag everything.** Not reported in XBRL: gross profit (Oracle, Workday),
   total liabilities (Oracle), number of employees (all 6 US companies; they give it in the
   report text). The database stores only reported values, so the assistant has to say
   "not reported" instead of calculating these.
4. **One metric, several tags.** Revenue uses two different us-gaap tags across the US
   companies, and R&D expense uses two. The mapping is in `dbt_project/seeds/metric_map.csv`.
