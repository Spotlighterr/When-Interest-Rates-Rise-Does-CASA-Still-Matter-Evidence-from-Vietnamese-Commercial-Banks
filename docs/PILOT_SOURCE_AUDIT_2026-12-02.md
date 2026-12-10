# Pilot source audit — 2 December 2026

These are accounting/source checks, not hypothesis estimates.

## Original PDFs inspected in this session

| Bank | Period | Reported deposit expense YTD, VND million | Note | Printed page | PDF page | Status |
|---|---|---:|---|---:|---:|---|
| TCB | 2022Q2 (6M) | 3,553,426 | 26 | 61 | 63 | Value verified against original PDF text; customer-only scope unresolved |
| TCB | 2022Q3 (9M) | 5,757,423 | 26 | 53 | 55 | Value verified against original PDF text; customer-only scope unresolved |
| VPB | 2022Q2 (6M) | 5,732,302 | 28 | 55 | 57 | Value verified visually against original scanned PDF; customer-only scope unresolved |
| VPB | 2022Q3 (9M) | 9,260,797 | 28 | 56 | 58 | Value verified visually against original scanned PDF; customer-only scope unresolved |

TCB Q3 difference = 5,757,423 − 3,553,426 = **2,203,997** VND million.
VPB Q3 difference = 9,260,797 − 5,732,302 = **3,528,495** VND million.
Both are derived quarter-only flows, not reported standalone-quarter figures.
The underlying lines do not explicitly split customer deposits and interbank
deposits. Both scopes remain `unknown`; no customer-only cost was calculated.

## Customer deposit composition inspected

| Bank | Period | Demand deposits | Total customer deposits | Margin deposits | Special-purpose deposits |
|---|---|---:|---:|---:|---:|
| TCB | 2022Q2 | 139,521,206 | 321,633,599 | 13,137,410 | Not separately transcribed |
| TCB | 2022Q3 | 135,429,844 | 318,918,817 | 12,747,874 | Not separately transcribed |
| VPB | 2022Q2 | 53,390,541 | 295,419,571 | 2,672,242 | 77,498 |
| VPB | 2022Q3 | 50,476,267 | 277,422,332 | 3,135,797 | 109,793 |

All values are VND million. Missing categories are not zero. TCB Q2 depositor
breakdown has organizations and individuals; VPB classifies households/individuals
together. These should not silently be treated as identical retail/corporate splits.

## Reproducibility and limits

Original PDFs, acquisition metadata and SHA-256 hashes: `data/raw/`.
Immutable 28-line transcriptions: `data/raw/extracts/`.
Normalized values, derived flows and four-row pilot: `data/processed/`.
Python validation: `outputs/pilot_validation_v1.json`; no Stata execution occurred.

Publication dates are explicitly unresolved for these transcriptions. TCB Q2 has
a statement-preparation date of 12 August 2022 in the report; do not substitute
that date for an independently confirmed publication date. Q2 is a reviewed
interim report; Q3 should not be called audited based on the annual report.

MB original report retrieval remains incomplete. Official website/archive/resource
requests repeatedly reset or time out. Search-result summaries and broker reports
have not been substituted for original MB accounting observations.

The pilot does not establish a comparable 15–20-bank dataset. It has no measured
2020 exposure and no realized demand/other-deposit rates. Main regressions and
repricing decomposition remain ineligible. Do not freeze the final sample yet.
