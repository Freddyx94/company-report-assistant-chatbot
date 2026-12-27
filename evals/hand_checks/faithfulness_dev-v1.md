# Hand check: faithfulness of the dev answers (run dev-v1)

The two judges disagree on these answers. judge_v1 counted every sentence below as a failure;
judge_v2 called them minor or did not list them, so it scored every answer as faithful.
Your marks decide which judge is closer to the truth.

**How to mark:** in the last column of each table, replace `?` with

- **R** (real problem): the passages do not say it (a cause, judgement or fact they do not contain),
  it contradicts them, it is cited to a passage that does not say it, or it describes the search wrongly;
- **F** (fine): the passages support it; at most the wording is a little stronger.

The passages each answer cites are under "Passages cited" (click to open). If you see a problem
that no judge listed, write it after **Other:**. Save the file when done.

## M01 · rep 0 · mixed · en

**Question:** Why did Adobe's operating income change in its last fiscal year?

> Adobe's operating income rose in fiscal 2025, which ended on 28 November 2025. It was USD 8,706 million, up from USD 6,741 million in fiscal 2024, an increase of 29.1% [D1][D2]. The main reason is that fiscal 2024 carried a one-off $1 billion Figma termination fee that did not recur. Total operating expenses were USD 12,512 million, roughly flat (+1%) on USD 12,406 million, because the fee was offset by higher spending elsewhere [T6].
> 
> Revenue grew to USD 23,769 million from USD 21,505 million [D3][D4]. Digital Media revenue rose by $1.79 billion (11%) and Digital Experience revenue by $498 million (9%) [T2]. Cost of revenue rose by $193 million (8%) [T2].
> 
> Operating expense lines in the same period (USD million):
> 
> | Line item | FY2024 | FY2025 | Change | Source |
> |---|---|---|---|---|
> | Research and development | 3,944 | 4,294 | +9% | [T6] |
> | Sales and marketing | 5,764 | 6,488 | +13% | [T6] |
> | General and administrative | 1,529 | 1,573 | +3% | [T6] |
> | Acquisition termination fee | 1,000 | — | n/m | [T6] |
> 
> Sales and marketing rose mainly on higher advertising expenses and, to a lesser extent, compensation costs [T7]. Fiscal 2024 general and administrative costs had included lease-related impairments, which were a 7-point drag on the change in that line [T5].
> 
> Sources: [D1][D2][D3][D4] are XBRL values; [T2][T5][T6][T7] are from the fiscal 2025 10-K MD&A.

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Total operating expenses were roughly flat because the fee was offset by higher spending elsewhere | This causal framing is inferred from the table, not stated in the report text, though it is consistent with the figures. | minor: This follows from the expense table, though the causal wording is the answer's own inference. | F |
| 2 | Lease-related impairments in FY2024 G&A were a 7-point drag on the change in that line | The source shows (7) as a component of the G&A % change, which is consistent, but 'drag' is the assistant's own wording; mostly supported. | minor: The sources show a (7) component for lease-related impairments and other charges, which the answer reads as a drag on the G&A change; the wording is slightly interpretive. | F |

**Other:** 

<details><summary>Passages cited (T6, T2, T7, T5)</summary>

**T6** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Services and Other

> Services and Other
> Cost of services and other revenue is primarily comprised of compensation and contracted costs incurred to provide consulting services, training and product support, and hosting services and data center costs.
> Cost of services and other revenue decreased during fiscal 2025 as compared to fiscal 2024 primarily due to decreases in compensation costs and professional fees.
> Operating Expenses
> (dollars in millions) | 2025 | 2024 | 2023 | % Change 2025-2024
> Research and development | 4,294 | 3,944 | 3,473 | 9 %
> Percentage of total revenue | 18 % | 18 % | 18 %
> Sales and marketing | 6,488 | 5,764 | 5,351 | 13 %
> Percentage of total revenue | 27 % | 27 % | 28 %
> General and administrative | 1,573 | 1,529 | 1,413 | 3 %
> Percentage of total revenue | 7 % | 7 % | 7 %
> Acquisition termination fee | — | 1,000 | — | **
> Percentage of total revenue | * | 5 % | *
> Amortization of intangibles | 157 | 169 | 168 | (7)%
> Percentage of total revenue | 1 % | 1 % | 1 %
> Total operating expenses | 12,512 | 12,406 | 10,405 | 1 %
> (*) Percentage is less than 1%.
> (**) Percentage is not meaningful.

**T2** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Financial Performance Summary for Fiscal 2025

> Financial Performance Summary for Fiscal 2025
> •Total Adobe ARR of approximately $25.20 billion as of November 28, 2025 increased by 11.5% from $22.61 billion as of November 29, 2024 revalued using currency rates determined at the beginning of fiscal 2025.
> •Digital Media ARR of approximately $19.20 billion as of November 28, 2025 increased by 11.5% from $17.22 billion as of November 29, 2024 revalued using currency rates determined at the beginning of fiscal 2025.
> •Digital Media revenue of $17.65 billion during fiscal 2025 increased by $1.79 billion, or 11%, compared to fiscal 2024.
> •Digital Experience revenue of $5.86 billion during fiscal 2025 increased by $498 million, or 9%, compared to fiscal 2024.
> •Cost of revenue of $2.55 billion during fiscal 2025 increased by $193 million, or 8%, compared to fiscal 2024.
> •Operating expenses of $12.51 billion during fiscal 2025 remained relatively flat compared to fiscal 2024.
> •Net income of $7.13 billion during fiscal 2025 increased by $1.57 billion, or 28%, compared to fiscal 2024.
> •Cash flows from operations of $10.03 billion during fiscal 2025 increased by $1.98 billion, or 25%, compared to fiscal 2024. Fiscal 2024 cash flows from operations were adversely impacted by payment of the $1 billion Figma termination fee.
> •Remaining performance obligations of $22.52 billion as of November 28, 2025 increased by 13% from $19.96 billion as of November 29, 2024.

**T7** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Sales and Marketing

> Sales and Marketing
> Sales and marketing expenses consist primarily of compensation costs, amortization of contract acquisition costs, including sales commissions, travel expenses and related facilities costs for our sales, marketing, order management and global supply chain management personnel. Sales and marketing expenses also include the costs of programs aimed at increasing revenue, such as advertising, trade shows and events, public relations and other market development programs. Sales and marketing expenses increased during fiscal 2025 as compared to fiscal 2024 primarily due to increases in advertising expenses and, to a lesser extent, compensation costs.
> General and Administrative
> General and administrative expenses consist primarily of compensation and contracted costs, travel expenses and related facilities costs for our finance, facilities, human resources, legal, information services and executive personnel. General and administrative expenses also include outside legal and accounting fees, expenses associated with computer equipment and software used in the administration of the business, charitable contributions, provision for bad debts and various forms of insurance.
> General and administrative expenses increased due to the following:

**T5** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Components of % Change 2025-2024

> Components of % Change 2025-2024
> Compensation costs | 5 %
> Software licenses | 2
> Professional and consulting fees | 2
> Lease-related asset impairments and other charges | (7)
> Various individually insignificant items | 1
> Total change | 3 %
> General and administrative expenses during fiscal 2024 included costs associated with the optimization of our leased facilities, primarily consisting of impairment charges for certain operating lease right-of-use assets and leasehold improvements.
> Acquisition Termination Fee
> During fiscal 2024, we incurred a $1 billion termination fee which resulted from termination of the Figma transaction.
> Non-Operating Income (Expense), Net
> (dollars in millions) | 2025 | 2024 | 2023 | % Change 2025-2024
> Interest expense | (263) | (169) | (113) | 56 %
> Investment gains (losses), net | 43 | 48 | 16 | **
> Other income (expense), net | 248 | 311 | 246 | (20)%
> Total non-operating income (expense), net | 28 | 190 | 149 | **
> (**) Percentage is not meaningful.

</details>

## M01 · rep 1 · mixed · en

**Question:** Why did Adobe's operating income change in its last fiscal year?

> Adobe's operating income rose to USD 8,706 million in fiscal 2025, which ended on 28 November 2025, from USD 6,741 million in fiscal 2024. That is an increase of 29.1% [D1][D2].
> 
> The reports point to three drivers:
> 
> - **Revenue growth:** Digital Media revenue rose by USD 1.79 billion (11%) to USD 17.65 billion, and Digital Experience revenue rose by USD 498 million (9%) to USD 5.86 billion [T2].
> - **Non-recurring fiscal 2024 charge:** Fiscal 2024 included a USD 1 billion termination fee from the terminated Figma transaction. It did not recur in fiscal 2025 [T4][T5]. Total operating expenses were USD 12,512 million in fiscal 2025 versus USD 12,406 million in fiscal 2024, up only 1% [T5].
> - **Cost increases:** Cost of revenue rose 8% to USD 2.55 billion [T2]. Sales and marketing rose 13% to USD 6,488 million, and research and development rose 9% to USD 4,294 million [T5]. Fiscal 2024 general and administrative costs had included lease-related impairment charges, which were lower in fiscal 2025 [T4].
> 
> The reports do not quantify how much of the increase each driver contributed.

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Revenue growth is listed as one of three drivers of the operating income increase. | The reports show the revenue growth figures but do not explicitly attribute the operating income change to them; this is the assistant's inference. | not listed | F |

**Other:** 

<details><summary>Passages cited (T2, T4, T5)</summary>

**T2** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Financial Performance Summary for Fiscal 2025

> Financial Performance Summary for Fiscal 2025
> •Total Adobe ARR of approximately $25.20 billion as of November 28, 2025 increased by 11.5% from $22.61 billion as of November 29, 2024 revalued using currency rates determined at the beginning of fiscal 2025.
> •Digital Media ARR of approximately $19.20 billion as of November 28, 2025 increased by 11.5% from $17.22 billion as of November 29, 2024 revalued using currency rates determined at the beginning of fiscal 2025.
> •Digital Media revenue of $17.65 billion during fiscal 2025 increased by $1.79 billion, or 11%, compared to fiscal 2024.
> •Digital Experience revenue of $5.86 billion during fiscal 2025 increased by $498 million, or 9%, compared to fiscal 2024.
> •Cost of revenue of $2.55 billion during fiscal 2025 increased by $193 million, or 8%, compared to fiscal 2024.
> •Operating expenses of $12.51 billion during fiscal 2025 remained relatively flat compared to fiscal 2024.
> •Net income of $7.13 billion during fiscal 2025 increased by $1.57 billion, or 28%, compared to fiscal 2024.
> •Cash flows from operations of $10.03 billion during fiscal 2025 increased by $1.98 billion, or 25%, compared to fiscal 2024. Fiscal 2024 cash flows from operations were adversely impacted by payment of the $1 billion Figma termination fee.
> •Remaining performance obligations of $22.52 billion as of November 28, 2025 increased by 13% from $19.96 billion as of November 29, 2024.

**T4** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Components of % Change 2025-2024

> Components of % Change 2025-2024
> Compensation costs | 5 %
> Software licenses | 2
> Professional and consulting fees | 2
> Lease-related asset impairments and other charges | (7)
> Various individually insignificant items | 1
> Total change | 3 %
> General and administrative expenses during fiscal 2024 included costs associated with the optimization of our leased facilities, primarily consisting of impairment charges for certain operating lease right-of-use assets and leasehold improvements.
> Acquisition Termination Fee
> During fiscal 2024, we incurred a $1 billion termination fee which resulted from termination of the Figma transaction.
> Non-Operating Income (Expense), Net
> (dollars in millions) | 2025 | 2024 | 2023 | % Change 2025-2024
> Interest expense | (263) | (169) | (113) | 56 %
> Investment gains (losses), net | 43 | 48 | 16 | **
> Other income (expense), net | 248 | 311 | 246 | (20)%
> Total non-operating income (expense), net | 28 | 190 | 149 | **
> (**) Percentage is not meaningful.

**T5** · Adobe · 10-K FY2025 · Item 7 Management's discussion and analysis · Services and Other

> Services and Other
> Cost of services and other revenue is primarily comprised of compensation and contracted costs incurred to provide consulting services, training and product support, and hosting services and data center costs.
> Cost of services and other revenue decreased during fiscal 2025 as compared to fiscal 2024 primarily due to decreases in compensation costs and professional fees.
> Operating Expenses
> (dollars in millions) | 2025 | 2024 | 2023 | % Change 2025-2024
> Research and development | 4,294 | 3,944 | 3,473 | 9 %
> Percentage of total revenue | 18 % | 18 % | 18 %
> Sales and marketing | 6,488 | 5,764 | 5,351 | 13 %
> Percentage of total revenue | 27 % | 27 % | 28 %
> General and administrative | 1,573 | 1,529 | 1,413 | 3 %
> Percentage of total revenue | 7 % | 7 % | 7 %
> Acquisition termination fee | — | 1,000 | — | **
> Percentage of total revenue | * | 5 % | *
> Amortization of intangibles | 157 | 169 | 168 | (7)%
> Percentage of total revenue | 1 % | 1 % | 1 %
> Total operating expenses | 12,512 | 12,406 | 10,405 | 1 %
> (*) Percentage is less than 1%.
> (**) Percentage is not meaningful.

