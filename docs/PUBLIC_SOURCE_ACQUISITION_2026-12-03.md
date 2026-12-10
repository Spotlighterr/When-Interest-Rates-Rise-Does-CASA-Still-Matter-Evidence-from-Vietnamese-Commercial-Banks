> CURRENT STATUS: see [PILOT_PROGRESS_2026-12-03_v3.md](PILOT_PROGRESS_2026-12-03_v3.md). Notes below are historical. Current: 722 raw values, 105 PDFs, 80 bank-quarters / 4 banks, 64 main-window quantity/control rows, 17 Q4 derivations, draft v5 and review workbook v2. No genuine-data inference. Researcher confirms instructor accepted individual Group 2 submission.

# Public-source acquisition checkpoint — 03 December 2026

The current input is `data/processed/pilot_bank_quarter_input_v4.csv`:
60 reported bank-quarters, three banks, 20 quarters per bank (2020Q1–2024Q4).
There are 375 immutable line-level values and 83 retained PDFs. PDF counts include
duplicate bytes, alternative audited/reviewed versions and reports whose notes
have not been transcribed. This is a three-bank feasibility pilot, not the planned
15–20-bank empirical sample. No missing value has been imputed.

## How the reports were obtained

- TCB: the bank's public VAS archive and its ordinary public document-list endpoint:
  `https://techcombank.com/en/investors/financial-information/financial-statements-vas`.
  `code/15_discover_tcb_archive.py` preserves the public JSON response and selects
  the consolidated quarterly/reviewed/audited PDF for each period. Archive dates
  can be publication dates; the report title, not the archive year alone, determines
  the observation quarter. A mislabeled separate-report URL is rejected.
- VPB: the bank's public financial-statements archive:
  `https://www.vpbank.com.vn/quan-he-nha-dau-tu/bao-cao-tai-chinh`.
  `code/17_discover_vpb_archive.py` preserves public year-specific document lists.
  The public endpoint requires `categoryPath` and accepts a page size of 20.
  Quarterly, reviewed and audited versions remain distinct.
- MB: bank-authored financial statements retained by CafeF and exchange-disclosure
  mirrors linked from PHS. Actual attachment links were read from disclosure pages;
  unsuccessful guessed URLs remain failed candidates, never unavailable periods.
  For 2023Q2, the reviewed report was downloaded directly from HOSE:
  `https://staticfile.hsx.vn/Uploads/FinancialReport/300/20230815_20230815%20-%20MBB%20-%20BCTC%20hop%20nhat%20ban%20nien%202023%20soat%20xet%20va%20giai%20trinh.pdf`.
  Its Vietstock mirror has exactly the same PDF SHA-256.
- MB 2024Q1: a disclosure ZIP contains consolidated and separate PDFs. Only
  `MBB - Bao cao tai chinh hop nhat quy 1.2024..pdf` was extracted. Metadata records
  the immutable ZIP path/hash, member name and extracted PDF hash. Independent QA
  reopens the ZIP and verifies the member bytes against the PDF. The original ZIP
  is `data/raw/archives/MBB_2024Q1_exchange.zip`; the source URL is retained.

All access used ordinary unauthenticated public pages/downloads. FiinPro and
UltraViewer were not used. No bank or vendor credentials were requested.

## Observation and source dates

MB 2022Q4 and 2023Q4 stocks are directly reported prior-year-end comparative
columns in the 2023Q1 and reviewed 2024Q2 statements respectively. Raw rows
record `period` as the observation quarter, `source_report_period` as the later
statement period, and `source_column=prior year-end comparative`.
`report_period_end` refers to the source statement. These observations are neither
estimated nor interpolated; possible restatements must be reconciled against
original year-end reports before final sample inclusion.

Raw publication fields are immutable. The supplemental alias/publication register
links 187 lines to an official report with identical PDF bytes and five lines to
an identical reviewed page only (VPB 2020Q1, page 42). Page equivalence does not
prove whole-document equivalence. The register leaves 183 lines without a
resolved issuer publication date. A PHS posting date is not an issuer date.

## Review and reproducibility

- Scripts 16, 18, 20, 21, 23, 24 and 25 record checked values; OCR assists navigation
  and is never accepted automatically. Exact current-column text and retained
  page images support the transcriptions. Deposit categories reconcile to total
  customer deposits; MB organization/individual balances also reconcile.
- `code/19_build_public_panel.py` builds v4 from normalized copies of immutable
  raw lines, rejects duplicate keys, and calculates the 2020 mean CASA exposure.
- `qa/validate_all_sources.py` checks PDF, image/text and ZIP-member hashes,
  unique observations, raw-to-normalized values, panel lineage and flow basis.
- `code/Run-Replication.ps1` actually completed restore/verification, original
  package checks, panel rebuilding, source QA, R analysis gating and descriptive
  figures. Latest real R audit: `outputs/R_analysis/20261202T192318Z/`.
  The timestamps are UTC; the local date is 03 December 2026.
- R produced four descriptive figures in PNG and SVG. The three-bank 2020–2024
  CASA figure and event CASA figure were visually inspected. No inferential model
  was executed on the genuine pilot. Synthetic test outputs remain under QA.
- Working Word draft v3 has 2,232 narrative words, nine references, a 60-row pilot
  table and three figures. It is incomplete relative to the 6,000–8,000-word
  assignment, contains no hypothesis-test results, and has not been visually
  checked after Word pagination. It is not ready for submission.

## Remaining substantive work

1. Resolve the counterparty scope of reported deposit-interest expense; keep
   customer-only, all-deposit and unknown scopes separate. Complete assets,
   gross loans, interbank deposits and comparable quarterly expense series.
2. Reconcile reviewed/audited versus unreviewed versions, original year-end
   versus comparative values, and outstanding publication evidence.
3. Scale source acquisition to the candidate-bank inventory only after key-variable
   comparability is demonstrated. Three banks do not satisfy the model gates.
4. Obtain actual realized bucket rates if available. MB's reviewed 2023Q2 and
   2024Q2 notes show ranges despite an average-rate heading; these ranges have
   not been turned into realized quarterly rates or used for decomposition.
5. Run eligible real-data estimates and robustness, then write checked Results,
   Discussion, abstract and final conclusion. The approved title and H1/H2 remain.

The critical path uses public reports now. The Saturday FiinPro session is an
optional supplementary source, not a prerequisite for continued work.
