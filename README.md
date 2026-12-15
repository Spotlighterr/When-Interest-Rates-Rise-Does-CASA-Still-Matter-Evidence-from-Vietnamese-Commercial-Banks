# When Interest Rates Rise, Does CASA Still Matter?

Evidence from Vietnamese Commercial Banks. Individual FTU TCHE442 submission by Vũ Đức Huy.

## Current report - 15 December 2026

Revised following the instructor's Phase 2 feedback and two independent reviews. [Report PDF](<deliverables/2026-12-15-revised/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks.pdf>) and [editable Word](<deliverables/2026-12-15-revised/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks.docx>).

The report has 38 PDF pages (39 pages in Word, each with its own updated TOC). The main article contains 6,958 whitespace-separated words, or 7,013 including the cover; TOC, references and appendices are excluded. See [revision checks](verification/revision_20261215_v2/report_audit.json) and [feedback response](docs/JOINT_REVISION_20261215.md).

## Analysis and interpretation

The main panel contains 20 commercial banks and 320 bank-quarter observations in 2021-2024, with 2020 CASA exposure. The revised analysis separates Hike (2022Q3-Q4), Adjust (2023Q1-Q2), and Later (2023Q3-2024Q4), using quarterly NB151 expense as the primary outcome. These are post-review specifications, not preregistered tests.

The Hike coefficient is 0.043755 log points per 10-percentage-point increase in baseline CASA, with wild-bootstrap p = 0.210521. None of the three primary window coefficients rejects at 5% after Holm adjustment. Size, state-majority and sample-exclusion checks are reported. Differential pretrends and concurrent shocks prevent causal interpretation. Customer-only expense scope remains unresolved; realized category-level rates and corporate-deposit controls remain unavailable for the proposed decomposition and controls.

## Files and reproduction

`code/R/15_casa_analysis_20261215.R` produces the revision results in `results/revision_20261215_v2/`. R ran 26 wild-bootstrap tests with 9,999 draws each, including all three windows for the balanced 16-bank restriction. All three preperiod placebo results are generated directly by R15. Table 5 reports all windows; Table A4 reports exploratory size and ownership interactions, which weaken when entered jointly. The 480-row frozen input is distinct from the generated 320-row estimation panel. The private replication archive was extracted and executed successfully; eight key CSVs matched the original run byte for byte. Independent Python estimates matched the R coefficients within numerical tolerance.

This public snapshot excludes licensed FiinPro exports, observation-level vendor panels, the private workbook and replication ZIP, and original internal presentation templates. A complete rerun requires legitimately obtained inputs and the paths used by the scripts. The public repository alone is not a complete clean-machine reproduction package. No Stata execution is claimed.

The previous report, presentation and Vietnamese learning guide remain under `deliverables/2026-12-10/` as historical artifacts. The slides and guide have not been updated to the revised results. The new private submission ZIP contains exactly PDF, Word, Excel and the replication ZIP; no presentation, LaTeX or learning guide.

This snapshot is published on `main`; earlier local history is preserved separately.
