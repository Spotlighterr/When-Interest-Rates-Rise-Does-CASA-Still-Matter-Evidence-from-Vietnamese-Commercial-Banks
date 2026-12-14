# When Interest Rates Rise, Does CASA Still Matter?

Evidence from Vietnamese Commercial Banks. Individual FTU TCHE442 submission by Vũ Đức Huy.

## Current submission - 10 December 2026

Handoff filenames and instructions were rechecked on 14 December 2026. The local
delivery contains only presentation v2; superseded slides are archived separately.
Report, disclosure, data, guide and current presentation contents are unchanged.

- [Report PDF](<deliverables/2026-12-10/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks.pdf>) and [editable Word](<deliverables/2026-12-10/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks.docx>).
- [Presentation v2](<deliverables/2026-12-10/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks - Thuyết trình v2.pptx>) and [slide PDF](<deliverables/2026-12-10/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks - Thuyết trình v2.pdf>).
- [Vietnamese study guide](<deliverables/2026-12-10/When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks - Học bài.pdf>).

The report has 36 pages. The main article has 7,897 whitespace-separated words,
including abstract, main tables and disclosure; 7,952 including the cover.
TOC, references and appendices are excluded from that limit. See `verification/article_word_count.json`.

The presentation has 16 slides for approximately 15 minutes. Twelve slides use
the original top-bar master. English speaker prompts are in PowerPoint Notes;
enable Presenter View. Native PowerPoint rendering and text-bound checks passed.

## Findings and boundaries

The estimation panel covers 20 commercial banks and 320 quarters during 2021-2024,
with pre-event 2020 CASA exposure. Higher-CASA banks have lower descriptive cost
levels; the main estimates do not establish smaller cost increases or stronger
non-term balance retention. Differential pretrends and concurrent shocks prevent
causal interpretation. Category-level realized rates are unavailable for the
composition-versus-repricing decomposition. Corporate-deposit controls are not
included; candidate catalog fields still require coverage and definition checks.

## Files and reproduction

`code/` contains acquisition, cleaning, R analysis and document/slide-building
programs. `qa/` contains checks. `results/` contains aggregate model outputs used
in the report, including the reported wild-cluster bootstrap results.
The named LaTeX source, cover and figures accompany the report.

This public snapshot excludes licensed FiinPro exports, observation-level vendor
panels, the private replication ZIP, original internal design decks and temporary
files. A complete analysis rerun requires legitimately obtained inputs matching
the scripts' schemas and local directory structure. Their exclusion is intentional;
this repository does not claim a clean-machine rerun using public files alone.
The original presentation templates are local inputs; the editable derivative is
included. R ran locally; no Stata execution is claimed.

This snapshot is published on `main`. Earlier local history, including large source
archives, remains preserved separately in the original working repository.