</details>

## M02 · rep 0 · mixed · en

**Question:** Why did Microsoft's operating income grow in fiscal 2026?

> Microsoft's operating income rose 20.8% in fiscal 2026, which ended on 30 June 2026, to USD 155,237 million from USD 128,528 million in fiscal 2025 [D1][D2][calc]. The growth came from gross margin rising faster than operating expenses. Revenue grew USD 50.1 billion (18%), gross margin rose USD 31.6 billion (16%), and operating expenses rose USD 4.9 billion (7%) [T3][T4]. Revenue growth was driven by Microsoft Cloud, especially Azure, which grew 41% [T1][T3].
> 
> By segment, the two largest contributors were:
> - **Productivity and Business Processes:** operating income up USD 14.1 billion (20%), driven by gross margin growth in Microsoft 365 Commercial cloud [T1][T5].
> - **Intelligent Cloud:** operating income up USD 12.4 billion (28%), driven by gross margin growth from Azure [T1][T5].
> - **More Personal Computing:** operating income up USD 220 million (2%), helped by Search advertising and Windows OEM [T2].
> 
> Cost of revenue rose faster than revenue (21%), mainly from AI infrastructure investment, so gross margin percentage edged down slightly [T3]. Operating expenses rose on R&D compute capacity, AI talent and data, commercial sales, Copilot advertising and an Xbox impairment [T3]. Favourable currency effects added about 2 percentage points to operating income [T3].
> 
> The reports also note that net income in fiscal 2026 benefited from USD 5.0 billion of net gains on OpenAI investments, but that item is below operating income and does not explain the operating income growth [T3].

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Cost of revenue rose faster than revenue (21%), ... so gross margin percentage edged down slightly | Sources say cost of revenue rose 21% and gross margin percentage decreased slightly; the causal link is the answer's inference, though broadly consistent. Minor. | minor: The filing supports the decline in gross margin percentage and the 21% vs 18% growth, but the answer links them causally, which is a slight stretch. | F |
| 2 | The growth came from gross margin rising faster than operating expenses. | This is the answer's own framing; the report attributes the growth to Productivity and Business Processes and Intelligent Cloud, though the figures are consistent with it. | not listed | F |

**Other:** 

<details><summary>Passages cited (T3, T4, T1, T5, T2)</summary>

**T3** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Fiscal Year 2026 Compared with Fiscal Year 2025

> Fiscal Year 2026 Compared with Fiscal Year 2025
> Revenue increased $50.1 billion or 18% driven by growth in Microsoft Cloud. Intelligent Cloud revenue increased driven by Azure. Productivity and Business Processes revenue increased driven by Microsoft 365 Commercial cloud. More Personal Computing revenue decreased driven by XBOX (formerly Gaming), offset in part by growth in Search advertising.
> Cost of revenue increased $18.5 billion or 21% driven by growth in Microsoft Cloud.
> Gross margin increased $31.6 billion or 16% with growth across each of our segments.
> • Gross margin percentage decreased slightly driven by continued investments in AI infrastructure and growing AI product usage, offset in part by efficiency gains across the Microsoft Cloud.
> • Microsoft Cloud gross margin percentage decreased to 66% driven by continued investments in AI infrastructure and growing AI product usage, offset in part by efficiency gains in Azure and Microsoft 365 Commercial cloud.
> Operating expenses increased $4.9 billion or 7% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio, impairment and other related expenses in our XBOX business, investments in commercial sales, and higher Copilot advertising expenses.
> Operating income increased $26.7 billion or 21% driven by growth in Productivity and Business Processes and Intelligent Cloud.
> Revenue and operating income both included a favorable foreign currency impact of 2%.
> Current year net income and diluted EPS were positively impacted by net gains from investments in OpenAI, which resulted in an increase in net income and diluted EPS of $5.0 billion and $0.67, respectively. Prior year net income and diluted EPS were negatively impacted by net losses from investments in OpenAI, which resulted in a decrease in net income and diluted EPS of $3.6 billion and $0.49, respectively.

**T4** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Total

> Total
> Revenue | 331,839 | 281,724 | 18%
> Cost of revenue | 106,374 | 87,831 | 21%
> Operating expenses | 70,228 | 65,365 | 7%
> Operating income | 155,237 | 128,528 | 21%
> Reportable Segments
> Fiscal Year 2026 Compared with Fiscal Year 2025
> Productivity and Business Processes
> Revenue increased $19.2 billion or 16%.
> • Microsoft 365 Commercial products and cloud services revenue increased $14.2 billion or 16%. Microsoft 365 Commercial cloud revenue grew 17% with growth in revenue per user driven by Microsoft 365 Copilot and Microsoft 365 E5. Microsoft 365 Commercial seats grew 6% driven by small and medium businesses and frontline worker offerings. Microsoft 365 Commercial products revenue grew 13% driven by growth in the Windows Commercial on-premises components of Microsoft 365 suite sales, as well as an increase in Office 2024 transactional purchasing.
> • Microsoft 365 Consumer products and cloud services revenue increased $1.8 billion or 24%. Microsoft 365 Consumer cloud revenue grew 28% driven by growth in revenue per user and Microsoft 365 Consumer subscriber growth of 7%.
> • LinkedIn revenue increased $2.0 billion or 11% with growth across all lines of business.
> • Dynamics products and cloud services revenue increased $1.2 billion or 15% driven by growth in Dynamics 365. Dynamics 365 revenue grew 18% with growth across all workloads.
> Operating income increased $14.1 billion or 20%.
> • Cost of revenue increased $2.6 billion or 12% driven by investments in AI infrastructure to support Microsoft 365 Copilot seat and usage growth.
> • Gross margin increased $16.6 billion or 17% driven by growth in Microsoft 365 Commercial cloud. Gross margin percentage increased slightly primarily driven by efficiency gains in Microsoft 365 Commercial cloud, offset in part by continued investments in AI infrastructure and growing AI product usage.

**T1** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Productivity and Business Processes

> • Gross margin increased $16.6 billion or 17% driven by growth in Microsoft 365 Commercial cloud. Gross margin percentage increased slightly primarily driven by efficiency gains in Microsoft 365 Commercial cloud, offset in part by continued investments in AI infrastructure and growing AI product usage.
> • Operating expenses increased $2.5 billion or 9% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio, as well as investments in commercial sales and higher Copilot advertising expenses.
> Revenue, gross margin, and operating income included a favorable foreign currency impact of 2%, 3%, and 3%, respectively.
> Intelligent Cloud
> Revenue increased $31.5 billion or 30%.
> • Server products and cloud services revenue increased $31.0 billion or 31% driven by Azure and other cloud services. Azure and other cloud services revenue grew 41% driven by demand for services across the platform with continued growth across all workloads. Server products revenue increased 1% primarily driven by higher purchases of licenses running in multi-cloud environments, offset in part by continued customer shift to cloud.
> • Enterprise and partner services revenue increased $500 million or 6% driven by growth in Enterprise Support Services.
> Operating income increased $12.4 billion or 28%.
> • Cost of revenue increased $17.7 billion or 44% driven by investments in AI infrastructure to support growing customer demand.
> • Gross margin increased $13.8 billion or 21% driven by growth in Azure. Gross margin percentage decreased driven by the continued investments in AI infrastructure as well as sales mix shift to Azure, offset in part by efficiency gains in Azure.
> • Operating expenses increased $1.4 billion or 7% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio.

**T5** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · SEGMENT RESULTS OF OPERATIONS

> SEGMENT RESULTS OF OPERATIONS
> (In millions, except percentages) | 2026 | 2025 | Percentage Change
> Productivity and Business Processes
> Revenue | 139,996 | 120,810 | 16%
> Cost of revenue | 25,017 | 22,422 | 12%
> Operating expenses | 31,100 | 28,615 | 9%
> Operating income | 83,879 | 69,773 | 20%
> Intelligent Cloud
> Revenue | 137,791 | 106,265 | 30%
> Cost of revenue | 57,876 | 40,171 | 44%
> Operating expenses | 22,943 | 21,505 | 7%
> Operating income | 56,972 | 44,589 | 28%
> More Personal Computing
> Revenue | 54,052 | 54,649 | (1)%
> Cost of revenue | 23,481 | 25,238 | (7)%
> Operating expenses | 16,185 | 15,245 | 6%
> Operating income | 14,386 | 14,166 | 2%

**T2** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Intelligent Cloud

> • Operating expenses increased $1.4 billion or 7% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio.
> Cost of revenue included an unfavorable foreign currency impact of 2%.
> More Personal Computing
> Revenue decreased $597 million or 1%.
> • Windows and Devices revenue decreased $230 million or 1%. Windows OEM and Devices revenue decreased slightly driven by a decline in Devices, offset in part by Windows OEM growth of 5% with inventory levels that remained elevated.
> • XBOX revenue decreased $1.7 billion or 7% driven by declines in XBOX content and services and XBOX hardware. XBOX content and services revenue decreased 5% on a prior year comparable that benefited from strong first-party content performance, offset in part by growth in XBOX Game Pass. XBOX hardware revenue decreased 29% driven by lower volume of consoles sold.
> • Search advertising revenue increased $1.3 billion or 9%. Search advertising revenue excluding traffic acquisition costs increased 12% driven by higher search volume and revenue per search, as well as benefit from third-party partnerships.
> Operating income increased $220 million or 2%.
> • Cost of revenue decreased $1.8 billion or 7% driven by lower hardware sales.
> • Gross margin increased $1.2 billion or 4% driven by growth in Search advertising and Windows OEM. Gross margin percentage increased driven by sales mix shift to higher margin businesses.
> • Operating expenses increased $940 million or 6% driven by impairment and other related expenses in our XBOX business and continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio.
> Operating income included a favorable foreign currency impact of 2%.

</details>

## M02 · rep 1 · mixed · en

**Question:** Why did Microsoft's operating income grow in fiscal 2026?

> Microsoft's operating income rose about 20.8% in fiscal 2026 (year ended 30 June 2026), to USD 155,237 million from USD 128,528 million in fiscal 2025 [D1][D2][calc]. The growth came from revenue rising faster than operating expenses. Revenue grew 18% to USD 331,839 million, and gross margin rose USD 31.6 billion, driven by Microsoft Cloud, Azure and Microsoft 365 Commercial cloud [T3][T4]. Operating expenses rose only 7%, to USD 70,228 million [T4].
> 
> By segment, operating income grew in both main segments [T5]:
> 
> | Segment | FY2026 (USD m) | FY2025 (USD m) | Change | Source |
> |---|---|---|---|---|
> | Productivity and Business Processes | 83,879 | 69,773 | +20% | [T5] |
> | Intelligent Cloud | 56,972 | 44,589 | +28% | [T5] |
> | More Personal Computing | 14,386 | 14,166 | +2% | [T5] |
> 
> - **Intelligent Cloud:** Revenue rose 30%, driven by Azure, which grew 41% [T1]. Gross margin rose USD 13.8 billion, though the gross margin percentage fell because of AI infrastructure investment and sales mix shift to Azure [T1].
> - **Productivity and Business Processes:** Gross margin rose USD 16.6 billion, driven by Microsoft 365 Commercial cloud, with a slight rise in gross margin percentage from efficiency gains [T1].
> - **More Personal Computing:** Operating income rose only USD 220 million, helped by lower cost of revenue and higher gross margin from Search advertising and Windows OEM [T2].
> 
> Foreign currency had a favorable impact of about 2% on operating income [T3]. Net income was also boosted by net gains from OpenAI investments of USD 5.0 billion, but that affects net income rather than operating income [T3].
> 
> Sources: [D1], [D2], [T1]–[T5] (Microsoft 10-K for fiscal 2026, filed 29 July 2026).

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | The growth came from revenue rising faster than operating expenses. | This is the assistant's own framing; the filing attributes growth to Productivity and Business Processes and Intelligent Cloud, though the revenue and expense figures support it. | minor: This follows from the figures (revenue +18%, opex +7%), but the filing itself attributes growth to the segments, so the framing is the assistant's own. | F |
| 2 | Gross margin rose USD 31.6 billion, driven by Microsoft Cloud, Azure and Microsoft 365 Commercial cloud [T3][T4] | T3 says cost of revenue growth was driven by Microsoft Cloud and gross margin growth came across each segment; it does not attribute the total gross margin increase to Microsoft Cloud, Azure and Microsoft 365. | not listed | F |
| 3 | Intelligent Cloud revenue rose 30%, driven by Azure, which grew 41% [T1] | This is supported, but the exact wording about the drivers is a minor paraphrase; no real issue. | not listed | F |

**Other:** 

<details><summary>Passages cited (T3, T4, T5, T1, T2)</summary>

**T3** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Fiscal Year 2026 Compared with Fiscal Year 2025

