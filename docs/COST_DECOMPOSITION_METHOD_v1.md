# Cost decomposition: implemented, not empirically estimated

Implementation: `code/R/05_cost_decomposition.R`; real-input runner: `code/R/06_run_cost_decomposition.R`. The wrapper records actual R execution and return codes. The default input remains public panel v6.

For customer-only deposits let s be the reported period-average demand balance divided by total period-average customer balances. Let rD and rO be annualized realized quarterly average rates, in percentage points, for demand and all remaining customer deposits. The implied cost is c = s rD + (1-s) rO. Quarter-end balances and advertised rates are not admissible substitutes.

Relative to base quarter b, the exact accounting identity is:

    c_t - c_b = (s_t-s_b)(rD_b-rO_b)
                + s_t(rD_t-rD_b) + (1-s_t)(rO_t-rO_b)

The first term holds base rates fixed (composition); the remaining terms use current weights (repricing). An order-neutral Shapley alternative averages the two possible orders:

    composition = (s_t-s_b) * [(rD_b+rD_t)/2 - (rO_b+rO_t)/2]
    repricing   = [(s_b+s_t)/2]*(rD_t-rD_b)
                  + [1-(s_b+s_t)/2]*(rO_t-rO_b)

Both sums are checked numerically. Any difference between independently observed matched customer cost and the implied two-bucket cost is retained as a discrepancy. Neither repricing nor that discrepancy is a causal estimate of a franchise or depositor-loyalty effect. Rates must share the same annualization convention and averaging period; heterogeneous within-quarter aggregation can create a discrepancy even when the arithmetic is correct.

The runner compares eligible quarters after 2022Q2 with that bank's observed 2022Q2 base. It lists missing required fields and produces no decomposition coefficients when observed rates, reported average balances or evidence fields are absent. Missing values are not converted to zero. Complete but invalid numeric input stops execution.

Current public data lack required average-balance/evidence fields and realized bucket rates. Real-input preflight executed successfully with `executed=false`; this is a successful data-availability check, not an estimated decomposition. The separate unit test uses explicitly synthetic inputs to check identities, invalid scopes/rates/weights, source-evidence requirements and discrepancies. Those values are never research observations.
