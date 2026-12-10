source(".Rprofile")
source("code/R/05_cost_decomposition.R")
# SYNTHETIC TEST ONLY: arithmetic and invalid-input cases, never empirical data.
base <- list(bank_code="SYNTHETIC_TEST_ONLY",year=2022,quarter=2,demand_rate_avg_pct=0.2,
  other_customer_rate_avg_pct=4,avg_demand_deposits_mn=40,avg_other_customer_deposits_mn=60,
  rate_measure_type="quarterly_realized_avg",rate_period_basis="quarter",
  balance_average_basis="reported_period_average",deposit_expense_scope="customer_only",
  rate_source_evidence="SYNTHETIC_TEST_ONLY",balance_source_evidence="SYNTHETIC_TEST_ONLY")
current <- base;current$quarter <- 3;current$demand_rate_avg_pct <- 0.3
current$other_customer_rate_avg_pct <- 6;current$avg_demand_deposits_mn <- 30
current$avg_other_customer_deposits_mn <- 70
x <- decompose_customer_cost(base,current)
stopifnot(abs(x$base_implied_cost_pct-2.48)<1e-12,abs(x$current_implied_cost_pct-4.29)<1e-12,
          abs(x$composition_base_rates_pp-0.38)<1e-12,
          abs(x$repricing_current_weights_pp-1.43)<1e-12,
          abs(x$composition_shapley_pp-0.475)<1e-12,abs(x$repricing_shapley_pp-1.335)<1e-12)
must_fail <- function(a,b) stopifnot(inherits(try(decompose_customer_cost(a,b),silent=TRUE),"try-error"))
for (field in c("demand_rate_avg_pct","avg_demand_deposits_mn","rate_source_evidence")) {
  bad <- current;bad[[field]] <- NA;must_fail(base,bad)
}
for (type in c("range","ceiling","annual_realized_avg","unknown")) {
  bad <- current;bad$rate_measure_type <- type;must_fail(base,bad)
}
bad <- current;bad$balance_average_basis <- "mean_quarter_end_proxy";must_fail(base,bad)
bad <- current;bad$deposit_expense_scope <- "all_deposits";must_fail(base,bad)
bad <- current;bad$bank_code <- "OTHER_BANK";must_fail(base,bad)
bad <- current;bad$avg_demand_deposits_mn <- -1;must_fail(base,bad)
must_fail(current,base)
current$customer_deposit_cost_pct <- 4.5
stopifnot(abs(decompose_customer_cost(base,current)$current_observed_minus_implied_pp-0.21)<1e-12)
bad <- current;bad$customer_deposit_cost_pct <- c(1,2);must_fail(base,bad)
bad <- current;bad$customer_deposit_cost_pct <- Inf;must_fail(base,bad)
writeLines("PASS: SYNTHETIC TEST ONLY; exact identities, invalid rates/scopes/weights, evidence requirements and explicit observed-cost discrepancy.","qa/results/R_cost_decomposition_v1.txt")
cat("CASA_R_COST_DECOMPOSITION_TEST_OK\n")