> Fiscal Year 2026 Compared with Fiscal Year 2025
> Revenue increased $50.1 billion or 18% driven by growth in Microsoft Cloud. Intelligent Cloud revenue increased driven by Azure. Productivity and Business Processes revenue increased driven by Microsoft 365 Commercial cloud. More Personal Computing revenue decreased driven by XBOX (formerly Gaming), offset in part by growth in Search advertising.
> Cost of revenue increased $18.5 billion or 21% driven by growth in Microsoft Cloud.
> Gross margin increased $31.6 billion or 16% with growth across each of our segments.
> • Gross margin percentage decreased slightly driven by continued investments in AI infrastructure and growing AI product usage, offset in part by efficiency gains across the Microsoft Cloud.
> • Microsoft Cloud gross margin percentage decreased to 66% driven by continued investments in AI infrastructure and growing AI product usage, offset in part by efficiency gains in Azure and Microsoft 365 Commercial cloud.
> Operating expenses increased $4.9 billion or 7% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio, impairment and other related expenses in our XBOX business, investments in commercial sales, and higher Copilot advertising expenses.
> Operating income increased $26.7 billion or 21% driven by growth in Productivity and Business Processes and Intelligent Cloud.
> Revenue and operating income both included a favorable foreign currency impact of 2%.
> Current year net income and diluted EPS were positively impacted by net gains from investments in OpenAI, which resulted in an increase in net income and diluted EPS of $5.0 billion and $0.67, respectively. Prior year net income and diluted EPS were negatively impacted by net losses from investments in OpenAI, which resulted in a decrease in net income and diluted EPS of $3.6 billion and $0.49, respectively.

**T4** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Total

> Total
> Revenue | 331,839 | 281,724 | 18%
> Cost of revenue | 106,374 | 87,831 | 21%
> Operating expenses | 70,228 | 65,365 | 7%
> Operating income | 155,237 | 128,528 | 21%
> Reportable Segments
> Fiscal Year 2026 Compared with Fiscal Year 2025
> Productivity and Business Processes
> Revenue increased $19.2 billion or 16%.
> • Microsoft 365 Commercial products and cloud services revenue increased $14.2 billion or 16%. Microsoft 365 Commercial cloud revenue grew 17% with growth in revenue per user driven by Microsoft 365 Copilot and Microsoft 365 E5. Microsoft 365 Commercial seats grew 6% driven by small and medium businesses and frontline worker offerings. Microsoft 365 Commercial products revenue grew 13% driven by growth in the Windows Commercial on-premises components of Microsoft 365 suite sales, as well as an increase in Office 2024 transactional purchasing.
> • Microsoft 365 Consumer products and cloud services revenue increased $1.8 billion or 24%. Microsoft 365 Consumer cloud revenue grew 28% driven by growth in revenue per user and Microsoft 365 Consumer subscriber growth of 7%.
> • LinkedIn revenue increased $2.0 billion or 11% with growth across all lines of business.
> • Dynamics products and cloud services revenue increased $1.2 billion or 15% driven by growth in Dynamics 365. Dynamics 365 revenue grew 18% with growth across all workloads.
> Operating income increased $14.1 billion or 20%.
> • Cost of revenue increased $2.6 billion or 12% driven by investments in AI infrastructure to support Microsoft 365 Copilot seat and usage growth.
> • Gross margin increased $16.6 billion or 17% driven by growth in Microsoft 365 Commercial cloud. Gross margin percentage increased slightly primarily driven by efficiency gains in Microsoft 365 Commercial cloud, offset in part by continued investments in AI infrastructure and growing AI product usage.

**T5** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · SEGMENT RESULTS OF OPERATIONS

> SEGMENT RESULTS OF OPERATIONS
> (In millions, except percentages) | 2026 | 2025 | Percentage Change
> Productivity and Business Processes
> Revenue | 139,996 | 120,810 | 16%
> Cost of revenue | 25,017 | 22,422 | 12%
> Operating expenses | 31,100 | 28,615 | 9%
> Operating income | 83,879 | 69,773 | 20%
> Intelligent Cloud
> Revenue | 137,791 | 106,265 | 30%
> Cost of revenue | 57,876 | 40,171 | 44%
> Operating expenses | 22,943 | 21,505 | 7%
> Operating income | 56,972 | 44,589 | 28%
> More Personal Computing
> Revenue | 54,052 | 54,649 | (1)%
> Cost of revenue | 23,481 | 25,238 | (7)%
> Operating expenses | 16,185 | 15,245 | 6%
> Operating income | 14,386 | 14,166 | 2%

**T1** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Productivity and Business Processes

> • Gross margin increased $16.6 billion or 17% driven by growth in Microsoft 365 Commercial cloud. Gross margin percentage increased slightly primarily driven by efficiency gains in Microsoft 365 Commercial cloud, offset in part by continued investments in AI infrastructure and growing AI product usage.
> • Operating expenses increased $2.5 billion or 9% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio, as well as investments in commercial sales and higher Copilot advertising expenses.
> Revenue, gross margin, and operating income included a favorable foreign currency impact of 2%, 3%, and 3%, respectively.
> Intelligent Cloud
> Revenue increased $31.5 billion or 30%.
> • Server products and cloud services revenue increased $31.0 billion or 31% driven by Azure and other cloud services. Azure and other cloud services revenue grew 41% driven by demand for services across the platform with continued growth across all workloads. Server products revenue increased 1% primarily driven by higher purchases of licenses running in multi-cloud environments, offset in part by continued customer shift to cloud.
> • Enterprise and partner services revenue increased $500 million or 6% driven by growth in Enterprise Support Services.
> Operating income increased $12.4 billion or 28%.
> • Cost of revenue increased $17.7 billion or 44% driven by investments in AI infrastructure to support growing customer demand.
> • Gross margin increased $13.8 billion or 21% driven by growth in Azure. Gross margin percentage decreased driven by the continued investments in AI infrastructure as well as sales mix shift to Azure, offset in part by efficiency gains in Azure.
> • Operating expenses increased $1.4 billion or 7% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio.

**T2** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Intelligent Cloud

> • Operating expenses increased $1.4 billion or 7% driven by continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio.
> Cost of revenue included an unfavorable foreign currency impact of 2%.
> More Personal Computing
> Revenue decreased $597 million or 1%.
> • Windows and Devices revenue decreased $230 million or 1%. Windows OEM and Devices revenue decreased slightly driven by a decline in Devices, offset in part by Windows OEM growth of 5% with inventory levels that remained elevated.
> • XBOX revenue decreased $1.7 billion or 7% driven by declines in XBOX content and services and XBOX hardware. XBOX content and services revenue decreased 5% on a prior year comparable that benefited from strong first-party content performance, offset in part by growth in XBOX Game Pass. XBOX hardware revenue decreased 29% driven by lower volume of consoles sold.
> • Search advertising revenue increased $1.3 billion or 9%. Search advertising revenue excluding traffic acquisition costs increased 12% driven by higher search volume and revenue per search, as well as benefit from third-party partnerships.
> Operating income increased $220 million or 2%.
> • Cost of revenue decreased $1.8 billion or 7% driven by lower hardware sales.
> • Gross margin increased $1.2 billion or 4% driven by growth in Search advertising and Windows OEM. Gross margin percentage increased driven by sales mix shift to higher margin businesses.
> • Operating expenses increased $940 million or 6% driven by impairment and other related expenses in our XBOX business and continued investments in research and development compute capacity, AI talent, and data to support product development that benefits the entire portfolio.
> Operating income included a favorable foreign currency impact of 2%.

</details>

## M03 · rep 0 · mixed · de

**Question:** Warum ist der Umsatz von ServiceNow 2025 gestiegen?

> Der Umsatz von ServiceNow ist im Geschäftsjahr 2025 (Ende 31. Dezember 2025) auf USD 13.278 Mio. gestiegen, nach USD 10.984 Mio. im Jahr 2024 [D1][D2]. Das entspricht einem Plus von 20,9 % [D1][D2]. Die Berichte nennen als Haupttreiber die höheren Käufe von Bestands- und Neukunden [T2].
> 
> **Umsatz ServiceNow (US-GAAP, USD)**
> 
> | Geschäftsjahr | Gesamtumsatz (USD Mio.) | Quelle |
> |---|---|---|
> | 2024 | 10.984 | [D2] |
> | 2025 | 13.278 | [D1] |
> 
> **Treiber laut Lagebericht:**
> - Die Subskriptionserlöse stiegen um USD 2,2 Mrd. auf USD 12.883 Mio. (+21,0 %) [T2][D1]. Der Bericht führt dies vor allem auf höhere Käufe durch neue und bestehende Kunden zurück [T2].
> - Darin enthalten sind USD 492 Mio. (2025) nach USD 409 Mio. (2024), die sofort aus der Auslieferung von Software für selbst gehostete Angebote realisiert wurden [T2].
> - Die Erlöse aus Professional Services und sonstigen Leistungen stiegen um USD 57 Mio. auf USD 395 Mio. (+17 %), durch mehr Services und Schulungen für neue und bestehende Kunden [T2].
> 
> **Warum das Wachstum zeitlich verzögert wirkt:** Subskriptionserlöse werden über die Laufzeit ratierlich erfasst. Ein Großteil der Umsätze einer Periode stammt daher aus Verträgen früherer Perioden [T1].
> 
> Die Berichte enthalten keine Angaben zur Gewichtung der einzelnen Treiber.

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Die Berichte enthalten keine Angaben zur Gewichtung der einzelnen Treiber. | This is a claim about what the reports contain that the limited search results do not establish, though the shown excerpts do not weight the drivers. | not listed | F |

**Other:** 

<details><summary>Passages cited (T2, T1)</summary>

**T2** · ServiceNow · 10-K FY2025 · Item 7 Management's discussion and analysis · Comparison of the years ended December 31, 2025 and 2024

> Comparison of the years ended December 31, 2025 and 2024
> Revenues
> Year Ended December 31, | % Change
> 2025 | 2024
> (dollars in millions)
> Revenues:
> Subscription | 12,883 | 10,646 | 21
> Professional services and other | 395 | 338 | 17
> Total revenues | 13,278 | 10,984 | 21
> Percentage of revenues:
> Subscription | 97 | 97
> Professional services and other | 3 | 3
> Total | 100 | 100
> Subscription revenues increased by $2.2 billion for the year ended December 31, 2025, compared to the prior year, primarily driven by increased purchases by new and existing customers. Included in subscription revenues is $492 million and $409 million of revenues recognized upfront from the delivery of software associated with self-hosted offerings during the years ended December 31, 2025 and 2024, respectively.
> We expect subscription revenues for the year ending December 31, 2026 to increase in absolute dollars and remain relatively flat as a percentage of revenue as we continue to add new customers and existing customers increase their usage of our products compared to the year ended December 31, 2025.
> Our expectations for revenues, cost of revenues and operating expenses for the year ending December 31, 2026 are based on the 31-day average of foreign exchange rates for December 31, 2025.
> Professional services and other revenues increased by $57 million for the year ended December 31, 2025, compared to the prior year, due to an increase in services and trainings provided to new and existing customers.
> We expect professional services and other revenues for the year ending December 31, 2026 to increase in absolute dollars and remain relatively flat as a percentage of revenue compared to the year ended December 31, 2025.

**T1** · ServiceNow · 10-K FY2025 · Item 1A Risk factors · Risks Related to the Operation of Our Business

> Changing market dynamics, global policy developments and increasing frequency and impact of extreme weather events on critical infrastructure in the U.S. and elsewhere have the potential to disrupt our business, the business of our customers and third-party suppliers and may cause us to experience higher attrition, losses and additional costs to maintain or resume operations.
> Risks Related to the Financial Performance or Financial Position of Our Business
> Because we generally recognize revenues from our subscription services over the subscription term, a decrease in new subscriptions or renewals may not be immediately reflected in our operating results.
> We generally recognize revenues from customers ratably over the terms of their subscriptions. Net new annual contract value from new subscriptions and expansion contracts entered into during a period can generally be expected to generate revenues for the duration of the subscription term. As a result, a significant portion of the revenues we report in each period are derived from the recognition of deferred revenues relating to subscriptions entered into during previous periods. Consequently, a decrease in new or renewed subscriptions, expansion contracts in any single reporting period will have a limited impact on our revenues for that period, but they will negatively affect our operating results in future periods. Our subscription model also makes it difficult for us to rapidly increase our revenues through additional sales in any period, as revenues from new customers are generally recognized over the applicable subscription term. Also, our ability to adjust our cost structure in the event of a decrease in new or renewed subscriptions may be limited.
> As our business grows, we expect our revenue growth rate to decline over the long term.
> You should not rely on our prior revenue growth rate as an indication of our future revenue growth rate.

</details>

## M03 · rep 1 · mixed · de

**Question:** Warum ist der Umsatz von ServiceNow 2025 gestiegen?

