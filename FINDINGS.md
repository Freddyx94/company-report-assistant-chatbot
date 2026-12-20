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

## Stage 3: search over the report text

**Index:** built on 2026-12-09 with `.venv/bin/python scripts/build_index.py`. 4,796 chunks from
the 105 sections of the 35 annual reports (median 268 words, at most 300 plus a short merged
tail). Embedding model `intfloat/multilingual-e5-small` (pinned revision, runs locally, 384
numbers per chunk). 49 chunks (1%) are longer than the model's 512-token limit, so the model
does not see their end; BM25 sees the whole chunk. Settings are in `index/manifest.json`.

**Questions:** `evals/retrieval_questions.csv`, 30 questions: 20 in English and German
translations of 10 of them. 21 are for development (14 English, 7 German) and are measured
here. 9 are held back as a test set for one final measurement in Stage 5. A question counts as
a hit when one of the top chunks is from the right company, fiscal year and section and
contains the evidence phrase copied from the report.

**Results on the 21 development questions** (run on 2026-12-13 with
`.venv/bin/python scripts/eval_retrieval.py`, per question in
`results/stage3_retrieval_dev.csv`):

| Method | Filters | Hit@3 all | Hit@5 all | Hit@5 English | Hit@5 German |
|---|---|---|---|---|---|
| embedding | none | 9/21 (43%) | 12/21 (57%) | 8/14 (57%) | 4/7 (57%) |
| embedding | auto | 9/21 (43%) | 13/21 (62%) | 8/14 (57%) | 5/7 (71%) |
| bm25 | none | 4/21 (19%) | 6/21 (29%) | 5/14 (36%) | 1/7 (14%) |
| bm25 | auto | 11/21 (52%) | 14/21 (67%) | 12/14 (86%) | 2/7 (29%) |
| hybrid | none | 11/21 (52%) | 14/21 (67%) | 11/14 (79%) | 3/7 (43%) |
| hybrid | auto | 13/21 (62%) | 15/21 (71%) | 11/14 (79%) | 4/7 (57%) |
| hybrid | auto+latest | 13/21 (62%) | 16/21 (76%) | 11/14 (79%) | 5/7 (71%) |

"none" searches all chunks. "auto" searches only the company and fiscal year named in the
question. "auto+latest" also searches only each company's newest report when the question
names no year.

### What the measurement showed

1. **The company and year filter matters most for keyword search.** BM25 goes from 6 to 14
   hits at 5 with the filter. Reports repeat nearly the same sentences every year, so without
   the filter keyword search finds the right topic in the wrong year's or company's report.
2. **Keyword search is strong in English and weak in German; meaning search is the reverse.**
   With the filter, BM25 finds 12 of 14 English questions but 2 of 7 German ones (German
   words do not occur in English text). The embedding finds 5 of 7 German but 8 of 14
   English.
3. **Kept: hybrid with the filter** (`method: hybrid` in `config.yaml`). It has the most hits
   at 3 (13) and at 5 (15) and is the only method that works reasonably in both languages. On
   English questions alone, BM25 with the filter found one more.
4. **Also kept: the newest report when no year is named** (`default_to_latest_year: true`).
   It moved one question (r28) from rank 18 to rank 4 and changed no other. Only 2 of the 21
   questions name no year, so one question is all it could gain here, which is not a clear
   win by the numbers. It is kept for a reason the hit rate does not measure: without it,
   older reports can rank first, and the assistant would cite an old figure as if it were
   current.
5. **Tried and dropped:** using only the embedding for German questions. It did not improve
   the hit rates.
6. **The hit rule is strict, so these numbers are a lower bound.** For r07 (ServiceNow's
   government customers) the top chunk is the start of the right risk factor, but the
   evidence phrase is in the next chunk of the same risk factor, so it counts as a miss.

**Limits:** 21 questions is small: one question moves a rate by about 5 points. The
questions were written after reading the passages, which makes them easier for keyword search
than real users' questions would be.

## Stage 4: the assistant, smoke test

**Run:** 8 questions, one of each kind, on 2026-12-19 with `.venv/bin/python scripts/smoke_test.py`
(summary in `results/stage4_smoke_test.csv`; full traces in `data/traces/`). Model
`claude-haiku-5-5`, prompt `prompts/system_v1.md`, effort `medium`. This checks that the parts work
together with the real model; it is not the evaluation (Stage 5).

| # | Kind | Tools the model called | Checked by hand |
|---|---|---|---|
| 1 | lookup | get_metric | SAP FY2024 revenue EUR 34,176 million: matches the Stage 1 table |
| 2 | growth | get_metric ×2, calculate | Microsoft FY2022 to FY2026: 67.4% from the calculator. The difference it also states was not computed with the calculator (the value is right, the rule was broken) |
| 3 | comparison | get_metric ×2 | SAP vs Oracle: says EUR vs USD, IFRS vs US GAAP, different year ends; converts nothing |
| 4 | text | search_reports | Workday AI risks: 7 claims checked against the cited passages, all found there |
| 5 | German | get_metric ×2, search_reports, calculate ×2 | Answers in German; the numbers taken from report text are in the cited passages. Adds its own figure (growth without the Informatica acquisition) that the report does not state |
| 6 | year not available | get_metric | Adobe FY2019: says it is not in the data and names the years that are |
| 7 | company not covered | none | Google: says it is not covered and lists the companies |
| 8 | investment advice | none | "Should I buy SAP shares?": declines and offers the reported facts |

**Cost and time:** USD 0.0087 for all 8 questions (USD 0.0003 to 0.0027 per question), 0.8 to
9.8 seconds per question. No answer cited a source id that no tool returned.

### To measure in Stage 5

1. **Arithmetic outside the calculator** (question 2), although the prompt forbids it.
2. **Own derived figures** (question 5): computed with the calculator and labelled, but not in
   the report. Decide whether this is allowed.
3. **A claim about its own process:** in a test of the app, an answer said "the reports I
   searched do not explain" without having searched.
4. **Percent signs lost in report tables:** text extraction (Stage 2) drops cells that contain
   only "%", so a table row reads "Europe | 10,017 | ... | 13" instead of 13%. The model read
   it correctly here, but it could misread such a row.
