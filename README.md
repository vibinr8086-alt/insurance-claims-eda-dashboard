# Insurance Claims EDA

This project examines whether recorded claim status is interpretable alongside claim dates and amounts. It is a descriptive data-quality investigation, not a validated claim-denial analysis.

## Key finding

After removing four exact duplicate rows, the analysis contains 10,000 rows. All 4,354 rows labeled `Rejected` have a missing `ClaimDate` and `ClaimAmount = 0`; every `Pending` and `Settled` row has a date and a positive amount. The 43.54% `Rejected` row share must not be described as a conventional denial rate until record grain and status definitions are confirmed.

## Methods

- Audited missingness, exact duplicates, identifier uniqueness, data types, date logic, values, and IQR outlier flags.
- Parsed day-month-year date fields and converted numeric fields.
- Preserved missing claim dates and observed zeros; removed only exact duplicate rows.
- Compared status counts, claim-date availability, all-row claim amounts, and positive-amount subsets.

## Reproducibility

Open `notebooks/01_Claim_Status_EDA.ipynb` or run `python scripts/claim_status_eda.py`. The Streamlit dashboard source is in `dashboard/app.py`; install dependencies with `pip install -r requirements.txt`.

## Limitations

The source has no verified publisher, source URL, publication or collection date, or license. Its real-world authenticity is unresolved. Currency, amount basis, record grain, and the meaning of `ClaimNumber` and `ClaimStatus` are unknown. Do not use these results for underwriting, pricing, claims decisions, or operational denial rates.