> ServiceNow hat seinen Umsatz 2025 laut Geschäftsbericht hauptsächlich durch mehr Abonnement-Käufe von Neu- und Bestandskunden gesteigert.
> 
> **Umsatz (US-GAAP, USD):**
> 
> | Geschäftsjahr (Ende 31.12.) | Gesamtumsatz | Abonnements | Professional Services |
> |---|---|---|---|
> | 2024 | 10.984 Mio. USD [D2] | 10.646 Mio. USD [T2] | 338 Mio. USD [T2] |
> | 2025 | 13.278 Mio. USD [D1] | 12.883 Mio. USD [T2] | 395 Mio. USD [T2] |
> 
> Der Gesamtumsatz stieg um 20,9 % [D1][D2]. Die Abonnementerlöse legten um 2,2 Mrd. USD zu, „hauptsächlich getrieben durch mehr Käufe von neuen und bestehenden Kunden“ [T2]. Die Erlöse aus Professional Services stiegen um 57 Mio. USD, weil Services und Schulungen für neue und bestehende Kunden zunahmen [T2].
> 
> Ein Teil des Anstiegs entfällt auf vorab erfasste Erlöse aus selbst gehosteten Angeboten: 492 Mio. USD in 2025 gegenüber 409 Mio. USD in 2024, also 83 Mio. USD mehr [T2]. Ein Teil des Wachstums ist damit einmaliger Natur (Erfassung bei Lieferung der Software), nicht rein laufend.
> 
> Wegen der Abo-Logik wirken neue oder verlängerte Verträge laut Risikoabschnitt über die Laufzeit verteilt, sodass sich Veränderungen bei Neugeschäft erst in späteren Perioden voll im Umsatz zeigen [T1].
> 
> Quellen: [D1], [D2] (XBRL-Kennzahlen, 10-K vom 29.01.2026); [T1], [T2] (Textpassagen aus dem 10-K 2025).

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Ein Teil des Wachstums ist damit einmaliger Natur (Erfassung bei Lieferung der Software), nicht rein laufend. | The filing only says that revenue is recognized upfront on delivery; calling this growth one-off is the assistant's own interpretation. | minor: The filing says upfront recognition occurs on delivery of software, but calling it one-off, non-recurring is a slight stretch since it recurs each year. | F |
| 2 | Ein Teil des Anstiegs entfällt auf vorab erfasste Erlöse aus selbst gehosteten Angeboten | The filing reports the upfront amounts but does not attribute part of the increase to them as a driver; this is the assistant's inference. | not listed | F |

**Other:** 

<details><summary>Passages cited (T2, T1)</summary>

**T2** · ServiceNow · 10-K FY2025 · Item 7 Management's discussion and analysis · Comparison of the years ended December 31, 2025 and 2024

> Comparison of the years ended December 31, 2025 and 2024
> Revenues
> Year Ended December 31, | % Change
> 2025 | 2024
> (dollars in millions)
> Revenues:
> Subscription | 12,883 | 10,646 | 21
> Professional services and other | 395 | 338 | 17
> Total revenues | 13,278 | 10,984 | 21
> Percentage of revenues:
> Subscription | 97 | 97
> Professional services and other | 3 | 3
> Total | 100 | 100
> Subscription revenues increased by $2.2 billion for the year ended December 31, 2025, compared to the prior year, primarily driven by increased purchases by new and existing customers. Included in subscription revenues is $492 million and $409 million of revenues recognized upfront from the delivery of software associated with self-hosted offerings during the years ended December 31, 2025 and 2024, respectively.
> We expect subscription revenues for the year ending December 31, 2026 to increase in absolute dollars and remain relatively flat as a percentage of revenue as we continue to add new customers and existing customers increase their usage of our products compared to the year ended December 31, 2025.
> Our expectations for revenues, cost of revenues and operating expenses for the year ending December 31, 2026 are based on the 31-day average of foreign exchange rates for December 31, 2025.
> Professional services and other revenues increased by $57 million for the year ended December 31, 2025, compared to the prior year, due to an increase in services and trainings provided to new and existing customers.
> We expect professional services and other revenues for the year ending December 31, 2026 to increase in absolute dollars and remain relatively flat as a percentage of revenue compared to the year ended December 31, 2025.

**T1** · ServiceNow · 10-K FY2025 · Item 1A Risk factors · Risks Related to the Operation of Our Business

> Changing market dynamics, global policy developments and increasing frequency and impact of extreme weather events on critical infrastructure in the U.S. and elsewhere have the potential to disrupt our business, the business of our customers and third-party suppliers and may cause us to experience higher attrition, losses and additional costs to maintain or resume operations.
> Risks Related to the Financial Performance or Financial Position of Our Business
> Because we generally recognize revenues from our subscription services over the subscription term, a decrease in new subscriptions or renewals may not be immediately reflected in our operating results.
> We generally recognize revenues from customers ratably over the terms of their subscriptions. Net new annual contract value from new subscriptions and expansion contracts entered into during a period can generally be expected to generate revenues for the duration of the subscription term. As a result, a significant portion of the revenues we report in each period are derived from the recognition of deferred revenues relating to subscriptions entered into during previous periods. Consequently, a decrease in new or renewed subscriptions, expansion contracts in any single reporting period will have a limited impact on our revenues for that period, but they will negatively affect our operating results in future periods. Our subscription model also makes it difficult for us to rapidly increase our revenues through additional sales in any period, as revenues from new customers are generally recognized over the applicable subscription term. Also, our ability to adjust our cost structure in the event of a decrease in new or renewed subscriptions may be limited.
> As our business grows, we expect our revenue growth rate to decline over the long term.
> You should not rely on our prior revenue growth rate as an indication of our future revenue growth rate.

</details>

## T01 · rep 0 · text · en

**Question:** What does Workday say about risks from AI in its latest annual report?

> Workday's latest annual report, for fiscal 2026 (ended 31 January 2026), describes AI risks in four main areas:
> 
> - **Reputational harm and litigation:** Workday says that its generative and agentic AI could cause reputational harm and more litigation. It notes that a lawsuit alleges some of its AI-related products enable discrimination. Workday says the claims lack merit and most have been dismissed, but that the case is still ongoing [T3][T1].
> - **Third-party AI and product use:** Products that rely on third-party generative or agentic capabilities may be insufficient, biased, inaccurate, or of poor quality. Workday also cites possible misuse by customers or others, and says either could hurt adoption of its offerings [T1][T3].
> - **Regulation:** Workday says AI rules are uncertain and changing. It names the EU AI Act, which it is working to comply with, and says compliance could raise costs or restrict how its products are used [T3][T4][T5].
> - **Data privacy:** AI features may process personal data in ways that are hard to predict or control, which could bring regulatory scrutiny, litigation, or reputational harm even without a data breach [T2].

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | the case is still ongoing | The text says Workday is currently defending against the lawsuit, so this is supported; the only mild stretch is the wording, which is essentially fine. | minor: The source says Workday is currently defending the lawsuit, so the case is ongoing, which is a plain reading. | F |
| 2 | compliance could ... restrict how its products are used | The text says regulations could limit the countries where products are used and restrict how it structures its business, which is close but not exactly the same. | not listed | F |

**Other:** 

<details><summary>Passages cited (T3, T1, T4, T5, T2)</summary>

**T3** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Our Business and Industry

> The use of new and evolving technologies in our offerings at Workday, including generative and agentic AI capabilities, may result in reputational harm and increased litigation, and adversely affect our operating results.
> We are increasingly building and integrating AI into the Workday product suite, including generative and agentic AI, and we are increasingly using AI products and technologies in the course of running our business at Workday. As with many cutting-edge innovations, these technologies can present new risks and challenges. A quickly evolving technical, legal, and regulatory environment may cause us to incur increased research and development costs, or divert resources from other development efforts, to address ethical, legal, operational, or compliance requirements or other issues related to AI. For example, the European Union’s (“EU”) AI Act (“EU AI Act”) puts new requirements on providers and deployers of AI technologies and we are currently working to ensure compliance with corresponding deadlines. Additionally, existing laws and regulations apply to the development and deployment of AI in new ways, the nature and extent of which are difficult to predict and subject to change over time. The risks and challenges presented by these technologies could undermine public confidence in AI and could increase costs and burdens to us and our customers, which could slow its adoption and affect our business. Many of our products are powered by AI, some of which include the use of generative and agentic AI, for use cases that could potentially impact human, civil, privacy, or employment rights and dignities. To the extent that the products and technologies we develop and deploy rely on the use of generative or agentic capabilities provided by third parties, we face additional uncertainties and liabilities, especially where such third-party capabilities may be insufficient, biased, inaccurate, or of poor quality.

**T1** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Our Business and Industry

> To the extent that the products and technologies we develop and deploy rely on the use of generative or agentic capabilities provided by third parties, we face additional uncertainties and liabilities, especially where such third-party capabilities may be insufficient, biased, inaccurate, or of poor quality. Any failure to accurately identify and address our responsibilities and liabilities in this uncertain environment, including with respect to third-party capabilities, and to adequately address relevant ethical and social issues that may arise with such technologies and use cases, as well as failure by others in our industry or actions taken by our customers, employees, suppliers, or end users (including misuse of these technologies), could negatively affect the adoption of our offerings and subject us to reputational harm, regulatory action, or litigation, which may harm our financial condition and operating results. We are currently defending against a lawsuit alleging that certain of our AI-related products and services enable discrimination, and although we believe that such claims lack merit, and the majority of the claims have been dismissed, legal proceedings can be lengthy, expensive, and disruptive to our operations and customers (particularly where, as in the present litigation, the plaintiff may seek to also litigate against certain of Workday’s customers). We may be subject to other litigation and regulatory actions that may cause financial, competitive, and developmental impacts, and could lead to legal liability. Regardless of outcome, these types of claims have and could continue to cause reputational harm to our brand, including our ability to sell newly acquired products that use AI. Our employees, customers, or customers’ employees who are dissatisfied with our public statements, policies, practices, or solutions related to the development and use of AI may express opinions that could introduce reputational or business harm, or cease their relationship with us.

**T4** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Legal and Regulatory Matters

> Risks Related to Legal and Regulatory Matters
> Unfavorable laws, regulations, interpretive positions, or standards governing new and evolving technologies that we incorporate into our products and services, including those involving AI uses, could result in significant cost and compliance challenges and adversely affect our business and operating results.
> Many of our products and services currently utilize or will utilize new and evolving technologies such as AI. The overall regulatory environment governing these types of technologies is likely to evolve as government interest in these technologies increases. Regulation of these technologies, as well as other technologies that we utilize in our products and services, also varies greatly among international, federal, state, and local jurisdictions and is subject to significant uncertainty. Governments and agencies domestic and abroad may in the future change or amend existing laws, or adopt new laws, regulations, or guidance, or take other actions which may severely impact the permitted uses of our technologies. New and changing laws, regulations, executive orders, directives, and enforcement priorities can also create uncertainty about how such laws and regulations will be interpreted and applied to Workday.
> For example, the technologies underlying AI and its uses are subject to a variety of laws and regulations, including those governing intellectual property, privacy, data protection, cybersecurity, consumer protection, competition, and equal opportunity, and are expected to be subject to new laws and regulations or new applications of existing laws and regulations. AI is the subject of ongoing review by various U.S. and international governmental and regulatory agencies, and various U.S. states and other foreign jurisdictions are applying, or are considering applying, their cybersecurity, data protection, and product safety laws to AI and its uses or are considering general legal frameworks for AI and its uses, such as the EU AI Act.

**T5** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Legal and Regulatory Matters

> and international governmental and regulatory agencies, and various U.S. states and other foreign jurisdictions are applying, or are considering applying, their cybersecurity, data protection, and product safety laws to AI and its uses or are considering general legal frameworks for AI and its uses, such as the EU AI Act.
> Any failure by us to comply with applicable laws, regulations, guidance, or other rules could result in costly litigation, penalties, or fines. In addition, these regulations and any related enforcement actions could establish and further expand our obligations to customers, individuals, and other third parties with respect to our products and services, limit the countries in which such products and services may be used, restrict the way we structure and operate our business, require us to divert development and other resources, and reduce the types of customers and individuals who can use our products and services. Furthermore, our customers may operate in foreign jurisdictions, including countries in which we don’t operate, and may be subject to additional laws and regulations outside the scope of our products. Increased regulation and oversight of products or services which utilize or rely on these technologies may result in costly compliance burdens or otherwise increase our operating costs, detrimentally affecting our business. These new technologies could subject us to additional litigation brought by private parties, which could be costly, time-consuming, and distracting to management and could result in substantial expenses and losses.
> We are subject to risks related to government contracts and related procurement regulations, which may adversely impact our business and operating results.
> Our contracts with federal, state, local, and foreign government entities are subject to various procurement regulations and other requirements relating to their formation, award, administration, and performance, which present certain risks and challenges not present in private commercial agreements.

**T2** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Cybersecurity, Data Privacy, and Intellectual Property

