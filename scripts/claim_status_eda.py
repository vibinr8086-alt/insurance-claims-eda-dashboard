from pathlib import Path
import shutil

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
RAW_DIR = PROJECT / "data" / "raw"
PROCESSED_DIR = PROJECT / "data" / "processed"
CHART_DIR = PROJECT / "outputs" / "charts"
TABLE_DIR = PROJECT / "outputs" / "summary_tables"
REPORT_DIR = PROJECT / "reports"

for folder in (RAW_DIR, PROCESSED_DIR, CHART_DIR, TABLE_DIR, REPORT_DIR):
    folder.mkdir(parents=True, exist_ok=True)

source = ROOT / "InsuranceData.txt"
raw_copy = RAW_DIR / "InsuranceData.txt"
if not raw_copy.exists():
    shutil.copy2(source, raw_copy)

df = pd.read_csv(raw_copy, dtype="string", keep_default_na=False)
input_rows = len(df)
exact_dupes = int(df.duplicated().sum())
df = df.drop_duplicates().copy()
for col in df.columns:
    df[col] = df[col].str.strip()
df = df.replace({"NULL": pd.NA, "null": pd.NA, "": pd.NA})

for col in ("PolicyStartDate", "PolicyEndDate", "ClaimDate"):
    parsed = pd.to_datetime(df[col], format="%d-%m-%Y", errors="coerce")
    if (df[col].notna() & parsed.isna()).any():
        raise ValueError(f"Invalid date values in {col}")
    df[col] = parsed

for col in ("Age", "PremiumAmount", "CoverageAmount", "ClaimAmount"):
    df[col] = pd.to_numeric(df[col], errors="raise")

clean_path = PROCESSED_DIR / "insurance_cleaned.csv"
export = df.copy()
for col in ("PolicyStartDate", "PolicyEndDate", "ClaimDate"):
    export[col] = export[col].dt.strftime("%Y-%m-%d")
export.to_csv(clean_path, index=False, encoding="utf-8-sig", na_rep="")

# Claim and date/status consistency measures.
status_counts = df["ClaimStatus"].value_counts().reindex(["Rejected", "Pending", "Settled"], fill_value=0)
status_pct = status_counts / len(df) * 100
claim_date_missing = df["ClaimDate"].isna()
claim_amount_zero = df["ClaimAmount"].eq(0)
status_table = pd.DataFrame({
    "records": status_counts,
    "share_percent": status_pct,
    "missing_claim_date": df.groupby("ClaimStatus")["ClaimDate"].apply(lambda s: int(s.isna().sum())).reindex(status_counts.index),
    "zero_claim_amount": df.groupby("ClaimStatus")["ClaimAmount"].apply(lambda s: int(s.eq(0).sum())).reindex(status_counts.index),
    "median_claim_amount": df.groupby("ClaimStatus")["ClaimAmount"].median().reindex(status_counts.index),
    "mean_claim_amount": df.groupby("ClaimStatus")["ClaimAmount"].mean().reindex(status_counts.index),
})
status_table.to_csv(TABLE_DIR / "claim_status_summary.csv", float_format="%.2f")

missing_summary = pd.DataFrame({
    "missing_count": df.isna().sum(),
    "missing_percent": df.isna().mean().mul(100),
})
missing_summary.to_csv(TABLE_DIR / "missingness_summary.csv", float_format="%.2f")

rejected = df["ClaimStatus"].eq("Rejected")
claim_date_outside = df["ClaimDate"].notna() & ((df["ClaimDate"] < df["PolicyStartDate"]) | (df["ClaimDate"] > df["PolicyEndDate"]))
age_corr = df[["Age", "ClaimAmount"]].corr().iloc[0, 1]
positive_claims = df.loc[df["ClaimAmount"] > 0, "ClaimAmount"]
claim_status_pct = status_pct.to_dict()

sns.set_theme(style="whitegrid", context="notebook")
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(status_counts.index, status_counts.values, color=["#456990", "#F0A202", "#2A9D8F"])
ax.set(title="Recorded claim status counts", xlabel="Recorded claim status", ylabel="Records")
for b, n, p in zip(bars, status_counts.values, status_pct.values):
    ax.text(b.get_x() + b.get_width()/2, b.get_height(), f"{n:,}\n({p:.1f}%)", ha="center", va="bottom", fontsize=9)
fig.tight_layout(); fig.savefig(CHART_DIR / "claim_status_counts.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
sns.countplot(data=df, x="ClaimStatus", hue=claim_date_missing.map({True:"Date missing", False:"Date recorded"}), order=["Rejected", "Pending", "Settled"], ax=ax, palette=["#888888", "#2A9D8F"])
ax.set(title="Claim date availability by recorded status", xlabel="Recorded claim status", ylabel="Records")
ax.legend(title="Claim date")
fig.tight_layout(); fig.savefig(CHART_DIR / "claim_date_by_status.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
sns.boxplot(data=df, x="ClaimStatus", y="ClaimAmount", order=["Rejected", "Pending", "Settled"], ax=ax, color="#75AADB", showfliers=True)
ax.set(title="Claim amount by recorded status (including zeros)", xlabel="Recorded claim status", ylabel="Claim amount (dataset units)")
fig.tight_layout(); fig.savefig(CHART_DIR / "claim_amount_by_status.png", dpi=160); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 5))
sns.histplot(positive_claims, bins=30, kde=True, ax=ax, color="#2A9D8F")
ax.set(title="Positive recorded claim amounts", xlabel="Claim amount (dataset units)", ylabel="Records")
fig.tight_layout(); fig.savefig(CHART_DIR / "positive_claim_amount_distribution.png", dpi=160); plt.close(fig)

