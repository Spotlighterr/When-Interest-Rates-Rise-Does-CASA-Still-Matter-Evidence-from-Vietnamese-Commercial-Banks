# Exact two-bucket accounting identities. Never substitute listed/ceiling rates
# or quarter-end CASA weights for reported period-average balances.
decompose_customer_cost <- function(base, current) {
  required <- c("bank_code","year","quarter","demand_rate_avg_pct",
    "other_customer_rate_avg_pct","avg_demand_deposits_mn","avg_other_customer_deposits_mn",
    "rate_measure_type","rate_period_basis","balance_average_basis","deposit_expense_scope",
    "rate_source_evidence","balance_source_evidence")
  for (row in list(base,current)) {
    if (!all(required %in% names(row))) stop("Decomposition schema incomplete")
    if (any(vapply(row[required],length,integer(1))!=1L)) stop("One bank-quarter per argument required")
    if (any(vapply(row[required],function(v) is.na(v)||!nzchar(trimws(as.character(v))),logical(1))))
      stop("Decomposition requires observed rates, average balances and source evidence")
    if (row$rate_measure_type!="quarterly_realized_avg" || row$rate_period_basis!="quarter")
      stop("Only realized quarterly bucket rates accepted")
    if (row$balance_average_basis!="reported_period_average")
      stop("Reported period-average balances required; quarter-end proxies not accepted")
    if (row$deposit_expense_scope!="customer_only") stop("Matched customer-only scope required")
    numeric <- c("year","quarter","demand_rate_avg_pct","other_customer_rate_avg_pct",
                 "avg_demand_deposits_mn","avg_other_customer_deposits_mn")
    if (!all(vapply(row[numeric],function(v) is.numeric(v)&&is.finite(v),logical(1))))
      stop("Finite numeric measurements required")
    if (row$quarter!=trunc(row$quarter)||!row$quarter %in% 1:4||row$year!=trunc(row$year))
      stop("Invalid quarter/year")
    if (row$avg_demand_deposits_mn<0||row$avg_other_customer_deposits_mn<0||
        row$avg_demand_deposits_mn+row$avg_other_customer_deposits_mn<=0)
      stop("Invalid average balances")
  }
  if (base$bank_code!=current$bank_code) stop("Cannot decompose across different banks")
  if (4*base$year+base$quarter>=4*current$year+current$quarter) stop("Base must precede current")
  share <- function(r) r$avg_demand_deposits_mn/(r$avg_demand_deposits_mn+r$avg_other_customer_deposits_mn)
  sb <- share(base);st <- share(current)
  db <- base$demand_rate_avg_pct;dt <- current$demand_rate_avg_pct
  ob <- base$other_customer_rate_avg_pct;ot <- current$other_customer_rate_avg_pct
  cb <- sb*db+(1-sb)*ob;ct <- st*dt+(1-st)*ot
  composition_base_rates <- (st-sb)*(db-ob)
  repricing_current_weights <- st*(dt-db)+(1-st)*(ot-ob)
  composition_shapley <- (st-sb)*((db+dt)/2-(ob+ot)/2)
  repricing_shapley <- (sb+st)/2*(dt-db)+(1-(sb+st)/2)*(ot-ob)
  stopifnot(abs((ct-cb)-composition_base_rates-repricing_current_weights)<1e-10,
            abs((ct-cb)-composition_shapley-repricing_shapley)<1e-10)
  # If an independently observed matched cost exists, preserve the discrepancy.
  # Never rename that discrepancy, or the repricing term, as a causal franchise effect.
  residual <- function(row,cost) {
    observed <- row$customer_deposit_cost_pct
    if (is.null(observed)) return(NA_real_)
    if (length(observed)!=1L||!is.numeric(observed)) stop("Invalid observed cost")
    if (is.na(observed)) return(NA_real_)
    if (!is.finite(observed)) stop("Invalid observed cost")
    observed-cost
  }
  data.frame(bank_code=base$bank_code,base_period=sprintf("%dQ%d",base$year,base$quarter),
    current_period=sprintf("%dQ%d",current$year,current$quarter),base_share=sb,current_share=st,
    base_implied_cost_pct=cb,current_implied_cost_pct=ct,change_pp=ct-cb,
    composition_base_rates_pp=composition_base_rates,repricing_current_weights_pp=repricing_current_weights,
    composition_shapley_pp=composition_shapley,repricing_shapley_pp=repricing_shapley,
    base_observed_minus_implied_pp=residual(base,cb),current_observed_minus_implied_pp=residual(current,ct),
    interpretation="Accounting identity; no causal franchise or depositor-loyalty interpretation")
}