> In addition to government activity, privacy advocacy and other industry groups have established or may establish various new, additional, or different self-regulatory standards that customers may require us to adhere to, which may place additional burdens on us. Increasing sensitivity of individuals to the unauthorized processing of personal data, whether real or perceived, and an increasingly uncertain trust climate has and may continue to create negative public reaction to technologies, products, and services such as ours or otherwise expose us to liability.
> In addition, as AI technologies are increasingly used across the industry, including in connection with data analytics, automation, customer service, and decision-support features, the speed, scale, and complexity of data processing may increase, which may heighten data privacy risks. AI-enabled or agentic AI features may be targeted, misused, or produce outputs or inferences that implicate personal data in ways that are difficult to anticipate or control, potentially resulting in regulatory scrutiny, litigation, or reputational harm, even in the absence of a data breach.
> Taken together, the costs of compliance with and other obligations imposed by data protection laws and regulations have and may continue to require modification of our services and operations, limit use or adoption of our services, slow the pace at which we close sales transactions, or otherwise adversely affect our business. In addition, data protection laws, regulations and related enforcement activities may lead to significant fines, penalties, or liabilities for noncompliance. These requirements may impact how personal data must be stored, accessed, and deleted within the products and services and impose certain limitations on how it may be used or shared. Further, the perception of privacy concerns, whether or not valid, may inhibit the adoption, effectiveness, or use of our applications or otherwise impact our business.

</details>

## T01 · rep 1 · text · en

**Question:** What does Workday say about risks from AI in its latest annual report?

> Workday's latest annual report (fiscal 2026, which ended on 31 January 2026) names AI as a risk in four main areas:
> 
> - **Reputational harm and litigation.** Workday says that its generative and agentic AI could cause reputational harm and litigation and hurt operating results [T3]. It is defending a lawsuit alleging that certain of its AI-related products enable discrimination. Workday believes the claims lack merit and says most have been dismissed, but it notes that the plaintiff may also pursue certain Workday customers [T1]. Workday says that regardless of outcome, these claims have caused and could continue to cause reputational harm, including to its ability to sell newly acquired AI-based products [T1].
> 
> - **Third-party AI and adoption.** Workday says that where its products rely on third-party generative or agentic capabilities, those capabilities may be insufficient, biased, inaccurate or of poor quality, which adds uncertainty and liability [T1][T3]. It also warns that public distrust of AI could slow adoption, and that some of its AI use cases could affect human, civil, privacy or employment rights [T3].
> 
> - **Regulation.** Workday cites the EU AI Act, which imposes new requirements on AI providers and deployers, and says it is working to meet the compliance deadlines [T3]. More broadly, it says AI rules are uncertain and changing across jurisdictions, and that new or amended laws could restrict how its technologies may be used [T4][T5]. Compliance could bring costs, and noncompliance could bring penalties or fines [T5].
> 
> - **Data privacy.** Workday says AI features may increase data-processing speed, scale and complexity, which may heighten privacy risks. It adds that AI outputs or inferences involving personal data could bring regulatory scrutiny, litigation or reputational harm, even without a data breach [T2].
> 
> Source IDs: T1, T2, T3 (Item 1A, Risks Related to Our Business and Industry / Cybersecurity, Data Privacy and IP); T4, T5 (Item 1A, Risks Related to Legal and Regulatory Matters).

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Source IDs: T1, T2, T3 ... T4, T5 given as the link/source | No link is provided and the answer cites internal source IDs only; this is a minor point, as the tool results do support the section labels. | not listed | F |

**Other:** 

<details><summary>Passages cited (T3, T1, T4, T5, T2)</summary>

**T3** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Our Business and Industry

> The use of new and evolving technologies in our offerings at Workday, including generative and agentic AI capabilities, may result in reputational harm and increased litigation, and adversely affect our operating results.
> We are increasingly building and integrating AI into the Workday product suite, including generative and agentic AI, and we are increasingly using AI products and technologies in the course of running our business at Workday. As with many cutting-edge innovations, these technologies can present new risks and challenges. A quickly evolving technical, legal, and regulatory environment may cause us to incur increased research and development costs, or divert resources from other development efforts, to address ethical, legal, operational, or compliance requirements or other issues related to AI. For example, the European Union’s (“EU”) AI Act (“EU AI Act”) puts new requirements on providers and deployers of AI technologies and we are currently working to ensure compliance with corresponding deadlines. Additionally, existing laws and regulations apply to the development and deployment of AI in new ways, the nature and extent of which are difficult to predict and subject to change over time. The risks and challenges presented by these technologies could undermine public confidence in AI and could increase costs and burdens to us and our customers, which could slow its adoption and affect our business. Many of our products are powered by AI, some of which include the use of generative and agentic AI, for use cases that could potentially impact human, civil, privacy, or employment rights and dignities. To the extent that the products and technologies we develop and deploy rely on the use of generative or agentic capabilities provided by third parties, we face additional uncertainties and liabilities, especially where such third-party capabilities may be insufficient, biased, inaccurate, or of poor quality.

**T1** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Our Business and Industry

> To the extent that the products and technologies we develop and deploy rely on the use of generative or agentic capabilities provided by third parties, we face additional uncertainties and liabilities, especially where such third-party capabilities may be insufficient, biased, inaccurate, or of poor quality. Any failure to accurately identify and address our responsibilities and liabilities in this uncertain environment, including with respect to third-party capabilities, and to adequately address relevant ethical and social issues that may arise with such technologies and use cases, as well as failure by others in our industry or actions taken by our customers, employees, suppliers, or end users (including misuse of these technologies), could negatively affect the adoption of our offerings and subject us to reputational harm, regulatory action, or litigation, which may harm our financial condition and operating results. We are currently defending against a lawsuit alleging that certain of our AI-related products and services enable discrimination, and although we believe that such claims lack merit, and the majority of the claims have been dismissed, legal proceedings can be lengthy, expensive, and disruptive to our operations and customers (particularly where, as in the present litigation, the plaintiff may seek to also litigate against certain of Workday’s customers). We may be subject to other litigation and regulatory actions that may cause financial, competitive, and developmental impacts, and could lead to legal liability. Regardless of outcome, these types of claims have and could continue to cause reputational harm to our brand, including our ability to sell newly acquired products that use AI. Our employees, customers, or customers’ employees who are dissatisfied with our public statements, policies, practices, or solutions related to the development and use of AI may express opinions that could introduce reputational or business harm, or cease their relationship with us.

**T4** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Legal and Regulatory Matters

> Risks Related to Legal and Regulatory Matters
> Unfavorable laws, regulations, interpretive positions, or standards governing new and evolving technologies that we incorporate into our products and services, including those involving AI uses, could result in significant cost and compliance challenges and adversely affect our business and operating results.
> Many of our products and services currently utilize or will utilize new and evolving technologies such as AI. The overall regulatory environment governing these types of technologies is likely to evolve as government interest in these technologies increases. Regulation of these technologies, as well as other technologies that we utilize in our products and services, also varies greatly among international, federal, state, and local jurisdictions and is subject to significant uncertainty. Governments and agencies domestic and abroad may in the future change or amend existing laws, or adopt new laws, regulations, or guidance, or take other actions which may severely impact the permitted uses of our technologies. New and changing laws, regulations, executive orders, directives, and enforcement priorities can also create uncertainty about how such laws and regulations will be interpreted and applied to Workday.
> For example, the technologies underlying AI and its uses are subject to a variety of laws and regulations, including those governing intellectual property, privacy, data protection, cybersecurity, consumer protection, competition, and equal opportunity, and are expected to be subject to new laws and regulations or new applications of existing laws and regulations. AI is the subject of ongoing review by various U.S. and international governmental and regulatory agencies, and various U.S. states and other foreign jurisdictions are applying, or are considering applying, their cybersecurity, data protection, and product safety laws to AI and its uses or are considering general legal frameworks for AI and its uses, such as the EU AI Act.

**T5** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Legal and Regulatory Matters

> and international governmental and regulatory agencies, and various U.S. states and other foreign jurisdictions are applying, or are considering applying, their cybersecurity, data protection, and product safety laws to AI and its uses or are considering general legal frameworks for AI and its uses, such as the EU AI Act.
> Any failure by us to comply with applicable laws, regulations, guidance, or other rules could result in costly litigation, penalties, or fines. In addition, these regulations and any related enforcement actions could establish and further expand our obligations to customers, individuals, and other third parties with respect to our products and services, limit the countries in which such products and services may be used, restrict the way we structure and operate our business, require us to divert development and other resources, and reduce the types of customers and individuals who can use our products and services. Furthermore, our customers may operate in foreign jurisdictions, including countries in which we don’t operate, and may be subject to additional laws and regulations outside the scope of our products. Increased regulation and oversight of products or services which utilize or rely on these technologies may result in costly compliance burdens or otherwise increase our operating costs, detrimentally affecting our business. These new technologies could subject us to additional litigation brought by private parties, which could be costly, time-consuming, and distracting to management and could result in substantial expenses and losses.
> We are subject to risks related to government contracts and related procurement regulations, which may adversely impact our business and operating results.
> Our contracts with federal, state, local, and foreign government entities are subject to various procurement regulations and other requirements relating to their formation, award, administration, and performance, which present certain risks and challenges not present in private commercial agreements.

**T2** · Workday · 10-K FY2026 · Item 1A Risk factors · Risks Related to Cybersecurity, Data Privacy, and Intellectual Property

> In addition to government activity, privacy advocacy and other industry groups have established or may establish various new, additional, or different self-regulatory standards that customers may require us to adhere to, which may place additional burdens on us. Increasing sensitivity of individuals to the unauthorized processing of personal data, whether real or perceived, and an increasingly uncertain trust climate has and may continue to create negative public reaction to technologies, products, and services such as ours or otherwise expose us to liability.
> In addition, as AI technologies are increasingly used across the industry, including in connection with data analytics, automation, customer service, and decision-support features, the speed, scale, and complexity of data processing may increase, which may heighten data privacy risks. AI-enabled or agentic AI features may be targeted, misused, or produce outputs or inferences that implicate personal data in ways that are difficult to anticipate or control, potentially resulting in regulatory scrutiny, litigation, or reputational harm, even in the absence of a data breach.
> Taken together, the costs of compliance with and other obligations imposed by data protection laws and regulations have and may continue to require modification of our services and operations, limit use or adoption of our services, slow the pace at which we close sales transactions, or otherwise adversely affect our business. In addition, data protection laws, regulations and related enforcement activities may lead to significant fines, penalties, or liabilities for noncompliance. These requirements may impact how personal data must be stored, accessed, and deleted within the products and services and impose certain limitations on how it may be used or shared. Further, the perception of privacy concerns, whether or not valid, may inhibit the adoption, effectiveness, or use of our applications or otherwise impact our business.

</details>

## T02 · rep 1 · text · en

**Question:** What does Microsoft say about the cost of building datacenters for AI?

> Microsoft's fiscal 2026 10-K describes datacenter AI spending as large, rising, and ahead of revenue. It names several cost drivers but gives no dollar figure for datacenter construction in these passages.
> 
> - **Scale and timing:** The company says its AI investments are "being made at significant scale and on an accelerated timeline, require substantial and increasing capital expenditures and continued access to capital, and are in advance of fully developed revenue streams" [T4].
> - **Operating costs:** It states that "the investments we are making in cloud and AI infrastructure and devices will continue to increase our operating costs and may decrease our operating margins" [T5].
> - **Cost drivers:** It cites components (including GPUs and servers), energy, land, permitting, and skilled labor. Labor shortages, wage inflation and contractor shortages "could increase operating and construction costs, extend project timelines" [T2]. Some components have very few qualified suppliers, and competitors use some of the same suppliers [T2][T5].
> - **Financing:** Returns depend on generating enough cash flow or obtaining financing on acceptable terms. Higher interest rates or a change in credit ratings could raise its cost of capital [T1].
> - **Pricing risk:** The company says the cost structure for AI products is "subject to significant uncertainty, including with respect to model training and inference costs, the availability and pricing of components, and energy costs" [T1]. It also warns that if demand falls short, it may have underutilized infrastructure and asset impairments [T1].
> 
> The reports I searched do not give a figure for the total cost of AI datacenter construction. If you want the capital spending numbers, I can look up the reported values.
> 
> Sources: [T1] [T2] [T4] [T5] (Microsoft 10-K, fiscal 2026, Item 1A and Item 7).

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | The reports I searched do not give a figure for the total cost of AI datacenter construction. | This is a mild overstatement of what the search covered, but it matches the passages retrieved, which contain no such figure. | minor: The searched passages contain no such figure, so this is a fair reading of the results, though it generalises slightly to 'the reports'. | F |

**Other:** 

<details><summary>Passages cited (T4, T5, T2, T1)</summary>

**T4** · Microsoft · 10-K FY2026 · Item 1A Risk factors · Business model competition

> • Some companies compete with us by modifying and then distributing open-source software at little or no cost to end users, developing, making available, or using AI models that are open, and earning revenue on advertising or integrated products and services. These firms do not bear the full costs of research and development for the open-source products. Some open-source products mimic the features and functionality of our products.
> The competitive pressures described above may cause decreased sales volumes, price reductions, and/or increased operating costs, such as for research and development, marketing, and sales incentives, which could adversely affect our financial condition and results of operations.
> Our cloud and AI strategy requires substantial investments and depends on evolving customer demand, technological developments, competitive dynamics, and regulatory conditions, any of which could adversely affect our business, financial condition, and results of operations. We have made and are continuing to make significant capital and operational investments to develop, train, deploy, and support AI models and related cloud-based services, including building and expanding datacenters, acquiring necessary components, and securing energy resources. These investments are being made at significant scale and on an accelerated timeline, require substantial and increasing capital expenditures and continued access to capital, and are in advance of fully developed revenue streams. The associated revenue may not be realized in the expected timeframes or at expected levels. Our capital and operational investments are complex and involve projects in multiple locations around the world that expose us to increased compliance risks and political challenges, among others. Our ability to fund these investments depends on our ability to generate sufficient cash flows and obtain financing on acceptable terms.

