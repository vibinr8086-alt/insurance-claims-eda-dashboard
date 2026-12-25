# Insurance Claims | Focused EDA & Interactive Dashboard

> A portfolio project exploring whether recorded claim status is interpretable alongside claim dates and amounts.

![Claim date availability by recorded status](outputs/charts/claim_date_by_status.png)

## Executive takeaway

In the supplied 10,000-row analysis dataset, **all 4,354 records labeled `Rejected` have both a missing claim date and a zero claim amount**. Every `Pending` and `Settled` record has a claim date and a positive amount. This is a material definition issue: the 43.54% rejected share is a share of rows in this file, **not a validated claim denial rate**.

## What this project does

- Audits missingness, exact duplicates, identifiers, data types, date logic, amounts, and status relationships.
- Removes only exact duplicate rows, standardizes dates, preserves missing claim dates and valid zeros, and retains unusual observations.
- Compares status counts, claim-date completeness, and positive claim amounts.
- Provides an interactive Streamlit dashboard with filters for policy type, gender, status, and age.
- Documents the confirmed findings separately from unresolved business definitions and provenance.

## Explore the results

- [Focused EDA report](reports/claim_status_eda.md)
- [Interactive dashboard source](dashboard/app.py)
- [Executed analysis notebook](notebooks/01_Claim_Status_EDA.ipynb)
- [Reproducible analysis script](scripts/claim_status_eda.py)
- [Data dictionary and semantic caveats](docs/data_dictionary.md)
- [Chart and summary outputs](outputs/)

### Dashboard

The dashboard surfaces the status mix and the date/amount pattern first, then separates positive claim amounts from zero-valued records. It labels status shares as dataset row shares and includes a warning about the `Rejected` definition. The app accepts a cleaned CSV upload so it remains usable when the source data is not stored in this repository.

## Run it locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Upload a cleaned CSV with the columns described in [`docs/data_dictionary.md`](docs/data_dictionary.md). To use the included local analysis workflow, place the original file at `data/raw/InsuranceData.txt`, then run:

```bash
python scripts/claim_status_eda.py
```

Open `notebooks/01_Claim_Status_EDA.ipynb` from the project root to rerun the narrated EDA.

## Data and provenance

Row-level raw and processed data are intentionally excluded from this public showcase. The available source file had no verifiable publisher, URL, collection date, or license, and its provenance remains unresolved. The analysis appears synthetic or demonstration-like, but that cannot be confirmed from the file alone. Do not use it to make real underwriting, pricing, claims, or customer decisions.

Aggregate charts and summaries are included to make the analysis reviewable. They do not establish a real-world claim denial rate, currency, profitability, risk, causality, or fraud.

## Project structure

```text
Insurance_Analytics_Project/
├── dashboard/       # Streamlit dashboard
├── data/            # Data instructions; row-level data is gitignored
├── docs/            # Field definitions and semantic caveats
├── notebooks/       # Narrated, executable EDA
├── outputs/
│   ├── charts/      # Four exported figures
│   └── summary_tables/
├── reports/         # Evidence-backed EDA findings and limitations
├── scripts/         # Reproducible cleaning and analysis
├── .gitignore
└── requirements.txt
```

## Quality notes

- Raw rows: 10,004; exact duplicate rows removed: 4; analyzed rows: 10,000.
- `PolicyNumber`, `CustomerID`, and `ClaimNumber` are each unique after deduplication, but their real-world semantics are not confirmed.
- All 4,354 missing claim dates occur on `Rejected` rows; missing dates were preserved rather than imputed.
- No claim date fell outside its recorded policy period; no negative monetary values or invalid dates were found.
- No outliers were automatically removed.
- The two capstone guideline documents referenced by the requester were unavailable, so capstone-specific compliance is unverified.

## Next business validation

Confirm the record grain and definitions of `ClaimStatus`, `ClaimNumber`, and `ClaimAmount` with the data owner. In particular, determine whether `Rejected` describes an adjudicated claim, an application, or a policy record with no claim. Confirm the currency and whether the amount is requested, approved, or paid before using financial KPIs.

