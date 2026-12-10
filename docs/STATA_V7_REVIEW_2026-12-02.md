# Stata v7 candidate review — 2 December 2026

Original: `02_ACTIVE_WORK/code/run_casa_quarterly_v6.do` (unchanged).
Candidate: `code/run_casa_quarterly_v7.do`.

This is a targeted static revision, not proof of Stata execution or a final
validated estimation pipeline. No Stata executable is currently accessible.

| v6 behavior | v7 candidate behavior | Reason |
|---|---|---|
| Numeric conversion errors captured and ignored | Confirm column exists; convert string numeric values without suppressing conversion failures | Malformed research input must stop the run |
| Negative derived expense replaced with missing | Preserve a negative-flow flag and fail assertion | Do not silently discard an accounting inconsistency |
| Adjacent YTD difference without counterparty-scope equality check | Also require matching expense_scope strings | Prevent differencing differently classified expense series; equal unknown scopes still do not establish customer-only scope |
| Endpoint reshape proceeds on empty or single-endpoint data | Require both endpoint rows per bank and a nonempty endpoint set | Missing realized rates should skip decomposition before reshape |
| Long event-model names constructed from outcome variables | Explicit short model names | Avoid storage-name expansion risks; actual runtime remains to be tested |
| Output names refer to v6 | Separate v7 output names | Preserve original-version outputs |

The economic question, exposure year, analysis windows and original working
sample thresholds have not been changed.

## Correction to a handoff concern

`CONTEXT/FACT_CHECK_AND_CONFLICTS.md` flags `contract deposit_expense_scope` on an
all-missing variable as a possible issue. Stata's official documentation states
that missing values are retained unless `nomiss` is specified. Do not present
that inherited suspicion as a confirmed runtime bug. Test it on Stata 17.
Source: https://www.stata.com/manuals/dcontract.pdf

## Remaining tests and methodological work

- Actual Stata 17 runtime, schema failures, all-missing optional variables, source
  period/scope changes, negative YTD differences, absent endpoints and bootstrap.
- Count banks and observations from the exact complete-case sample of every
  model, including all controls; the inherited v6 gates are not sufficient proof.
- Export every fitted model and failed diagnostic explicitly. Inherited optional
  `capture noisily` paths must not become silently unreported failures.
- Match reported expense scope to all relevant liabilities before any all-deposit
  fallback. No source has yet been accepted as customer_only or all_deposits.
- Period-end weights may not equal the average-balance weights implicit in expense
  rates. Do not interpret a Shapley residual as a uniquely identified franchise
  effect even if component rates later become available.
- Synthetic runtime fixtures must remain isolated from research observations.

Runtime test uses `code/06_check_stata_runtime.py` and a dated batch log; an actual
Stata 17 marker, process exit code and absence of Stata error codes are all needed.
Batch route: https://www.stata.com/support/faqs/windows/batch-mode/