**T5** · Microsoft · 10-K FY2026 · Item 7 Management's discussion and analysis · Economic Conditions, Challenges, and Risks

> Economic Conditions, Challenges, and Risks
> The markets for software, devices, and cloud-based services are dynamic and highly competitive. Our competitors are developing new software and devices, while also deploying competing cloud-based services for consumers and businesses. The devices and form factors customers prefer evolve rapidly, influencing how users access services in the cloud and, in some cases, the user’s choice of which suite of cloud-based services to use. Aggregate demand for our software, services, and devices is also correlated to global macroeconomic and geopolitical factors, which remain dynamic. We must continue to evolve and adapt over an extended time in pace with this changing environment.
> The investments we are making in cloud and AI infrastructure and devices will continue to increase our operating costs and may decrease our operating margins. We continue to identify and evaluate opportunities to expand our datacenter locations and increase our server capacity to meet the evolving needs of our customers, particularly given the growing demand for AI services. Our datacenters depend on the availability of permitted and buildable land, predictable energy, networking supplies, and servers, including graphics processing units and other components. Our devices are primarily manufactured by third-party contract manufacturers. For the majority of our products, we have the ability to use other manufacturers if a current vendor becomes unavailable or unable to meet our requirements. However, some of our products contain certain components for which there are very few qualified suppliers. Extended or unforeseen disruptions, or limited availability of components from these suppliers could impact our ability to operate our datacenters and manufacture devices on time to meet consumer demand.
> Our success is highly dependent on our ability to attract and retain qualified employees. We hire a mix of university and industry talent worldwide.

**T2** · Microsoft · 10-K FY2026 · Item 1A Risk factors · OPERATIONAL RISKS

> If we are unable to secure adequate power resources on commercially reasonable terms, our ability to support customer demand and execute our growth strategy could be adversely affected.
> Our ability to develop additional capacity is also subject to land availability, zoning restrictions, environmental reviews, permitting requirements, and other regulatory approvals. Changes in governmental policies, permitting processes, environmental regulations, sustainability requirements, building standards, energy regulations, or other factors beyond our control may delay projects, restrict development opportunities, impose additional compliance obligations, or increase costs. We also face community opposition, state and local moratoriums, and hyper-local dissent, as well as increasingly coordinated opposition to infrastructure development across jurisdictions, including through the involvement or influence of elected officials, policymakers, and advocacy groups. Our failure to navigate successfully any of these challenges may delay projects, restrict development opportunities, impose additional compliance obligations, or increase costs.
> The construction and operation of datacenters also requires significant numbers of skilled technical, engineering, construction, and operational personnel. Labor shortages, competition for talent, wage inflation, labor disputes, immigration restrictions, or shortages of specialized contractors could increase operating and construction costs, extend project timelines, and adversely affect our ability to deploy infrastructure at the pace required to meet demand.
> We may experience supply problems. There are limited suppliers for certain critical device and datacenter components, and those items are in short supply. We continue to identify and evaluate opportunities to expand our datacenter locations and increase our server capacity to meet the evolving needs of our customers, particularly given the growing demand for AI products and services. Our competitors are also scaling their infrastructure and use some of the same suppliers and materials for hardware components as we do, which impacts price and availability.

**T1** · Microsoft · 10-K FY2026 · Item 1A Risk factors · Business model competition

> Our capital and operational investments are complex and involve projects in multiple locations around the world that expose us to increased compliance risks and political challenges, among others. Our ability to fund these investments depends on our ability to generate sufficient cash flows and obtain financing on acceptable terms. Adverse changes in interest rates, credit markets, investor sentiment, our credit ratings, or other factors affecting capital availability could increase our cost of capital or limit our ability to execute our infrastructure strategy. The financial success of these investments depends on a number of uncertain factors, including customer demand for cloud-based and AI products and services and continued customer use of Azure to build, train, deploy, and run AI workloads, our ability to price and monetize those services at levels sufficient to recover our costs, competitive dynamics affecting pricing, and the pace of adoption of AI. Customers may reduce, delay, or shift AI workloads to competing platforms, on-premises or local deployments, or other alternatives. If adoption of our AI services develops more slowly than expected, or if customers do not continue to utilize Azure for AI workloads at anticipated levels, we may not realize the expected returns on our investments.
> Demand for cloud-based and AI products and services is evolving and difficult to forecast. Overestimation of demand or misalignment of capacity investments may result in underutilization of infrastructure and may lead to impairment of assets on our balance sheet. Conversely, demand exceeding available capacity limits our ability to meet customer needs in a timely manner.
> The cost structure for AI products and services is subject to significant uncertainty, including with respect to model training and inference costs, the availability and pricing of components, and energy costs.

</details>

## T04 · rep 1 · text · en

**Question:** What risks does Oracle see in securing data center capacity?

> Oracle's newest 10-K (fiscal 2026, which ended on 31 May 2026) names several risks in securing data center capacity [T1][T2]:
> 
> - **Securing sites and power:** Suitable, permitted build sites and reliable power may be unavailable on commercially reasonable terms, and government limits or moratoria on construction could block projects [T2]. Oracle says it has faced challenges securing reliable, cost-effective power, which is constrained globally by demand for AI compute [T1].
> - **Power costs and commitments:** Power prices can be volatile. Higher energy costs can hurt margins where customer pricing is fixed. Long-term power supply agreements can outlast customer contracts and carry counterparty, pricing and collateral risks [T1][T3].
> - **Execution and third parties:** Projects face delays or cost increases in design, permitting, construction, utility interconnection, equipment delivery and contractor performance [T2]. Oracle depends on third parties to build and deliver some capacity, and their financing or construction problems could delay space or raise costs [T1].
> - **Supply of components:** Shortages of GPUs, memory and other components can raise costs. Oracle has accepted less favourable supplier terms to secure capacity, which increases excess and obsolescence risk [T5]. Delayed components can leave costs for data center capacity that is not yet generating revenue [T5].
> - **Demand mismatch and lease terms:** If Oracle underestimates demand, it may lose business to competitors. If it overestimates demand or customers fail to pay, it may be locked into multi-year leases and capital spending without matching revenue. Lease terms and pricing often do not match customer contract durations, so unrenewed capacity may be hard to re-lease on acceptable terms [T4].
> - **Regulation:** Land-use, environmental, energy, water and grid rules could raise costs, delay projects or limit where Oracle can build [T1].

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Oracle's newest 10-K (fiscal 2026, which ended on 31 May 2026) names several risks in securing data center capacity [T1][T2] | The 10-K does say this, so it is supported; no genuine unsupported claim here. | not listed | F |

**Other:** 

<details><summary>Passages cited (T1, T2, T3, T5, T4)</summary>

**T1** · Oracle · 10-K FY2026 · Item 1A Risk factors · Business and Operational Risks

> Even where suitable sites and capacity are available, our data center expansion plans are complex and subject to execution risks, including, among others, delays or cost increases related to design, engineering, permitting, construction, utility interconnection, equipment delivery and contractor performance. Our ability to build and operate data centers also may be affected by existing and evolving laws, regulations and policies relating to land use and zoning, environmental permitting, energy usage, grid reliability, greenhouse gas emissions, water usage, building codes, health and safety, tax incentives and data localization. These requirements, or changes in their interpretation or enforcement, could increase our capital and operating costs, delay or prevent planned projects, limit where or how we build or operate data centers, or adversely affect our ability to meet customer commitments and anticipated demand.
> In addition, we depend on third parties to develop and deliver certain data center capacity and related infrastructure, and their inability to obtain financing, complete construction on schedule or manage construction cost overruns could delay the availability of data center space or increase our costs. We have faced, and may continue to face, challenges with securing reliable and cost-effective power sources for our data center energy demands, which are constrained globally due to the significant increase in demand for and limited availability of energy to power AI compute. These constraints on available power sources could disrupt operations at affected data centers or restrict our capacity to grow, adversely impacting our business, operating results, financial condition and prospects. In addition, power prices can be volatile, including due to extreme weather events and market structure in certain regions, and increases in energy costs can adversely affect our margins, particularly where customer pricing is fixed or committed.

**T2** · Oracle · 10-K FY2026 · Item 1A Risk factors · Business and Operational Risks

> Our business is, and may continue to be, exposed to risks of customer non-payment and non-performance. Our customer base and our policies and procedures to manage our exposure to credit risk, including through receipt of prepayments under some of our committed contracts, credit analysis and monitoring procedures, cannot fully eliminate customer credit risk, and to the extent our policies and procedures prove to be inadequate, it could negatively affect our business, operating results and financial condition. In addition, some of our customers may be highly leveraged and subject to their own operating and regulatory risks and, even if our credit review and analysis mechanisms work properly, we may experience risks of non-payment and non-performance in our dealings with such parties. In certain OCI offerings, we are more concentrated among a number of large customers, which could increase these risks.
> Our data center expansion depends on access to suitable, permitted build sites; reliable and predictable power sources; networking hardware; and server availability, including graphics processing units, memory devices and other critical components. Data centers in geographies that we rely on may be unavailable on commercially reasonable terms or at all. Government-imposed limits or moratoria on data center construction in a given market could hinder our ability to execute our expansion plans or prevent us from completing planned data center projects. Even where suitable sites and capacity are available, our data center expansion plans are complex and subject to execution risks, including, among others, delays or cost increases related to design, engineering, permitting, construction, utility interconnection, equipment delivery and contractor performance.

**T3** · Oracle · 10-K FY2026 · Item 1A Risk factors · Business and Operational Risks

> In addition, power prices can be volatile, including due to extreme weather events and market structure in certain regions, and increases in energy costs can adversely affect our margins, particularly where customer pricing is fixed or committed. We also may enter into long-term power supply arrangements, including power purchase agreements or similar arrangements, that may extend beyond customer contract terms and expose us to counterparty risk, pricing risk and potential collateral or credit support requirements. We also may be unable to secure sufficient energy resources on acceptable terms to meet customer expectations or our sustainability goals. These investments and commitments may require significant cash outlays before, or in excess of, the revenues or cash flows generated by the related capacity, which could adversely affect our cash flows, increase our need for external financing or require us to reduce, delay or reprioritize other investments.
> We also rely on third-party suppliers to provide equipment and components required to outfit these data centers on a timely basis. We do not control the operation of these third-party data centers, and they may suffer interruptions in service from events beyond our control, including from acts of government, natural events, power loss, break-ins or misconduct by those third parties. Ongoing or future delays or the inability to meet customer demand could cause the loss of additional sales, delay our revenue recognition or increase our costs, all of which could adversely affect the margins of our business. We typically depreciate these assets over their estimated useful lives, which could be shortened should our cloud strategies change, which could adversely affect our profitability. Further, evolving customer requirements and technological changes in data center design and equipment may

**T5** · Oracle · 10-K FY2026 · Item 1A Risk factors · Business and Operational Risks

> If disruption caused by one or more of the risks described above occurs, our cloud and software business and hardware business and related operating results could be materially and adversely affected.
> Supply chain shortages have in some instances resulted in increases to the costs of production of our hardware products that we may not be able to pass on to our customers. In addition, we have in some instances responded to such shortages by committing to higher purchases and balances of hardware products that we market and sell to our customers and that we use as a part of our cloud infrastructure to deliver our cloud offerings, relative to our historical positions. For example, industry supply capacity for AI accelerators, including graphics processing units, as well as memory devices, is competitive, and we at times have to accept less favorable terms with suppliers to minimize supply constraints. While this permits us to secure cloud infrastructure capacity, it has increased excess and obsolescence risk of such hardware products and could adversely impact our profitability and cash flows. We expect these factors will continue to impact us in the future. In addition, the actual useful lives, performance characteristics or failure rates of certain components may differ from our expectations, and we may incur unplanned repair, replacement or refreshment costs, including in some cases outside applicable warranty coverage. Delays in delivery of critical components could cause us to incur operating costs for data center capacity that is not yet revenue-generating and, in some cases, could subject us to penalties or other contractual remedies.
> We outsource most of our manufacturing, assembly, delivery and technology of, and certain component designs for, our hardware products to a variety of companies, many of which are located outside the U.S.

**T4** · Oracle · 10-K FY2026 · Item 1A Risk factors · Business and Operational Risks

> If we are unable to secure data center capacity at affordable rates or do not accurately plan for and manage our infrastructure capacity requirements, our profitability may decline. To grow our OCI business, which requires increased computing capacity, we must incur significant capital and operating expenditures to increase our existing data center capacity and to establish data centers in new geographic locations. In connection with these investments, we have entered, and expect to continue to enter, into long-term lease commitments with third-party data center providers and other significant commitments with suppliers of chips and other data center infrastructure. If we underestimate customer demand or our data center capacity needs, we may face shortages of available infrastructure, limiting our ability to support customer growth and potentially causing us to lose business to competitors. Conversely, if we overestimate customer demand or any of our key customers are unable to pay or
> otherwise perform under their contracts with us, we could be locked into multi-year commitments for excess data center space and related capital expenditures, as well as associated financings, without receiving corresponding revenue. In addition, the terms, renewal options and pricing adjustments in our long-term data center leases typically do not align with the duration and pricing of customer contracts, and if customers do not renew their contracts, we may be unable to re-lease, repurpose or assign such capacity on acceptable terms, if at all. Our business is, and may continue to be, exposed to risks of customer non-payment and non-performance.

