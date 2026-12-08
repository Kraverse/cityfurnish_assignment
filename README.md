# Cityfurnish — AI-native Analytics Intern Assignment

Analysis of the **synthetic** customers, rentals and payments data supplied with the take-home assignment.

## Files
- `Cityfurnish_Analytics.ipynb` — Colab notebook with DuckDB SQL, pandas reproduction, quality checks and Part C investigation.
- `Cityfurnish_Analysis.sql` — standalone DuckDB queries.
- `Cityfurnish_Analysis.py` — standalone pandas analysis and workbook/verification export.
- `Cityfurnish_Analytics_Report.md` — consolidated Parts A–D report source; PDF export remains to be added.
- `Cityfurnish_Verification.md` — verification notes and caveats.
- `Independent_Response.txt` — unchanged no-AI scenario response.
- `Cityfurnish_analysis_results.xlsx` — analysis output workbook.

## Run
Place `customers.txt`, `rentals.txt`, and `payments.txt` beside the script:
```bash
pip install pandas openpyxl
python Cityfurnish_Analysis.py --data-dir . --output-dir outputs
```
The SQL file uses DuckDB. In Colab install `duckdb`, register the three dataframes as `customers`, `rentals`, and `payments`, then run the queries.

## Metric definitions
- Monthly collections: successful payment amounts grouped by payment_date; refunds are not present in the schema.
- Cohort outcome: all cohort customers in denominator; numerator requires at least one rental and every recorded rental closed by signup date + three calendar months. Latest cohorts are provisional.
- Payment success: successful attempts / all attempts, grouped by acquisition channel.
- Duration: average start-to-end date difference for closed rentals only.
- Post-end-date payments are reconciliation flags, not proof of overbilling.

All data is synthetic and is not actual Cityfurnish business performance.
