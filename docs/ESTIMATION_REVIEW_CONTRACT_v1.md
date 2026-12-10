# Interpretation and release checks before seeing the enlarged sample

This is a dated project analysis plan, not a publicly registered preregistration. Keep the approved title and the original proposal. Any later substantive departure must be explained and versioned.

| Component | Decision fixed before enlarged-data estimation | Release condition |
|---|---|---|
| Exposure | Mean narrow CASA in 2020, at least three observed quarters; separately disclosed nonterm savings are not silently added | Comparable numerator and denominator; actual observed baseline |
| Main window | 2021Q1–2024Q4; tightening 2022Q3–2023Q2; easing 2023Q3–2024Q4 | Calendar and regime coding checked |
| H1 | Smaller increase in matched deposit funding cost for higher baseline CASA; predicted tightening interaction negative | Expense counterparty scope and denominator verified first |
| H2 | Smaller decline/stronger growth in absolute demand deposits; primary outcome log demand balances; predicted interaction positive | Positive observed balances, baseline and controls complete |
| Secondary CASA | Percentage-share outcome | Do not infer retention from share alone; inspect both numerator and denominator |
| Fixed effects | Bank and quarter fixed effects with lagged size and loan/deposit controls as coded | Required regressors retained and sample matches estimator rows |
| Uncertainty | Bank-clustered SE; Webb wild-cluster bootstrap for specified primary interaction, 9,999 draws | Report bank count, finite-sample limitations and exact implementation |
| Robustness | Balanced panel, year-on-year, 2021 exposure, narrower window, placebo and event-study/pre-event test | Only branches whose required data exist; retain skipped statuses |
| Decomposition | Exact base-rate identity plus order-neutral Shapley alternative | Matched realized bucket rates and reported average balances; source evidence |

For the main H2 and event-study branches, current code requires 150 complete rows and 12 banks. Other branches have their own explicit thresholds, including 100 rows/10 banks. These are project safeguards, not guarantees of statistical adequacy and not R limitations. The planned 15–20-bank count does not override field-level comparability. Do not lower gates just to obtain a table; any documented change requires a substantive justification before interpreting results.

For each released model retain the exact input hash, sample keys, dropped/missing observations, formula, coefficient table, cluster count, bootstrap settings and logs. An imprecise estimate is inconclusive. A wrong-signed estimate must be discussed rather than silently changing hypotheses. A pre-trend test that fails to reject is not proof of parallel trends. The implemented joint event-study pre-test is a clustered Wald test, not a joint wild-bootstrap test.

Discuss SCB-related confidence shocks, corporate-bond stress, ownership, business models and depositor composition as possible confounders. Bank and quarter fixed effects do not remove bank-specific concurrent shocks. Do not label the coefficients causal, and do not rename a decomposition residual as a franchise effect.

Final release requires actual estimates and diagnostics, updated data dictionary/coverage, checked source definitions, literature synthesis meeting the course requirement, an English paper of 6,000–8,000 words with honest AI disclosure, and rendered page/table/figure inspection. The present descriptive draft and working replication archive do not meet that final release condition.
