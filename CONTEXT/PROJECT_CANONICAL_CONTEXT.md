# Canonical project context: CASA research, FTU Group 2

**As of 2026-12-02.** This is a source-grounded reconstruction of durable project choices; it is NOT a verbatim old-chat export.

## Owner, class, assignment, registered question

- Owner: Vũ Đức Huy; student ID `2412340057`; Group number **2**; submission explicitly described as **individual**. **Teacher has not yet been shown as having acknowledged the solo status**; teacher explicitly requests that Group 2 report/confirm it.
- Course `TCHE442(2627-HK1)GD2.2`, instructor Nguyễn Đạt. Earlier proofread artifacts had incorrect course code `TCHE422` and must NOT be copied as canonical.
- Approved title: **When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks.** Keep title unless the user changes it.
- Foundation: Drechsler, Savov, Schnabl & Wang (2026), *Deposit Franchise Runs*, *Journal of Finance* 81(3), 1573–1617, DOI `10.1111/jofi.70034`.
- Original course document calls the entire task a **two-phase midterm research project**; the user colloquially calls Phase 2 the **Final Assignment**. Do not mistake it for an unrelated end-of-term paper.
- Phase 1: proposal approved as meeting requirements, **provisional 25/30**, not a final mark. Submission date on the latest proposal is 22 Nov 2026; the original Phase1 deadline was 16 Nov. A screenshot from the course chat contains the teacher's “tối chủ nhật tuần này” reply to a deadline question on the week of Nov 16; this supports, but is not an explicit written 22 Nov calendar date. Do not invent confirmed permission beyond the screenshot.
- Phase2 deadline: **Session 14**, calendar date not verified. Submission location and late policy were placeholders/unconfirmed in rubric.

## Original Phase2 grading and format

The original six-page rubric requires a **6,000–8,000 word full empirical research article in academic English**, with:
1. Abstract & keywords (~200 words)
2. Introduction (including the exact foundation/gap statement logic and main findings)
3. Literature review & hypothesis development (foundation plus at least four other studies)
4. Data and methodology (sample, variables, descriptive stats, model)
5. Empirical results (estimates/tables/figures, comparison with foundation)
6. At least one robustness check (alternative measure/specification/subsample)
7. Conclusion (findings, Vietnam implications, limitations/future work)
8. References and appendix

Deliver **paper, final dataset, and code/do-file**. A4, Times New Roman 12, 1.5 line spacing, page numbers, name `GroupNumber_Phase2`. Original rubric has Phase2 20 points design/data, 25 results/robustness, 15 writing; 10 teamwork and contribution; total suggested marking 100 including Phase1. AI tool and its actual use must be disclosed at the end of submission. The teacher's feedback says add a one-line AI-use statement even if no AI used.

## Research goal — the decisions that matter

Question: Did Vietnamese commercial banks that entered the 2022 rate hikes with higher CASA experience smaller increases in **customer-deposit cost**, and did they retain **demand-deposit balances** better? Study pricing AND quantity, not CASA cost advantage alone.

Sample planned (not collected): ~15–20 banks, quarterly 2019Q1–2024Q4, potentially unbalanced. Baseline exposure: average **narrow comparable CASA in 2020Q1–Q4** if at least 3 quarters available. Main panel proposed 2021Q1–2024Q4. Phase1 reference quarter 2022Q2; policy changes 23 Sep/25 Oct 2022. Proposed tightening+repricing 2022Q3–2023Q2, easing 2023Q3–2024Q4. These are **working definitions**, not uniquely identified policy effects.

**H1:** High initial CASA correlates with a smaller increase in funding cost; crucially raw mean cost is mechanically linked to composition. Treat composition-vs-within-bucket-repricing as a **core research requirement**, not decorative optional analysis. Separate identifiable pieces only when equivalent **realized quarter deposit rates by bucket** or valid source components exist. If unavailable, explicitly state pricing/franchise mechanism cannot be identified; do not fabricate rates from SBV ceilings.

**H2:** Working directional prediction: banks with higher pre-tightening CASA suffer smaller decline (or greater growth) in absolute demand-deposit balances when rates rise, consistent with transactional relationships/switching costs. Primary quantity outcome log demand-deposit balances, CASA fraction secondary. A negative estimated interaction contradicts directional prediction (subject to uncertainty), insignificance is inconclusive. The teacher said the old undirected H2 was unfalsifiable.

Model: bank FE + quarter FE; pre-CASA × regime; parsimonious lagged controls such as log assets and LDR; cluster SE by bank; small-cluster wild bootstrap if executable and scientifically appropriate. Event-study quarter interactions serve mainly as pretrend visualization. Placebo, alternative 2021 exposure, YoY changes, balanced panel, corporate-depositor exposure if available. Avoid false causal interpretation: high-CASA banks may have different corporate funding, SCB/corporate bond shock exposure, and regulatory ceiling sensitivity. Quarter FE alone cannot eliminate heterogeneous shocks.

