# Fidelity audit: independently checked facts, conflicts, and unknowns

Status date 2026-12-02. **Source-provenance tags:** `USER_SOURCE` (course file, teacher note, screenshot), `FILE_VERIFIED` (locally saved file opened), `PUBLIC_VERIFIED` (external author/publisher source checked), `INFERRED` (not direct evidence), `UNVERIFIED` (pending).

## Fixed factual disagreements

1. **Course code TCHE422 vs TCHE442:** the older proofread draft has TCHE422 (`04_VERSION_HISTORY/proposals/proofread_TCHE422_OLD_CODE.docx`). The corrected final phase1 proposal and topic registration plus course-group screenshots explicitly say TCHE442. **Use TCHE442**. `USER_SOURCE`/`FILE_VERIFIED`.
2. **Instructor's AI disclosure remark vs saved proposal:** teacher says missing in reviewed copy; corrected final TCHE442 DOCX contains AI disclosure on its final page. They may have reviewed different versions; no proof which specific file the teacher saw. **Do not accuse the teacher of error or claim the submitted copy was verified**. `USER_SOURCE` and `FILE_VERIFIED`, unresolved provenance.
3. **Phase1 deadline:** original instruction says Nov 16 2026; teacher's screenshot reply after Nov 16 class-chat question says “tối chủ nhật tuần này” (= contextual Sunday Nov 22). This is evidence of an extension communicated to the class, but does not explicitly spell out Nov 22 in the reply. **Include exact screenshot**. `USER_SOURCE`, interpretation marked `INFERRED`.
4. **Solo submission:** user and cover identify one member; feedback asks to notify instructor. No confirmation of teacher acknowledgement found. `UNVERIFIED`.
5. **Phase2 due date:** source states “Session 14 of the course”; no verified absolute date. Do not invent one. `USER_SOURCE`.

## Foundation paper numbers verified on published author copy

Author-hosted PDF of *Deposit Franchise Runs*:
https://pages.stern.nyu.edu/~asavov/alexisavov/Alexi_Savov_files/DSSW.pdf

Published bibliographic DOI: https://doi.org/10.1111/jofi.70034

The author-hosted PDF identifies the 714-bank filtered sample on **printed page 27** and displays **Table I, Panel B** on **printed page 28**, with sample observations 714 (December 2021), 714 (Feb 2023), and 685 (Feb 2024). Table I Panel B reports insured/uninsured deposit betas **0.216 / 0.332** in Dec 2021, **0.108 / 0.372** in Feb 2023, **0.332 / 0.571** in Feb 2024. Prior rounded Phase1 text gives **0.22 / 0.33** and **0.33 / 0.57**; these are valid rounded versions of the corresponding Table I rows but should be cited to Table I Panel B. These exact numbers and locators were verified in the public author-hosted PDF text from official publication, not inferred from teacher feedback. `PUBLIC_VERIFIED`.

**Caveat:** one NYU author-hosted PDF header says March 2026, while the final journal volume issue is June 2026; use final bibliographic details in course proposal, not author-copy cover as the issue metadata.

## Bank pilot: observations and accounting constraints

- File `03_DATA_PROVENANCE/pilot_FY2022_three_banks_six_observations.csv` includes **TCB, MBB, VPB × 2021Q4/2022Q4** only. Each row has reported demand deposits, customer deposits, note/page/report scope, and derived narrow CASA percentage. `FILE_VERIFIED`.
- TCB narrow CASA 2021 46.97695% and 2022 34.34097% matches the teacher's own cross-check. Wider TCB 2021 CASA with margin deposits 50.47085% approximates 50.5% published; different definition, not an error. `USER_SOURCE`/`FILE_VERIFIED`.
- TCB Q3 2022 quarterly deposit-interest-expense: 5,757,423 (9M YTD) − 3,553,426 (6M YTD) = **2,203,997 million VND**. These exact figures were recorded as sourced from the bank's official Q2/Q3 financial statements (Note 26) in prior Phase2 work; **the raw official Q2/Q3 PDF files are NOT physically included in this package**. Before new inference, re-download and inspect original note. Expense category may include interbank deposits. `FILE_VERIFIED claim in work note` but not independently bank-PDF revalidated within this package.
- VPBank Q3 2022 official IR landing page was located: https://www.vpbank.com.vn/quan-he-nha-dau-tu/bao-cao-tai-chinh/vas/2022/bao-cao-tai-chinh-quy-3-nam-2022 . The linked bank PDF has not been extracted/validated for expense notes in this package. `PUBLIC_VERIFIED landing` / `UNVERIFIED note`.
- MB Q3 2022 original PDF and specific interest-expense note have **not** been validated. `UNVERIFIED`.

## Not actual empirical observations

- `03_DATA_PROVENANCE/LEGACY_MOSTLY_EMPTY_bank_panel_annual.csv` has 90 annual rows: six TCB 2020–2025 rows filled and 84 other rows blank. TCB values are archival claims marked `official_audited_statement_checked` by an earlier assistant but their original bank PDFs are not included here. Do not assume source verification or use this as a quarterly panel.
- `03_DATA_PROVENANCE/DEPRECATED_EMPTY_bank_quarter_schema.csv` and market schema are only CSV column headers.
- `02_ACTIVE_WORK/data/CASA_Phase2_Data_Collection_Template_v4.xlsx` is primarily a source log and blank input template. The research panel has **not** been populated.
- `02_ACTIVE_WORK/code/run_casa_quarterly_v6.do` has **no evidence of Stata 17 execution**, model coefficients, p-values, regression plots or final causal claims. All estimation and paper Results remain pending.

## Known code risks (static, NOT Stata runtime bugs confirmed)

- v6 expects a present nonempty `bank_quarter_input.csv` with exact header names; such a populated file does not exist in this handoff. Running it now will stop deliberately.
- The Stata file contains `contract deposit_expense_scope` before the estimate block; if that variable has only missing values, this might fail, preventing subsequent coverage output. Verify this case using a synthetic isolated fixture and a real Stata 17 binary.
- Rate components are needed for a Shapley decomposition; most report rate bands are not realized quarterly bucket costs. The decomposition should not silently run with mixed rate definitions or a high residual represented as franchise effect.
- Some Stata code paths and small-cluster bootstrap options have not been smoke tested. Codex must check syntax/return codes in the real Stata 17 environment and preserve all logs.

## Tool and access boundaries

- User says Stata 17 exists on their Windows machine; no proof it is callable from the new Codex worktree. `USER_CONFIRMED` availability, **not agent-verified**.
- User says FiinPro account access is available; agent has no authenticated FiinPro connector/access in the prior session. Never ask to disclose credentials or promise to scrape paid pages without authorization. `USER_CONFIRMED` ownership, **not agent-verified**.
- Prior assistant's “I will autonomously do the entire project” was an intention, not evidence of completed data acquisition or Stata model runs.

## User intent constraints

- User wants Codex to take over the project end-to-end, not a new explanation-only checklist; prefers the agent to do all public data retrieval, data cleaning, code QA, stats and writing, asking only for genuinely unavoidable interventions.
- Researcher rejected unnecessary dashboards, AI sounding copy, fabricated values, automatic paper rewrites, repeated questions about already-known Stata 17/FiinPro access.
- Do not use the unrelated old “odd-lot” project as the canonical topic; it was superseded by CASA.