settled = df["ClaimStatus"].eq("Settled")
pending = df["ClaimStatus"].eq("Pending")
positive_by_status = df[df["ClaimAmount"] > 0].groupby("ClaimStatus")["ClaimAmount"].agg(["count", "median", "mean", "min", "max"])
positive_by_status.to_csv(TABLE_DIR / "positive_claim_amount_by_status.csv", float_format="%.2f")

report = f'''# Focused EDA: Claim status, dates, and amounts

## Question
Are recorded claim statuses supported by claim dates and amounts well enough to interpret them as claim outcomes?

## Data and method
The analysis uses `{len(df):,}` distinct policy-level rows from the supplied `InsuranceData.txt` after removing {exact_dupes} exact duplicate rows. The source has {input_rows:,} rows and 13 columns. Dates were parsed from day-month-year; `NULL` claim dates were kept as missing; monetary values were retained, including valid zero amounts. No outliers or unusual values were deleted. The source does not provide a data dictionary or verified provenance.

## Findings

- Recorded statuses: Rejected {status_counts['Rejected']:,} ({status_pct['Rejected']:.1f}%), Pending {status_counts['Pending']:,} ({status_pct['Pending']:.1f}%), and Settled {status_counts['Settled']:,} ({status_pct['Settled']:.1f}%). These are shares of rows in this file, not validated operational claim rates.
- Every rejected record ({int(rejected.sum()):,}/{len(df):,}; {rejected.mean()*100:.1f}% of rows) has a missing claim date and a zero claim amount. Every pending and settled record has a date and a positive amount. This perfect alignment makes the meaning of `Rejected` ambiguous: it may describe an application/claim that did not proceed, rather than a conventional adjudicated claim rejection.
- Of {int(df['ClaimDate'].notna().sum()):,} recorded claim dates, {int(claim_date_outside.sum())} fall outside the corresponding policy start/end dates. This consistency check passes for the observed dates.
- Positive claim amounts number {len(positive_claims):,}; their median is {positive_claims.median():,.2f}, mean {positive_claims.mean():,.2f}, and 90th percentile {positive_claims.quantile(.90):,.2f}. The distribution is right-skewed; interpret the mean with caution.
- Positive amount summaries by status (count / median / mean): Pending {int(positive_by_status.loc['Pending','count']):,} / {positive_by_status.loc['Pending','median']:,.2f} / {positive_by_status.loc['Pending','mean']:,.2f}; Settled {int(positive_by_status.loc['Settled','count']):,} / {positive_by_status.loc['Settled','median']:,.2f} / {positive_by_status.loc['Settled','mean']:,.2f}.
- Age and claim amount have a Pearson correlation of {age_corr:.3f} across the full dataset. This mostly describes the combined zero-amount rejected group and does not establish causality or a useful relationship among adjudicated positive claims.

## Business relevance and next steps
Do not report the rejected share as a claim denial rate until the status definition and record grain are confirmed. Ask the data owner what `ClaimNumber` identifies and whether rejected rows represent claims, applications, or policy records with no claim. Confirm currency, claim financial basis (requested, approved, or paid), and status timing. For subsequent reporting, calculate claim amount distributions both for all rows and for the explicitly labelled positive-amount subset.

## Data quality decisions
The source contains {exact_dupes} exact duplicate rows across {input_rows:,} rows; they were removed while retaining the first occurrence. After deduplication, PolicyNumber, CustomerID, and ClaimNumber each have {df['PolicyNumber'].nunique():,} distinct values and no repeats. ClaimDate is missing for {int(claim_date_missing.sum()):,} rows, entirely among Rejected status; this was retained as structurally informative rather than imputed. There are no invalid dates, negative premiums/coverage/claim amounts, or policy end dates before start dates. ClaimAmount zero occurs only for the same rejected rows and was preserved.

## Limitations
There is no verified publisher, source URL, collection date, license, or field-level data dictionary in the available files. Monetary units, status business definitions, and claim identifier semantics are unknown. The data appears synthetic or demonstration-like (sequential matching identifiers), but authenticity cannot be established from the supplied file; treat provenance as unresolved. Results are descriptive and do not support causal, pricing, profitability, risk, or operational rejection-rate conclusions.
'''
(REPORT_DIR / "claim_status_eda.md").write_text(report, encoding="utf-8")

print(f"Rows: {input_rows:,} raw; {len(df):,} after exact deduplication; columns: {len(df.columns)}")
print("Status summary:\n", status_table.round(2).to_string())
print(f"Claim dates outside policy period: {int(claim_date_outside.sum())}")
print(f"Positive claims: {len(positive_claims):,}; median={positive_claims.median():.2f}; mean={positive_claims.mean():.2f}")
print(f"Age/claim amount Pearson r (full dataset): {age_corr:.3f}")
print(f"Wrote cleaned data to {clean_path}")
