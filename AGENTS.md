# AGENTS.md — CASA Phase 2 autonomous research project

You are working on a student's **individual** FTU banking research assignment. Read `00_START_HERE.md`, `CONTEXT/PROJECT_CANONICAL_CONTEXT.md`, the original course PDF, the teacher feedback DOCX and the latest TCHE442 proposal DOCX **before** editing code or writing the paper. Never pretend to have read the old ChatGPT transcript.

## Scope and research integrity
- Preserve the approved title/topic and the teacher's constraints. You may propose changes to the researcher if empirical infeasibility is documented, but do not silently pivot.
- No invented, simulated, interpolated or zero-filled figures as genuine bank observations. Synthetic test data may be used **only for unit tests** under a clearly labelled fixtures folder; NEVER merge test fixtures into research data.
- Store originals as immutable `data/raw/`, maintain full source log (bank, company report URL, publication date, report date, quarter, report scope, note, printed page, unit, definitions, transcription/calculation).
- Use audited/official bank statements over secondary summaries. Do not mix consolidated and separate statements; keep YTD and standalone quarter flows distinct.
- Explicitly distinguish customer-only, all-deposit and unknown expense scopes; avoid invalid denominators. Keep bank-published CASA and narrow comparable CASA definitions distinct.
- SBV legal ceilings, end-of-quarter listed rates and advertised rate bands are **not** observed realized deposit rates. Do not use them to claim identified repricing effects.
- Keep H1 composition/repricing issue and H2 directional test central; avoid causal claims given confounding and small sample.
- Respect bank website terms, FiinPro licensing and personal account permissions. No credential/OTP/cookie/license collection or secret storage in repo.
- Run Stata 17 via local installed executable if actually accessible. If not, document that and use Python for separate validation; never claim Stata ran without a real log and exit code.
- Check source notes against `CONTEXT/FACT_CHECK_AND_CONFLICTS.md`; do not silently inherit old AI assertions.
- Preserve originals, keep Git checkpoints, maintain reproducibility. No final empirical result until data and code both pass checks.

## Owner priorities
The researcher wants autonomous work and **does not want to export FiinPro or run Stata manually** if the agent can avoid it. Ask only for unavoidable authentication, licensed-source authorization or irreversible research choices. The researcher already reported Stata 17 on Windows and FiinPro account access. They prefer concise, accurate, natural prose, no grandiose AI-style wording or dashboard.

## Required outputs
1. official bank financial source inventory and accounting audit;
2. genuine bank-quarter data with provenance, data dictionary and coverage matrix;
3. clean Stata 17 do-file, real execution logs, tables/figures and robustness;
4. 6k–8k-word English research report matching original rubric and actual estimates;
5. exact replication package (raw source index, clean panel, do-file, logs, outputs) plus honest AI-use disclosure.

## First action
Read before modifying. Produce a concise audit of the current directory and its contradictions. Use official Q3 2022 TCB/MBB/VPB source-note verification as the first empirical task, not a rewrite of Phase1 text.
