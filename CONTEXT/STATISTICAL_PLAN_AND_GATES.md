# Preanalysis protocol and feasibility gates

These are **working choices**, subordinate to teacher feedback and actual verified data.

## Gate 1: Audit the three banks
- Retrieve official TCB, MBB, VPB Q2 and Q3 2022 CONSOLIDATED BCTC.
- Confirm bank-quarter demand deposits, all customer deposits, deposits of other credit institutions, and report scope.
- Read notes on deposit-interest expense, type of expense (customer-only vs aggregate deposits vs unknown), quarterly/YTD basis, financial units. Read source footnote and exact printed page.
- For Q3 quarterly flow subtract current 9M YTD less adjacent Q2 6M YTD only when definitions match. Do not infer customer-only from the denominator used in management KPI alone.

## Gate 2: Coverage and model selection
- Record missingness and comparability for every planned variable; retain 15–20 banks only if source coverage supports.
- Define H1 funding-cost sensitivity only if matching numerator and denominator exists. If customer-specific cost not available, **do not silently substitute** total interest expense or mixed bank liabilities.
- H1 decomposition must distinguish composition (share changes) vs within-deposit-type repricing; only identifiable with realized comparable bucket rates (not SBV ceilings). If not measured, transparently limit the claim and consider bounding or descriptive mechanisms, subject to methodological approval.
- H2 must be directional and falsifiable: demand balances, not just CASA share; pre-shock CASA 2020.

## Gate 3: Stata 17 and replication
- Exact Stata path on the owner's Windows machine; run a tiny isolated sample fixture, inspect exits/logs. No synthetic test input in final dataset.
- Validate panel uniqueness, quarter units, missingness, no invented rows, flow conversion, rate units, sample bank count.
- Bank FE + quarter FE, interaction of initial CASA with tightening and easing; pretrend event plots descriptive, placebo, checks, small-cluster inference. No causality claims without adequate identification.
- Save model tables, logs, raw source references and cleaned data provenance.

## Gate 4: Writing
- Only write Phase2 empirical Results after real Stata outputs; 6000–8000 English words, full original rubric structure, accurate citations and contribution/AI disclosure.
- Clear interpretation of sign magnitude, units (% vs percentage points), identification limitations and robustness; compare results to foundation paper without claiming structural replication.
