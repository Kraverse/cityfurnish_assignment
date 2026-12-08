# Verification notes

## Data quality
500 customers, 660 rentals and 2,155 payment rows. Primary keys are unique; rental customer references and payment rental references resolve. No duplicate payment IDs, payment-to-monthly-rent amount mismatches or payments linked to missing rentals were found. There are 1,927 successful and 228 failed attempts; 11 rentals have no successful payment. The amount comparison is a screening check, not invoice-level validation.

## Metric definitions
- **A1:** rental starts are grouped by start_date; successful cash collections by payment_date. This is not invoice-period revenue. Refund fields are absent.
- **A2:** denominator is all customers in each signup cohort. A customer qualifies only with at least one recorded rental and every recorded rental closed by signup date + 3 calendar months. August and September 2026 are provisional because the complete observation window is not available by the 15 Nov 2026 payment cutoff.
- **A3:** payment success is attempt-level. Average duration uses closed rentals only; active rentals are excluded. Channel differences are descriptive, not causal.

## Part B priority
In production, investigate invalid foreign-key references and duplicate payment identifiers first because they can orphan or double-count money. Then investigate amount mismatches because they can distort collections. The supplied data has zero rows in these categories, so there are no affected examples.

## Part C: post-end-date payments
332 payment rows occur after the linked rental end_date: 293 successful and 39 failed. Successful rows total ₹297,807 (14.97% of total successful payment value, ₹1,989,273) across 158 distinct rentals. Across both statuses, 168 distinct rentals are flagged. Median delay is 31 days, mean 29.76 days and maximum 125 days. Example: rental 1 ended 9 May 2026 and has successful payments on 12 May, 9 June and 10 July 2026.

This is a reconciliation flag, not proof of overbilling. Plausible explanations: late settlement of a pre-end-date invoice; contract end date differs from actual pickup/return; extension/renewal; billing cancellation not applied. Check invoice periods/due dates, pickup/return events, extensions, payment initiation/success/settlement timestamps, cancellation events, refunds/credit notes and distinct invoices for multiple successful same-rental-month payments.

## Part D AI disclosure
ChatGPT was used to explain the assignment, formulate SQL and pandas logic, troubleshoot the Colab/Excel workflow, and review cohort, channel and post-end-date interpretations. The analysis was checked against the supplied synthetic datasets; the notebook contains a SQL/Pandas A1 comparison. An initial interpretation of post-end-date payments could have been read too quickly as overbilling. It was corrected by separating successful and failed attempts, counting distinct affected rentals, quantifying value share and delay distribution, and treating the result as a reconciliation flag rather than a confirmed billing error.

Prompt themes included translating each assignment question into SQL; reproducing A1 in pandas and comparing results; checking duplicate payment IDs, amount mismatches and invalid rental references; and investigating post-end-date payments without assuming a cause. A weekly automation would validate incoming extracts, refresh metrics and create human-review exception reports for post-end-date and repeated successful rental-month payments. It should never automatically reverse or modify payments.

This disclosure names ChatGPT, which is evidenced in the working conversation. Add Claude only if it was actually used to generate or materially edit the final deliverables.