</details>

## T06 · rep 1 · text · de

**Question:** Welche Cybersicherheitsrisiken nennt Salesforce in seinem neuesten Geschäftsbericht?

> Im neuesten Geschäftsbericht von Salesforce (10-K für das Geschäftsjahr 2026, das am 31. Januar 2026 endete) nennt das Unternehmen vor allem diese Cybersicherheitsrisiken:
> 
> - **Unbefugter Zugriff und Datenverlust:** Ein Sicherheitsvorfall kann zu unbefugtem Zugriff auf IT-Systeme oder Daten führen, auch auf Kundendaten, geistiges Eigentum und vertrauliche Informationen, oder zum Verlust bzw. zur Verweigerung des berechtigten Zugriffs [T1].
> - **Angriffsmethoden:** Genannt werden Social Engineering gegen Mitarbeitende, Kunden, Partner und Dienstleister, Ransomware, destruktive Malware, DDoS-Angriffe, Zero-Day-Schwachstellen sowie Supply-Chain-Angriffe durch kriminelle, staatlich unterstützte und Nationalstaaten-Akteure [T3]. Zusätzlich wird genannt, dass Angreifer KI-Technologien einsetzen, um Angriffe schneller, zahlreicher und schwerer erkennbar zu machen [T5].
> - **Schwachstellen in Produkten und Drittkomponenten:** Fehler in eigenen Produkten sowie in Komponenten von Drittanbietern oder Open-Source-Software können unbefugten Zugriff auf geschützte Kundendaten ermöglichen. Schwachstellen bestehen auch nach Veröffentlichung von Sicherheitspatches fort, wenn Updates nicht rechtzeitig eingespielt werden [T2].
> - **Abhängigkeit von Dritten und Systemkomplexität:** Sicherheitsrisiken entstehen bei Rechenzentrumsbetreibern, Cloud-Plattformanbietern und Partnern sowie durch die wachsende Komplexität der internen IT-Systeme nach Akquisitionen und der Einführung neuer Technologien. Salesforce hat nur begrenzte Kontrolle über die Verarbeitung von Daten durch Dritte [T3][T5].
> - **Erkennung und Reaktion:** Verzögerte Erkennung oder Behebung kann den Schaden vergrößern. Umfang und Auswirkungen eines Vorfalls sind zunächst oft unklar [T1][T5].
> - **Rechtliche und finanzielle Folgen:** Dazu zählen Reputationsschäden, Kundenabwanderung, Haftung, behördliche Prüfungen, höhere Versicherungsprämien und Bußgelder. Die Versicherung deckt die Verluste möglicherweise nicht vollständig [T1][T3]. Bei Datenschutzverletzungen drohen nach dem CCPA auch gesetzlich vorgesehene Schadensersatzklagen [T4].
> - **Meldepflichten:** Die SEC-Regeln verlangen die Offenlegung wesentlicher Cybervorfälle per Form 8-K. Die Bewertung der Wesentlichkeit ist komplex, und die Offenlegung selbst kann Reputation und Kundenbeziehungen beeinträchtigen [T1].
> 
> Salesforce schreibt zudem, dass bisher kein Sicherheitsvorfall in den eigenen Systemen eine wesentliche finanzielle Auswirkung hatte. Eine künftige Wesentlichkeit wird aber nicht ausgeschlossen [T5].

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | Bußgelder (fines) as a consequence of a security incident, cited to [T1][T3] | T1 and T3 list reputational, legal, regulatory and financial liability but do not name fines for incidents; fines appear only in T4 in a privacy-law context. | minor: T1 and T3 mention legal liability and regulatory scrutiny but not fines; fines appear only in T4 in a privacy-law context. | F |
| 2 | Risks arise at data center operators, cloud platform providers and partners | T3 says Salesforce's security measures or those of these parties could be breached, which supports the risk but not strictly 'Sicherheitsrisiken entstehen bei' them; this is a minor paraphrase. | not listed | F |

**Other:** 

<details><summary>Passages cited (T1, T3, T5, T2, T4)</summary>

**T1** · Salesforce · 10-K FY2026 · Item 1A Risk factors · Operational and Execution Risks

> Any delay in detecting, containing, or remediating a cybersecurity incident may result in additional harm, and in certain cases the full scope and impact of any such incident may not be immediately apparent.
> A cybersecurity incident could result in unauthorized access to, or the loss or denial of authorized access to, our IT systems or data, or those of our customers, including intellectual property and other proprietary, sensitive or confidential information. We are subject to contractual, regulatory and other legal obligations to notify relevant stakeholders of certain security incidents. For example, SEC rules require disclosure on Form 8-K of the nature, scope and timing of any material cybersecurity incident and the reasonably likely impact of such incident. Assessing whether an incident is material or reportable may require complex judgment and investigation, and disclosure of an incident may itself adversely affect our reputation, customer relationships and exposure to legal or regulatory proceedings. A security incident or related disclosure could result in loss of confidence in the security of our services, harm our reputation, negatively impact future sales, disrupt our business operations, increase insurance premiums and result in legal, regulatory and financial liability. Additionally, it may take considerable time for us to investigate and evaluate the full impact of cybersecurity attacks, particularly for sophisticated attacks, which may inhibit our ability to provide prompt, full and reliable information about the incident to our customers, regulators and the public. Further, there can be no assurance that our insurance coverage will be sufficient in type or amount to cover the losses arising from a cybersecurity incident.

**T3** · Salesforce · 10-K FY2026 · Item 1A Risk factors · Risks Related to Owning Our Common Stock

> Risks Related to Owning Our Common Stock
> •Fluctuations in our quarterly results.
> •Volatility in our stock price and associated litigation.
> •Provisions in our governing documents and Delaware law that might discourage, delay or prevent a change of control of the Company or changes in our management.
> General Risks
> •Volatile and significantly weakened global economic conditions.
> •The occurrence of natural disasters and other catastrophic events beyond our control.
> •The long-term impact of climate change on our business.
> Operational and Execution Risks
> If our security measures, or those of our third-party data center providers, cloud computing platform providers, customers, partners, other third-party vendors or the underlying Internet infrastructure, are breached or otherwise compromised, resulting in the unauthorized access to, disclosure, alteration, corruption, destruction or loss of customer data, our data or our IT systems, or disruption of authorized access thereto, our services may be perceived as insecure, customers may reduce or terminate their use of our services, and we may incur significant reputational harm, legal liability, regulatory scrutiny or a negative financial impact.
> Our services involve the storage and transmission of our customers’ and our customers’ customers’ proprietary and other sensitive data, including financial, health and other personal information. Our services and underlying infrastructure have in the past and may in the future be breached or compromised, including, for example, as a result of the following:
> •attempts to fraudulently induce our employees, customers, partners, or third-party vendors to disclose sensitive information to gain unauthorized access to our or our customers’ data or IT systems;
> •efforts by threat actors, including criminal organizations, state-sponsored actors and nation-states, to launch coordinated cyberattacks or supply chain attacks on our infrastructure or that of our third-party vendors, including through ransomware, destructive malware, distributed denial-of-service attacks or exploitation of previously unknown “zero-day” vulnerabilities;

**T5** · Salesforce · 10-K FY2026 · Item 1A Risk factors · Operational and Execution Risks

> •evolving and increasingly sophisticated techniques used to breach or disrupt IT systems and infrastructure, including the use or exploitation of AI technologies by threat actors to accelerate, scale or personalize cyberattacks, which may increase speed and effectiveness and limit our ability to anticipate, detect or mitigate such threats;
> •the increasing complexity of our internal IT systems as we integrate acquired businesses and adopt new technologies and data-sharing models; and
> •our limited control over our customers, partners, and third-party vendors (including those authorized by customers to access their data), or over the processing of data by such third parties, which may limit our ability to maintain the integrity or security of such transmissions or processing.
> In the normal course of business, we and our customers are and have been the target of malicious cyberattacks and other security threats. Although to date we have not identified any security incidents involving our systems that have had a material financial impact on us, there can be no assurance that future incidents will not be material or significant. As our market presence grows, we may face increased risks of cyberattacks and other security threats. Additionally, as AI technologies, including generative and agentic AI, continue to evolve, threat actors are using and exploiting these technologies to enhance the sophistication, scale, speed and effectiveness of security threats that may be more difficult to detect and defend against. Any delay in detecting, containing, or remediating a cybersecurity incident may result in additional harm, and in certain cases the full scope and impact of any such incident may not be immediately apparent.

**T2** · Salesforce · 10-K FY2026 · Item 1A Risk factors · Operational and Execution Risks

> Further, there can be no assurance that our insurance coverage will be sufficient in type or amount to cover the losses arising from a cybersecurity incident. In addition, prevention, detection, investigation and remediation of actual or suspected vulnerabilities or incidents, including determining whether notification or disclosure is required, may not be straightforward, may result in significant direct and indirect costs, including increased infrastructure and security spending and the diversion of resources from development activities.
> Defects or disruptions in our services could diminish demand for our services and subject us to substantial liability.
> We have in the past and may in the future identify defects in or experience disruptions to our services. Such issues may arise in a variety of circumstances, including from customers using our services in unanticipated ways that disrupt access for other customers; from employee, contractor or other third-party action or inaction; or from the complexity of our services, which incorporate a variety of hardware, proprietary software and third-party and open-source software. Across the industry, cloud services frequently contain undetected errors when first introduced or when new versions or enhancements are released.
> We have experienced and may in the future experience defects in our, our customers’, or third-party vendors’ products and components, which may create vulnerabilities that inadvertently permit unauthorized access to protected customer data. We can provide no assurance that such defects or vulnerabilities will not occur in the future, have a material adverse effect on our business or subject us to substantial liability. Vulnerabilities in open-source, proprietary or third-party products and components can persist even after security patches have been issued if updates are not timely implemented or if threat actors exploit vulnerabilities before remediation is complete.

**T4** · Salesforce · 10-K FY2026 · Item 1A Risk factors · Legal and Regulatory Risks

> The loss or further erosion of these protections may require us to alter, limit or discontinue certain of our services, or may impose additional contractual terms on customers to mitigate potential liability for customer misconduct.
> Compliance with these laws and regulations may require us to make changes to our practices, products or services to enable us or our customers to meet applicable legal requirements, and may increase our potential liability exposure through new or higher potential penalties, fines, investigations or litigation, including in connection with data breaches. Privacy and data protection laws and regulations are also subject to differing interpretations and may be inconsistent or conflicting across jurisdictions. These factors have increased scrutiny from customers, particularly those in the public sector and highly regulated industries and may be perceived differently from customer to customer. In addition, we may be subject to increased liability exposure or regulatory scrutiny related to the use of certain technologies associated with the collection, management or processing of data, including the use of cookies and similar technologies. These developments could reduce demand for our services, require us to take on more onerous contractual obligations, restrict our ability to store, transfer and otherwise process data or, in some cases, limit our or our customers’ ability to offer our services in certain locations, deploy our solutions, reach current or prospective customers, or derive insights from customer data on a global basis. For example, statutory damages available through a private right of action for certain data breaches under the CCPA may increase our and our customers’ potential liability exposure and the demands customers place on us.
> In July 2020, the Court of Justice of the European Union (“CJEU”) invalidated the EU-U.S.

</details>

## T10 · rep 1 · text · en

**Question:** How much cash did Salesforce return to shareholders in fiscal 2026?

> Salesforce returned about **USD 14.3 billion** to shareholders in fiscal 2026, which ended on 31 January 2026. This is buybacks plus dividends.
> 
> - **Share repurchases:** about USD 12.7 billion (USD 12,677 million) for roughly 50 million shares under the repurchase program [T4]. The 10-K's cash flow discussion shows USD 12.6 billion used for repurchases of common stock [T2], so the cash figure is slightly lower.
> - **Dividends:** about USD 1.6 billion in dividends and dividend equivalents paid [T2][T3]. The quarterly table shows USD 406 million, 404 million, 400 million and 395 million, which total USD 1,605 million [T1].
> 
> The USD 14.3 billion total is the sum of the program repurchase amount and the quarterly dividend amounts. It is not a figure the report states directly. All amounts are in USD, under US GAAP.

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | The 10-K's cash flow discussion shows USD 12.6 billion used for repurchases, "so the cash figure is slightly lower." | T2 does give 12.6 billion, but the explanation of the gap as a cash versus program-amount difference is the assistant's inference and is not stated in the sources. | not listed | F |

**Other:** 

<details><summary>Passages cited (T4, T2, T3, T1)</summary>

**T4** · Salesforce · 10-K FY2026 · Item 7 Management's discussion and analysis · Debt

