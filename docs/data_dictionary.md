# Data dictionary and semantic caveats

The supplied source has 13 columns. The observed row grain appears policy-level because each policy, customer, and claim identifier aligns one-to-one after exact duplicate removal. The actual business grain and `ClaimNumber` meaning are not verified.

| Field | Observed type | Role / interpretation | Caveat |
| --- | --- | --- | --- |
| `PolicyNumber` | Text identifier | Policy-level key candidate | Unique after deduplication; key status should be confirmed with the source owner. |
| `CustomerID` | Text identifier | Customer reference | One per row in this file; not evidence that the underlying entities are real. |
| `Gender` | Category | Recorded demographic segment | Only `Female` and `Male` were present. |
| `Age` | Integer | Customer age | Observed range 18–87. |
| `PolicyType` | Category | Insurance product segment | `Auto`, `Travel`, `Health`, `Home`, `Life`. |
| `PolicyStartDate` | Date | Policy effective start | Source format was day-month-year. |
| `PolicyEndDate` | Date | Policy end | No observed end date precedes the start date. |
| `PremiumAmount` | Decimal | Recorded premium amount | Currency and billing period are unknown. |
| `CoverageAmount` | Decimal | Recorded coverage amount | Currency and coverage basis are unknown. |
| `ClaimNumber` | Text identifier | Claim-related reference | It is unique and aligns numerically with the row's customer ID; semantics are unconfirmed. |
| `ClaimDate` | Nullable date | Recorded claim date | Missing for every row marked `Rejected`; retained as missing. |
| `ClaimAmount` | Decimal | Recorded claim amount | Zero only on `Rejected` rows; requested/approved/paid meaning and currency are unknown. |
| `ClaimStatus` | Category | Recorded status | `Rejected`, `Pending`, `Settled`; meanings and lifecycle are unconfirmed. |

## Cleaning decisions

- Removed four fully identical rows; preserved first occurrence and source order.
- Parsed dates from `%d-%m-%Y` and exported in ISO format for analysis outputs.
- Converted age to integer and amount fields to numeric values.
- Preserved zero claim amounts and missing claim dates; did not impute them.
- Kept unusual observations and did not automatically trim outliers.

## Critical interpretation

All `Rejected` records have a missing claim date and zero claim amount. The `Rejected` category may not represent a conventional adjudicated claim rejection. Confirm the statuses, entity grain, and amount basis before operational use.