**Foundation-paper connection:** 2026 JF paper provides deposit-franchise/run mechanism (cheap deposit relationships have value but can erode if balances leave). 2017 QJE *Deposits Channel of Monetary Policy* is closer to the pass-through and outflow pricing mechanism. The Vietnam study deliberately does not claim U.S. structural valuation, insured/uninsured depositor split, bank-run probability or individual depositor movement.

## Accounting and empirical data truth

- Narrow CASA numerator: demand/current-account **customer** deposits; denominator: **all customer deposits in same scope**, including special/margin categories in denominator unless reported definitions provide reasons to separate. Keep optional broader margin-inclusive comparison distinct.
- Six year-end pilot records 2021Q4/2022Q4 for TCB, MB, VPB exist; 2021 comparatives were taken from FY2022 audited consolidated statement; **not a continuous 2019–2024 panel**.
- TCB 2021 narrow CASA: 147,861,145 / 314,752,525 = ~46.97695%; 2022: 123,079,324 / 358,403,785 = ~34.34097%. TCB's published 2021 50.5% uses wider margin-inclusive basis; not a contradiction.
- TCB 2022Q3 Note 26: 9M YTD deposit-interest expense **5,757,423 million VND**, minus Q2 6M YTD **3,553,426**, equals **2,203,997 million VND quarterly flow**. Customer-only vs interbank scope **not established from label alone**.
- VPB official 2022Q3 consolidated report landing page identified, extraction of note and scope **not complete**.
- MBB official IR archive known, direct Q3 report and note **not yet complete**.
- `02_ACTIVE_WORK/data/CASA_Phase2_Data_Collection_Template_v4.xlsx` is a multi-sheet collection **template**; bank_quarter_input contains only headers. `03_DATA_PROVENANCE/LEGACY_MOSTLY_EMPTY_bank_panel_annual.csv` contains 90 annual rows for 2020–2025, of which six Techcombank rows contain numerical claims and the other 84 are empty placeholders. Those six row sources require re-verification; this is NOT a comparable 15–20 bank quarterly panel.
- FiinPro access belongs to student, but is not automatically available to Codex. Public original statements are preferred fallback; no fake access claims, no credentials in prompt.
- Stata v6 is unexecuted in prior environment; local Windows machine has Stata 17 per student but executable must be detected and tested.

## Historical evolution (not all original chat lines)

- Around 13 Nov 2026: project selection/initial project kit. Early unrelated stock odd-lot materials were superseded by the approved CASA topic. Group2 individual project chosen.
- Mid-Nov: early annual bank-panel idea (~2020–2025) yielded empty CSV skeleton and an explicitly preanalysis manuscript. **No empirical data** were collected in this old skeleton.
- Mid-Nov: revision toward **quarterly 2019Q1–2024Q4** around 2022 hikes; later v2/v3/v4/v5/v5.1 added official source checks, 3-bank six-observation FY2022 pilot, cleaner hypotheses, more cautious methods, early Stata templates, research gap log.
- 21–22 Nov: instructor/course-code corrections; canonical `TCHE442`, Phase1 submitted as Group2 individual; AI disclosure appended in saved final. Teacher feedback later says missing disclosure in copy he saw. **Leave disagreement unresolved**, include disclosure in Phase2 and clarify to teacher if needed.
- Early Dec: instructor's substantive Phase1 feedback arrived, approx 25/30 provisional. Project moved to Phase2 empirical research. New H1 decomposition, H2 directional, cost-scope checks, smaller model; Stata v6, workbook v4, Q3 source queue v4 prepared but **not fully executed**.
- 2 Dec: student confirmed Stata 17 locally and FiinPro access, then chose Codex for multi-file automated collection and reproducible empirical pipeline. Student explicitly dislikes being asked to do manual exports unless unavoidable; prefers the agent to own the research and code.

## Voice and behavioral constraints

Write naturally and precisely, avoid unnatural AI prose. Do not ask for decisions already answered; do not ask for manual FiinPro exports as default; no unrequested dashboard. Keep early source data and proof of teacher comments. Prompt for unavoidable permissions only. Give realistic completed vs outstanding reports, no fake model outputs.

## Known status at handoff

Current package is **a fully documented research starting point, not a completed Phase 2 paper**. The previous assistant promised too much (automatically collecting 15–20 banks and running Stata), even though the environment did not support authenticated FiinPro or Stata execution. Treat those promises as *goals*, not completed work.
