# Cityfurnish — AI-native Analytics Intern Assignment

**Candidate:** Kartik Katke  
**Time taken:** 6 hours  
**SQL dialect:** DuckDB  
**Tools:** Google Colab, Python/pandas, DuckDB, ChatGPT

> All findings use the synthetic datasets supplied with the assignment. They are not actual Cityfurnish business results.

## Executive summary

The supplied files contain 500 customers, 660 rentals and 2,155 payment attempts. Successful payment value totals ₹19,89,273. Monthly cash collections are grouped by payment date, while rental starts are grouped by start date. Meta Ads has the highest payment-attempt success rate (91.11%) and the highest average duration among closed rentals (138.89 days). A post-end-date payment review identified 293 successful records worth ₹2,97,807; this is a reconciliation flag, not evidence by itself of overbilling.

## Part A — SQL analysis

### A1. Monthly rental starts and successful collections

New rentals are counted by start_date month. Successful payment amounts are summed by payment_date month. These are different event dates: the collection series is a cash-timing view, not invoice-period revenue. Refund data is not present in the supplied schema.

| Month | New rentals | Successful collections |
|---|---:|---:|
| 2026-01 | 51 | ₹41,457 |
| 2026-02 | 77 | ₹103,500 |
| 2026-03 | 87 | ₹165,028 |
| 2026-04 | 50 | ₹181,018 |
| 2026-05 | 107 | ₹254,458 |
| 2026-06 | 74 | ₹275,840 |
| 2026-07 | 61 | ₹264,048 |
| 2026-08 | 71 | ₹242,066 |
| 2026-09 | 71 | ₹216,489 |
| 2026-10 | 11 | ₹182,129 |
| 2026-11 | 0 | ₹63,240 |

Total successful payment value: **₹19,89,273**. November has collections but no new rental starts in the supplied data.

### A2. Three-month cohort outcome

Denominator: every customer who signed up in that calendar month. Numerator: customers with at least one recorded rental where every recorded rental is closed with an end_date no later than signup date plus three calendar months. Customers with no rentals are not counted as successful.

| Signup cohort | Customers | Qualified | Rate |
|---|---:|---:|---:|
| Jan 2026 | 62 | 9 | 14.52% |
| Feb 2026 | 60 | 8 | 13.33% |
| Mar 2026 | 47 | 9 | 19.15% |
| Apr 2026 | 51 | 4 | 7.84% |
| May 2026 | 71 | 14 | 19.72% |
| Jun 2026 | 52 | 9 | 17.31% |
| Jul 2026 | 55 | 12 | 21.82% |
| Aug 2026 | 61 | 18 | 29.51% |
| Sep 2026 | 41 | 6 | 14.63% |

August and September cohorts are provisional because the full three-month observation window is not available by the latest payment-data date (15 November 2026).

### A3. Acquisition channel comparison

Payment success rate is calculated per payment attempt, not per customer. Average rental duration is calculated only for closed rentals; active rentals are excluded.

| Channel | Attempts | Successful | Success rate |
|---|---:|---:|---:|
| Meta Ads | 416 | 379 | 91.11% |
| Google Ads | 444 | 401 | 90.32% |
| Partner | 412 | 368 | 89.32% |
| Organic | 414 | 367 | 88.65% |
| Referral | 469 | 412 | 87.85% |

| Channel | Closed rentals | Average duration (days) |
|---|---:|---:|
| Meta Ads | 81 | 138.89 |
| Partner | 74 | 112.70 |
| Google Ads | 89 | 108.88 |
| Organic | 80 | 108.00 |
| Referral | 99 | 105.76 |

Meta Ads ranks highest on both descriptive measures. These channel differences do not establish that the channel caused the outcomes.

## Part B — Python analysis and data quality

The monthly A1 result was reproduced with pandas and compared with the DuckDB SQL output in the notebook. The comparison checks monthly rental counts and successful collections.

| Check | Result |
|---|---:|
| Customers / rentals / payments | 500 / 660 / 2,155 |
| Duplicate customer IDs | 0 |
| Duplicate rental IDs | 0 |
| Duplicate payment ID rows | 0 |
| Payments with amount different from linked monthly rent | 0 |
| Payments linked to missing rentals | 0 |
| Rentals linked to missing customers | 0 |
| Successful / failed payment attempts | 1,927 / 228 |
| Rentals with no successful payment | 11 |