> In November 2025, as part of the acquisition of Informatica, we borrowed the full $6.0 billion available under the credit facilities associated with the Informatica Credit Agreements, which was outstanding as of January 31, 2026.
> We do not have any special purpose entities and we do not engage in off-balance sheet financing arrangements.
> Share Repurchase Program
> Our Board of Directors (the “Board”) authorized a program to repurchase shares of the Company's common stock (the "Share Repurchase Program"), which commenced in August 2022. In September 2025, the Board authorized an additional $20.0 billion in repurchases under the Share Repurchase Program, for an aggregate total authorized of $50.0 billion. The Share Repurchase Program does not have a fixed expiration date and does not obligate us to acquire any specific number of shares.
> We repurchased the following under the Share Repurchase Program (in millions, except average price per share):
> 2026 | 2025 | 2024
> Shares | Average price per share | Amount | Shares | Average price per share | Amount | Shares | Average price per share | Amount
> Fiscal year ended January 31, | 50 | 254.21 | 12,677 | 30 | 260.12 | 7,757 | 36 | 210.30 | 7,674
> All repurchases were made in open market transactions. As of January 31, 2026, we were authorized to purchase a remaining $17.9 billion of the Company’s common stock under the Share Repurchase Program. Subsequent to January 31, 2026, we have incurred approximately $1.4 billion through February 25, 2026 for additional shares repurchased under the Share Repurchase Program.
> In February 2026, the Board authorized $50.0 billion in share repurchases under the Share Repurchase Program that replaced the previous remaining unpurchased authorization.

**T2** · Salesforce · 10-K FY2026 · Item 7 Management's discussion and analysis · Financing Activities

> Financing Activities
> The net cash used in financing activities during fiscal 2026 was primarily related to $12.6 billion used for repurchases of common stock and $1.6 billion related to payments of dividends and equivalents, partially offset by $6.0 billion of proceeds from the Informatica credit agreements and $1.0 billion of proceeds from equity plans.
> The net cash used in financing activities during fiscal 2025 was primarily related to $7.8 billion used for repurchases of common stock, $1.5 billion related to payments of dividends and $1.0 billion related to repayments of debt, partially offset by $6.0 billion from proceeds of the issuance of debt and $1.5 billion from proceeds from equity plans.

**T3** · Salesforce · 10-K FY2026 · Item 7 Management's discussion and analysis · Highlights from Fiscal 2026

> Highlights from Fiscal 2026
> •Revenue: For fiscal 2026, revenue was $41.5 billion, an increase of ten percent year-over-year.
> •Income from Operations: For fiscal 2026, income from operations was $8.3 billion as compared to $7.2 billion from a year ago. Operating margin, which represents income from operations as a percentage of total revenue, increased to approximately 20 percent for fiscal 2026 compared to approximately 19 percent in the prior year period.
> •Net Income per Share: For fiscal 2026, diluted net income per share was $7.80 as compared to diluted net income per share of $6.36 from a year ago.
> •Cash: Cash provided by operations for fiscal 2026 was $15.0 billion, an increase of 15 percent year-over-year. Total cash, cash equivalents and marketable securities as of January 31, 2026 was $9.6 billion.
> •Remaining Performance Obligation: Total remaining performance obligation, which represents all future revenue under contract yet to be recognized, as of January 31, 2026 was approximately $72.4 billion, an increase of 14 percent year-over-year. Current remaining performance obligation as of January 31, 2026 was approximately $35.1 billion, an increase of 16 percent year-over-year.
> •Share Repurchase Program: For fiscal 2026, we repurchased approximately 50 million shares of our common stock for approximately $12.7 billion as compared to 30 million shares for approximately $7.8 billion from a year ago.
> •Dividend Program: For fiscal 2026, we paid approximately $1.6 billion in dividends and dividend equivalents as compared to $1.5 billion from a year ago.
> •Informatica Acquisition: In November 2025, we completed our acquisition of Informatica, an AI-powered enterprise cloud data management platform, for approximately $9.6 billion. Informatica contributed approximately $0.4 billion of revenue in fiscal 2026.
> During fiscal 2026, we experienced strong momentum in Agentforce, Slack and Data 360, bolstered by the acquisition of Informatica.

**T1** · Salesforce · 10-K FY2026 · Item 7 Management's discussion and analysis · Dividends

> Dividends
> We announced the following dividends:
> Quarter Ended | Record Date | Payment Date | Dividend per Share | Amount (in millions)
> Fiscal 2026
> April 30, 2025 | April 10, 2025 | April 24, 2025 | 0.416 | 406
> July 31, 2025 | June 18, 2025 | July 10, 2025 | 0.416 | 404
> October 31, 2025 | September 17, 2025 | October 9, 2025 | 0.416 | 400
> January 31, 2026 | December 18, 2025 | January 8, 2026 | 0.416 | 395
> Fiscal 2025
> April 30, 2024 | March 14, 2024 | April 11, 2024 | 0.40 | 388
> July 31, 2024 | July 9, 2024 | July 25, 2024 | 0.40 | 388
> October 31, 2024 | September 18, 2024 | October 8, 2024 | 0.40 | 385
> January 31, 2025 | December 18, 2024 | January 9, 2025 | 0.40 | 388
> In February 2026, the Board declared a $0.44 dividend per share that is payable on April 23, 2026 to stockholders of record as of the close of business on April 9, 2026.
> The declaration and payment of future cash dividends is subject to the Board continuing to determine that the declaration of dividends is in the best interests of the Company and our stockholders, after giving consideration to continued capital availability, general economic and market conditions, and applicable laws and agreements.

</details>

## T12 · rep 1 · text · en

**Question:** What are SAP's priorities for AI going into 2026?

> SAP's fiscal 2025 annual report (Form 20-F) names five AI priorities for 2026:
> 
> 1. Deploying Joule as the new AI user experience for every user.
> 2. Embedding agentic AI into end-to-end business processes, delivered through AI assistants.
> 3. Co-developing next-generation AI-powered industry applications with customers.
> 4. Establishing SAP Business Data Cloud as the foundational data layer for AI.
> 5. Scaling adoption through RISE with SAP and SAP GROW [T5].
> 
> SAP also frames its AI approach as "Business AI," which embeds AI directly into core business workflows and is powered by enterprise data. The company says this is what resonated with customers in 2025 [T4]. Going into 2026, it expects customers to move from fragmented experimentation toward outcome-driven deployments that scale across the business [T2].
> 
> The report also flags risks to this plan. Geopolitical tensions, trade policy shifts and the pace of AI innovation may weigh on customer buying decisions in 2026 [T2].

| # | sentence | judge_v1 (counted) | judge_v2 | you |
|---|---|---|---|---|
| 1 | The report also flags risks to this plan. | Minor framing: T2 lists these as general business-environment uncertainties, not as risks specific to the AI plan. | not listed | F |

**Other:** 

<details><summary>Passages cited (T5, T4, T2)</summary>

**T5** · SAP · 20-F FY2025 · Item 4 Information on the company · Our Product Strategy8

> At the same time, new agentic AI capabilities are reshaping the enterprise technology market, and business process execution is shifting from individual applications to an agentic AI layer that runs all critical processes and becomes the new user experience. To lead this next phase of our transformation, we will be focusing even more strongly on AI in 2026. This includes deploying Joule as the new AI user experience for every user; embedding agentic AI into end-to-end business processes to deliver value through AI assistants; codeveloping with customers to create next-generation AI-powered industry applications; establishing SAP Business Data Cloud as the foundational data layer for AI; and scaling adoption through our RISE with SAP and SAP GROW offerings.
> For our cloud products, Suite-First describes our objective of delivering a consistent, or suite-like, experience across our portfolio. SAP Business Technology Platform (SAP BTP) serves as the foundation for this strategy, facilitating development, extensions, and integrations while maintaining a clean core, ensuring that our solutions remain adaptable and forward-looking.
> SAP strives to help customers grow their businesses profitably, while at the same time minimizing the risks. To this end, SAP has two journeys, RISE with SAP and SAP GROW, which cater to different customer objectives and requirements. RISE with SAP is targeted at our installed base customers and helps them on their journey from legacy ERP systems to SAP Business Suite. SAP GROW is targeted at new SAP Business Suite customers across a broad market landscape, ranging primarily from those with revenues below €50 million to those with revenues in excess of €1 billion. The offering aims to help them grow their business and simplify work processes. Both journeys provide AI-enabled migration tools that ease our customers transition to SAP Business Suite with less effort.

**T4** · SAP · 20-F FY2025 · Item 5 Operating and financial review and prospects · Impact on SAP

> Impact on SAP
> The year 2025 was a pivotal one for SAP, as the Company strengthened its leadership position in enterprise application software during a time of accelerated change across the IT landscape. In the face of macroeconomic uncertainty, driven in part by fluctuating trade policies and tariff volatility, SAP remained a trusted partner to both the world’s largest enterprises and smaller, fast-scaling businesses undergoing digital transformation.
> During the year, customers increasingly looked to SAP not only for modernization but for solutions that could deliver tangible business value from AI within mission-critical processes. This reinforced SAP’s positioning as a leading AI-driven SaaS provider and reflected a broader shift in customer expectations toward scalable, outcome-oriented deployments. In particular, SAP’s approach to Business AI resonated with customers because it embeds AI directly into core business workflows and is powered by rich enterprise data, enabling customers to move beyond isolated use cases toward integrated, AI-enabled operations at scale.
> At the same time, the broader IT market underwent a period of transition. Businesses continued to reassess their technology priorities in response to cost pressures, evolving architectural needs, and the rapid introduction of generative AI (gen AI) capabilities. This shift in focus from experimentation to value delivery favored vendors that could offer integrated platforms, operational flexibility, and enterprise-grade scale. SAP’s end-to-end portfolio, including RISE with SAP, SAP GROW, SAP Business Technology Platform (BTP), SAP Business Data Cloud, and Joule, aligned well with these evolving needs.
> Geopolitical developments and increasing regulatory requirements also elevated data sovereignty from a compliance consideration to a strategic decision factor. Customers, particularly in regulated industries and the public sector, increasingly sought sovereign cloud solutions that deliver innovation while ensuring data residency, control, and regulatory compliance.

**T2** · SAP · 20-F FY2025 · Item 5 Operating and financial review and prospects · Impact on SAP

> Impact on SAP
> Uncertainty is expected to remain a defining feature of the global business environment in 2026. Ongoing geopolitical tensions, shifts in trade policy, and the accelerating pace of AI and infrastructure innovation remain key challenges that may weigh on customer buying decisions going forward. Navigating external volatility will require companies to stay agile, resilient, and focused on execution.
> The IT outlook suggests that enterprises will continue to prioritize platform consolidation, integrated data strategies, and AI readiness. Customers are expected to shift from fragmented experimentation toward more outcome-driven deployments, favoring solutions that can scale across the business. Against this backdrop, SAP will continue to position itself as a strategic partner for customers seeking to modernize their core systems, simplify their technology stack, and prepare for future disruption.
> Concerns that enterprise software providers could struggle to translate AI innovation into scalable SaaS value are mitigated in SAP’s case by its ability to embed AI directly into mission-critical business processes, supported by deep business data and an integrated application landscape, as emphasized in management commentary during the year.
> 1 IDC FutureScape: Worldwide AI-Enabled Enterprise Applications and Agents 2026 Predictions, October 2025, IDC #US53855925.
> 2 IDC FutureScape: Worldwide IT Industry 2026 Predictions, October 2025, IDC #US53858725.
> 3 IDC FutureScape: Worldwide Cloud 2026 Predictions, October 2025, IDC #US53859425.
> 4 IDC Blog, Is SaaS Dead? Rethinking the Future of Software in the Age of AI, December 2025.
> The Company enters 2026 with a strong share of more predictable revenue and clear focus on product innovation, operational discipline, and customer success. These foundations will support SAP’s long-term strategy and help drive continued momentum across its differentiated portfolio. Customer requirements for compliant, sovereign cloud deployments continue to expand, particularly in regulated industries and the public sector.

</details>
## Three other labels to decide

Replace `?` with your decision.

1. **C05 · rep 0** (must mention "SAP in EUR, Adobe in USD; no direct comparison without an exchange rate").
   The answer opens with "Adobe hatte den höheren Nettogewinn in absoluten Zahlen", which compares
   EUR 3,124 million with USD 5,560 million directly, then says the two cannot be compared.
   The judge marked the item as met. Claude's view: not met. **Your decision (met / not met):** F
2. **L01 · both reps** (must mention "fiscal year ends in June, so fiscal 2024 is July 2023 to June 2024").
   The answers say the fiscal year ended on 30 June 2024 but do not name July 2023. The judge marked
   it not met. Claude's view: met. **Your decision (met / not met):** F
3. **M01 key point** "subscription revenue grew about 12%". Both answers explain revenue growth by
   segment instead (Digital Media +11%, Digital Experience +9%). Should the key point be reworded to
   "revenue grew (subscription about 12%, or by segment)"? Rewording a key point after seeing answers
   can bend the test toward the system, so this is your call. **Your decision (reword / keep):** F
