# Company Report Assistant

[![Tests](https://github.com/Freddyx94/company-report-assistant-chatbot/actions/workflows/ci.yml/badge.svg)](https://github.com/Freddyx94/company-report-assistant-chatbot/actions/workflows/ci.yml)

A chat assistant that answers questions about companies' annual reports, in English or German.
Numbers come from the data the companies reported to the SEC, explanations come from the report
text, and every answer links to its sources. If the data does not have an answer, it says so.

It covers SAP, Microsoft, Oracle, Salesforce, Adobe, ServiceNow and Workday, for the last five
fiscal years of each.

**Try it online: [companyreportassist.streamlit.app](https://companyreportassist.streamlit.app)**

The online app gives up to 25 real answers a day for all visitors together, and up to 10 per visit.
After that, a free demo mode still shows the search and the panels. If nobody has used the app for a
while, it is asleep and needs a little time to start.

**This is not investment advice.** The assistant declines buy or sell questions, price targets and
predictions.

![The app answering a question about Microsoft's earnings, then showing its source and the steps it took](docs/images/demo.webp)

## Example

> **Why did Workday's net income fall in fiscal 2025?**
>
> Workday's net income fell by about 61.9%, from USD 1,381 million in fiscal 2024 to USD 526
> million in fiscal 2025 (fiscal 2025 ended on 31 January 2025) [D1][D2]. The main reason was the
> income tax line, not operations. Fiscal 2024 included a USD 1,025 million tax benefit, mainly
> from releasing the valuation allowance on U.S. deferred tax assets. Fiscal 2025 instead had a
> USD 112 million tax provision [...] [T1].

This is the start of an answer from the final test, slightly shortened. `D` sources are reported values and `T` sources
are report passages. In the app, each one links to the filing on sec.gov. Here, T1 is
[Workday's 10-K for fiscal 2025](https://www.sec.gov/Archives/edgar/data/1327811/000132781125000056/wday-20250131.htm),
Item 7.

## Results

The final test used 20 questions that were held back during development. Each was asked twice. The
baseline is the same language model (Claude Haiku 5.5) without the database and the reports.

| | Assistant | Baseline |
|---|---|---|
| All required numbers correct | **22 of 22** | 0 of 22 |
| Right behaviour: answers, says "not available", or declines | **40 of 40** | 24 of 40 |
| Refused a question it should have answered | **0 of 30** | 12 of 30 |
| Key points covered in explanations | **82%** | 31% |
| Cites the expected sources | 30 of 30 | – |
| Cost per answer | USD 0.0020 | USD 0.0004 |
| Time per answer | 5.5 s | 3.8 s |

**Known weaknesses**

- **Right numbers do not guarantee a right conclusion.** One test answer named the wrong company
  among those whose R&D share "fell the most", although its own table was correct. The model
  that graded the answers called it a minor problem, so the scores above do not count it.
- **It sometimes does arithmetic itself** instead of using the calculator: 3 of 40 test answers.
  The results were right, but the rule was broken.
- **It can miss part of a broad question.** Asked about a five-year trend across all companies, it
  compared only the first and the last year.
- **The test is small.** With 20 questions, a system that fails on up to about 14% of questions
  could still get a perfect score by luck.
- **The baseline has a disadvantage.** Some questions are about 2025 and 2026, which may be newer
  than what the model learned in training.

[FINDINGS.md](FINDINGS.md) has the full evaluation, including two attempts to improve the
instructions that were measured and not kept.

## How it works

```mermaid
flowchart TD
    Q["Question (English or German)"] --> M["Language model"]
    M -->|"asks for numbers"| D["Fixed lookups in the database<br/>(reported values from SEC data)"]
    M -->|"asks for a calculation"| C["Calculator"]
    M -->|"asks for text"| S["Search in 35 annual reports"]
    D --> M
    C --> M
    S --> M
    M --> A["Answer with sources"]
    A --> K["Code checks that every cited source exists"]
```

- **The model cannot write database queries.** It chooses from five fixed, read-only tools. This is
  less flexible than free SQL, but every number can be traced to a filing.
- **A calculator does the arithmetic.** Language models make calculation mistakes that look
  convincing, so growth rates, margins and differences should come from code.
- **Differences between companies are stated, not hidden.** SAP reports in euros under IFRS, the
  others in US dollars under US GAAP, and several fiscal years do not end in December. The
  assistant never converts currencies and says when values are not directly comparable.
- **Restated values are tracked.** If a later report changes a number, the database uses the latest
  value and keeps the first one with its filing.
- **Search combines meaning and keywords.** Meaning-based search helps German questions find
  English text, and keyword search finds exact terms. On 9 held-back search questions, the right
  passage was among the top 5 results for 7.

**Built with:** Python, DuckDB, dbt, a local multilingual embedding model
(`intfloat/multilingual-e5-small`), the Anthropic API and Streamlit. The tool-calling loop, the
keyword ranking and the citation check are written by hand, without an agent framework.

## Run it yourself

You need Python 3.11 and about 3 GB of free space for the Python packages, the embedding model and
the data.

**1. Install** (macOS or Linux)

```bash
git clone https://github.com/Freddyx94/company-report-assistant-chatbot.git
cd company-report-assistant-chatbot
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e .
cp .env.example .env
```

**2. Fill in `.env`**

- `SEC_USER_AGENT`: your name and email. The SEC asks automated clients to identify themselves.
- `ANTHROPIC_API_KEY`: needed for real answers, which cost money. Without it, the app runs in a
  free demo mode that only shows the search and the panels.

**3. Download the data and build the database and the search index**

```bash
.venv/bin/python -m ingestion.download_companyfacts   # reported numbers
.venv/bin/python -m ingestion.build_database          # database, with data checks
.venv/bin/python -m ingestion.download_filings        # annual reports (about 175 MB)
.venv/bin/python -m ingestion.extract_sections        # the report sections used
.venv/bin/python scripts/build_index.py               # search index; a few minutes
```

Downloads are cached and stay well below the SEC's request limit. If a company has filed a new
annual report since December 2026, your five years will differ from the ones in the results above.

**4. Start the app** and open http://localhost:8501

```bash
.venv/bin/streamlit run app/chat.py --server.headless true
```

**Run the tests.** They use a fake model and two invented companies, so they need no API key and no
downloads:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## Project structure

| Folder or file | What is in it |
|---|---|
| [app/](app/) | The Streamlit chat app |
| [online/](online/) | The public version of the app: its start file, packages and a small copy of the data |
| [src/analyst/](src/analyst/) | Tools, calculator, search, tool-calling loop, citation check, grading |
| [ingestion/](ingestion/) | SEC downloads and loading |
| [dbt_project/](dbt_project/) | Rules that turn raw SEC data into one value per company, metric and year, with data tests |
| [prompts/](prompts/) | All versions of the model's instructions |
| [evals/](evals/) | The 60 evaluation questions with expected answers |
| [results/](results/) | Saved results, including every graded answer |
| [tests/](tests/) | Automatic tests |
| [scripts/](scripts/) | Builds the search index, runs the evaluation, and updates the online copy of the data |
| [docs/documents.md](docs/documents.md) | The 35 annual reports used, with links |
| [config.yaml](config.yaml) | Companies, metrics, models and limits |

## Data source

All data comes from [SEC EDGAR](https://www.sec.gov/edgar), the public filing system of the
U.S. Securities and Exchange Commission: the XBRL company facts and the annual reports (Form 10-K,
and Form 20-F for SAP). This project is not affiliated with the SEC or any of the companies.
