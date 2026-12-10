# Pure transformations shared by the audit and analysis runner.
prepare_casa_panel <- function(input) {
  d <- data.table::copy(data.table::as.data.table(input))
  required <- c("bank_code", "year", "quarter", "report_scope", "deposit_expense_scope",
                "expense_period_basis", "rate_measure_type", "demand_deposits_mn",
                "customer_deposits_mn", "interbank_deposits_mn", "margin_deposits_mn",
                "special_deposits_mn", "deposit_expense_ytd_mn", "deposit_expense_quarter_mn",
                "total_assets_mn", "gross_loans_mn", "state_owned_flag", "corporate_deposit_share",
                "demand_rate_avg_pct", "other_customer_rate_avg_pct")
  if (!all(required %in% names(d))) stop("Input schema incomplete")
  if (!"deposit_expense_annual_mn" %in% names(d)) d[, deposit_expense_annual_mn := NA_real_]
  numeric_fields <- setdiff(required, c("bank_code", "report_scope", "deposit_expense_scope",
                                       "expense_period_basis", "rate_measure_type"))
  numeric_fields <- c(numeric_fields,"deposit_expense_annual_mn")
  for (field in numeric_fields) {
    text <- trimws(as.character(d[[field]]))
    value <- suppressWarnings(as.numeric(text))
    if (any(!is.na(text) & nzchar(text) & is.na(value))) stop("Invalid numeric input: ", field)
    if (any(!is.na(value) & !is.finite(value))) stop("Non-finite input: ", field)
    data.table::set(d, j = field, value = value)
  }
  if (!nrow(d) || anyNA(d[, .(bank_code, year, quarter, report_scope)]) ||
      any(!nzchar(d$bank_code)) || any(d$quarter != trunc(d$quarter)) ||
      any(!d$quarter %in% 1:4) || any(d$year != trunc(d$year)) ||
      any(!d$year %in% 2019:2026)) stop("Invalid panel keys")
  if (anyDuplicated(d[, .(bank_code, year, quarter)])) stop("Duplicate bank-quarter")
  if (any(d$report_scope != "consolidated")) stop("Only consolidated panel accepted")
  if (anyNA(d$deposit_expense_scope) ||
      any(!d$deposit_expense_scope %in% c("unknown", "customer_only", "all_deposits"))) stop("Invalid expense scope")
  balances <- c("demand_deposits_mn", "customer_deposits_mn", "interbank_deposits_mn",
                "margin_deposits_mn", "special_deposits_mn", "total_assets_mn", "gross_loans_mn")
  if (any(vapply(d[, ..balances], function(x) any(x < 0, na.rm = TRUE), logical(1)))) stop("Negative balance")
  if (any(d$demand_deposits_mn > d$customer_deposits_mn, na.rm = TRUE)) stop("CASA numerator exceeds denominator")
  d[, tq := as.integer(year * 4L + quarter - 1L)]
  data.table::setorder(d, bank_code, tq)
  # Exact calendar joins, never row lags across a missing quarter.
  lag_exact <- function(value, k = 1L) value[match(paste(d$bank_code, d$tq-k), paste(d$bank_code, d$tq))]
  d[, casa_pct := data.table::fifelse(customer_deposits_mn > 0,
                                     100 * demand_deposits_mn/customer_deposits_mn, NA_real_)]
  d[, ln_demand := log(data.table::fifelse(demand_deposits_mn > 0, demand_deposits_mn, NA_real_))]
  d[, casa_plus_margin_pct := data.table::fifelse(customer_deposits_mn > 0,
                              100*(demand_deposits_mn + margin_deposits_mn)/customer_deposits_mn, NA_real_)]
  d[, `:=`(dcasa_pp = casa_pct-lag_exact(casa_pct), ycasa_pp = casa_pct-lag_exact(casa_pct, 4L),
           dln_demand = 100*(ln_demand-lag_exact(ln_demand)),
           yln_demand = 100*(ln_demand-lag_exact(ln_demand, 4L)))]
  previous_ytd <- lag_exact(d$deposit_expense_ytd_mn)
  eligible_ytd <- !is.na(d$expense_period_basis) & d$expense_period_basis == "ytd"
  adjacent_ytd <- eligible_ytd & lag_exact(eligible_ytd) & d$quarter > 1 &
                  d$deposit_expense_scope == lag_exact(d$deposit_expense_scope)
  derived <- rep(NA_real_, nrow(d))
  derived[which(eligible_ytd & d$quarter == 1)] <- d$deposit_expense_ytd_mn[which(eligible_ytd & d$quarter == 1)]
  derived[which(adjacent_ytd)] <- (d$deposit_expense_ytd_mn-previous_ytd)[which(adjacent_ytd)]
  if (any(d$deposit_expense_annual_mn < 0,na.rm=TRUE)) stop("Negative annual expense")
  annual_adjacent <- d$quarter==4 & d$expense_period_basis=="annual" &
      !is.na(d$deposit_expense_annual_mn) & lag_exact(eligible_ytd) &
      d$deposit_expense_scope==lag_exact(d$deposit_expense_scope) & !is.na(previous_ytd)
  derived[which(annual_adjacent)] <- (d$deposit_expense_annual_mn-previous_ytd)[which(annual_adjacent)]
  if ("expense_input_origin" %in% names(d)) {
    marked <- which(d$expense_input_origin=="derived_annual_minus_9m")
    if (any(!marked %in% which(annual_adjacent))) stop("Annual-derived input lacks comparable adjacent 9M source")
  }
  reported <- d$deposit_expense_quarter_mn
  if (any(!is.na(reported) & !is.na(derived) & abs(reported-derived) > 0.5)) stop("Reported/derived flow conflict")
  d[, deposit_expense_q := data.table::fcoalesce(reported, derived)]
  if (any(d$deposit_expense_q < 0, na.rm = TRUE)) stop("Negative quarter expense: audit source")
  d[, expense_flow_origin := data.table::fifelse(!is.na(derived) & !is.na(annual_adjacent) & annual_adjacent,
      "derived_annual_minus_9m",data.table::fifelse(!is.na(reported), "input_quarter_field",
      data.table::fifelse(!is.na(derived), "derived_adjacent_ytd", NA_character_)))]
  d[, avg_customer_deposits := (customer_deposits_mn + lag_exact(customer_deposits_mn))/2]
  d[, total_deposit_liabilities := customer_deposits_mn + interbank_deposits_mn]
  d[, avg_total_deposit_liabilities := (total_deposit_liabilities + lag_exact(total_deposit_liabilities))/2]
  d[, customer_deposit_cost_pct := data.table::fifelse(deposit_expense_scope == "customer_only" &
       avg_customer_deposits > 0, 400*deposit_expense_q/avg_customer_deposits, NA_real_)]
  d[, all_deposit_cost_pct := data.table::fifelse(deposit_expense_scope == "all_deposits" &
       avg_total_deposit_liabilities > 0, 400*deposit_expense_q/avg_total_deposit_liabilities, NA_real_)]
  d[, log_assets := log(data.table::fifelse(total_assets_mn > 0, total_assets_mn, NA_real_))]
  d[, ldr := data.table::fifelse(customer_deposits_mn > 0, gross_loans_mn/customer_deposits_mn, NA_real_)]
  d[, interbank_share := data.table::fifelse(total_deposit_liabilities > 0,
                          interbank_deposits_mn/total_deposit_liabilities, NA_real_)]
  d[, `:=`(lag_log_assets = lag_exact(log_assets), lag_ldr = lag_exact(ldr),
           lag_interbank_share = lag_exact(interbank_share))]
  d[, pre_casa_n := sum(year == 2020 & !is.na(casa_pct)), by = bank_code]
  d[, pre_casa_pct := if (pre_casa_n[1] >= 3) mean(casa_pct[year == 2020], na.rm = TRUE) else NA_real_, by = bank_code]
  d[, alt_casa_n := sum(year == 2021 & !is.na(casa_pct)), by = bank_code]
  d[, alt_casa2021 := if (alt_casa_n[1] >= 3) mean(casa_pct[year == 2021], na.rm = TRUE) else NA_real_, by = bank_code]
  d[, `:=`(tightening = as.integer(tq >= 2022*4+2 & tq <= 2023*4+1),
           easing = as.integer(tq >= 2023*4+2 & tq <= 2024*4+3))]
  d[, `:=`(exp_tight = pre_casa_pct*tightening, exp_ease = pre_casa_pct*easing,
           alt_exp_tight = alt_casa2021*tightening, alt_exp_ease = alt_casa2021*easing)]
  d[]
}