The amount check is a screening test against the rental's monthly_rent field. It does not prove that every payment maps to a distinct invoice or that the invoice amount is correct.

**Production priority:** I would investigate invalid foreign-key references and duplicate payment identifiers first because they can orphan or double-count money. Next I would investigate amount mismatches because they can directly distort collections. The supplied data contains zero rows in these three issue categories, so there are no affected examples to display.

## Part C — Business diagnosis

### Payments recorded after rental end date

A total of 332 payment rows occur after the linked rental's recorded end_date: 293 successful and 39 failed. The 293 successful rows total **₹2,97,807**, which is **14.97%** of all successful payment value (₹19,89,273). Successful post-end-date rows affect 158 distinct rentals; including both statuses, 168 distinct rentals are flagged.

The median delay is 31 days, the mean is 29.76 days and the maximum is 125 days. For example, rental 1 has a recorded end date of 9 May 2026 and successful payments on 12 May, 9 June and 10 July 2026.

**Plausible explanations**
1. A payment may settle an invoice raised before the rental end date.
2. The recorded contract end date may differ from the actual pickup/return date.
3. The rental may have been extended or renewed, or billing cancellation may not have been applied.

**Next checks:** Reconcile invoice period and due date, actual pickup/return events, extension records, payment initiation/success/settlement timestamps, billing cancellation events, and refunds or credit notes. For multiple successful payments in the same rental-month, check whether they relate to distinct invoices before treating them as duplicates.

**Conclusion:** this is a reconciliation flag, not proof of overbilling. The data does not contain the invoice, pickup/return, extension or refund context needed to determine the cause.

## Part D — AI-native working

**Tool used:** ChatGPT. It helped interpret the assignment, formulate DuckDB SQL and pandas logic, troubleshoot the Colab/Excel workflow, and review the cohort, channel and post-end-date interpretations.

**Actual prompt excerpts from the working conversation:**  
- “with pd.ExcelWriter(\"Cityfurnish_analysis_results.xlsx\") as writer: …” — troubleshooting the workbook export cell.  
- “check github repo cityfurnish” — reviewing the submitted repository and artifacts.  
- “is this analysis correct?” — checking the calculations and the interpretation caveats.  
- “check github for latest one” — reviewing the newest repository state.

These prompts were used alongside the step-by-step questions during SQL, pandas, Colab and result review. The key analytical tasks were to translate the assignment questions into SQL, reproduce A1 in pandas, check payment identifiers/amounts/references, and investigate post-end-date payments without assuming the cause.

**What was checked or corrected:** an early interpretation of post-end-date payments could be read too quickly as overbilling. The analysis was refined by separating successful and failed attempts, counting distinct affected rentals, calculating the value share and delay distribution, and describing the result as a reconciliation flag rather than a confirmed billing error. Cohort and channel metric definitions were also made explicit.

**Weekly automation idea:** ingest the latest extracts, validate schemas and key relationships, refresh monthly/cohort/channel metrics, and produce a human-review exception file for post-end-date payments and multiple successful attempts for the same rental-month. The automation should flag records only and must not reverse or modify payments.

**Disclosure scope:** this report names ChatGPT, which is evidenced in the working conversation. Add any other AI tool only if it was actually used to generate or materially edit the final deliverables.

## Unchanged no-AI scenario response

I would first check whether both dashboards are measuring the same thing. “Collected rent” can mean cash received, rent billed, or rent earned, and each uses a different date.

For example, if a customer pays ₹10,000 on April 2 for March rent, the cash view records it in April because that is when the money was received. The billing view records it in March because that is the month the rent belongs to.

Refunds can also cause differences. One dashboard might show the full payment, while another subtracts the refund. Partial payments, advance payments, failed transactions, and month-end cut-offs can add to the difference.

With only 30 minutes before the review, I would first compare the successful payment records and refund records for the month. I would check payment dates, amounts, transaction status, and refund dates to identify where the difference comes from.

For the review, I would report **cash actually received minus refunds** as the main collected-rent figure, since it reflects the money received during the month. I would show billed rent separately and clearly label both figures so nobody confuses them.

I would also mention that the numbers are not directly comparable until both dashboards use the same definition and date basis. The difference may be due to reporting logic rather than an actual data error.

**Time taken: 6 hours.**
