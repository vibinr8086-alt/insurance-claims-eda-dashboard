# Focused EDA: Claim status, dates, and amounts

## Question
Are recorded claim statuses supported by claim dates and amounts well enough to interpret them as claim outcomes?

## Data and method
The analysis uses `10,000` distinct policy-level rows from the supplied `InsuranceData.txt` after removing 4 exact duplicate rows. The source has 10,004 rows and 13 columns. Dates were parsed from day-month-year; `NULL` claim dates were kept as missing; monetary values were retained, including valid zero amounts. No outliers or unusual values were deleted. The source does not provide a data dictionary or verified provenance.

## Findings

- Recorded statuses: Rejected 4,354 (43.5%), Pending 2,260 (22.6%), and Settled 3,386 (33.9%). These are shares of rows in this file, not validated operational claim rates.
- Every rejected record (4,354/10,000; 43.5% of rows) has a missing claim date and a zero claim amount. Every pending and settled record has a date and a positive amount. This perfect alignment makes the meaning of `Rejected` ambiguous: it may describe an application/claim that did not proceed, rather than a conventional adjudicated claim rejection.
- Of 5,646 recorded claim dates, 0 fall outside the corresponding policy start/end dates. This consistency check passes for the observed dates.
- Positive claim amounts number 5,646; their median is 2,979.90, mean 2,994.03, and 90th percentile 5,032.16. The distribution is right-skewed; interpret the mean with caution.
- Positive amount summaries by status (count / median / mean): Pending 2,260 / 3,004.78 / 3,008.51; Settled 3,386 / 2,957.59 / 2,984.37.
- Age and claim amount have a Pearson correlation of 0.008 across the full dataset. This mostly describes the combined zero-amount rejected group and does not establish causality or a useful relationship among adjudicated positive claims.

## Business relevance and next steps
Do not report the rejected share as a claim denial rate until the status definition and record grain are confirmed. Ask the data owner what `ClaimNumber` identifies and whether rejected rows represent claims, applications, or policy records with no claim. Confirm currency, claim financial basis (requested, approved, or paid), and status timing. For subsequent reporting, calculate claim amount distributions both for all rows and for the explicitly labelled positive-amount subset.

## Data quality decisions
The source contains 4 exact duplicate rows across 10,004 rows; they were removed while retaining the first occurrence. After deduplication, PolicyNumber, CustomerID, and ClaimNumber each have 10,000 distinct values and no repeats. ClaimDate is missing for 4,354 rows, entirely among Rejected status; this was retained as structurally informative rather than imputed. There are no invalid dates, negative premiums/coverage/claim amounts, or policy end dates before start dates. ClaimAmount zero occurs only for the same rejected rows and was preserved.

## Limitations
There is no verified publisher, source URL, collection date, license, or field-level data dictionary in the available files. Monetary units, status business definitions, and claim identifier semantics are unknown. The data appears synthetic or demonstration-like (sequential matching identifiers), but authenticity cannot be established from the supplied file; treat provenance as unresolved. Results are descriptive and do not support causal, pricing, profitability, risk, or operational rejection-rate conclusions.
