# Cityfurnish Analytics Dashboard

Interactive Streamlit dashboard built from the synthetic Cityfurnish assignment dataset.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Choose **New app**, select the repository and branch, and set the app file path to `app.py` (or `dashboard/app.py` if this folder is nested).
4. Click **Deploy**.

## Dashboard interactions

- Filters for acquisition channel, customer city, product category and rental start date.
- Date presets: all time, last 30 days, last 90 days and custom.
- Dynamic KPIs, business insights and filtered charts.
- Searchable rental and payment tables with CSV exports.
- Cohort analysis from the verified assignment workbook extract.
- Full-dataset data-quality checks and late-payment investigation flags.

## Metric definitions

- Successful collections: sum of successful payment amounts for the selected rentals, grouped by payment date.
- Payment success rate: successful payment attempts divided by all attempts for selected rentals.
- Average closed-rental duration: end date minus start date for closed rentals only.
- Late payment: payment date later than the linked rental's end date. This is an investigation flag, not proof of incorrect billing.

The data is synthetic and ends on 15 November 2026. Cohort results are intentionally shown at the full-dataset level and are not recomputed by sidebar filters.