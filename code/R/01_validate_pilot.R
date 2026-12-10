# Independent R checks of genuine pilot observations. No model estimation.
source(".Rprofile")
library(data.table)
library(jsonlite)

pilot <- fread("data/processed/pilot_bank_quarter_input_v1.csv", na.strings = c("", "NA"))
stopifnot(nrow(pilot) > 0L)
stopifnot(!anyDuplicated(pilot[, .(bank_code, year, quarter)]))
stopifnot(all(pilot$quarter %in% 1:4), all(pilot$report_scope == "consolidated"))
for (field in c("demand_deposits_mn", "customer_deposits_mn", "deposit_expense_ytd_mn")) {
  stopifnot(is.numeric(pilot[[field]]), all(is.finite(pilot[[field]])), all(pilot[[field]] >= 0))
}
stopifnot(all(pilot$demand_deposits_mn <= pilot$customer_deposits_mn))
stopifnot(all(pilot$deposit_expense_scope == "unknown"))
stopifnot(all(is.na(pilot$demand_rate_avg_pct)), all(is.na(pilot$other_customer_rate_avg_pct)))
setorder(pilot, bank_code, year, quarter)
pilot[, previous_ytd := shift(deposit_expense_ytd_mn), by = .(bank_code, year)]
pilot[, previous_quarter := shift(quarter), by = .(bank_code, year)]
pilot[, independently_derived_expense := fifelse(
  !is.na(previous_quarter) & quarter == previous_quarter + 1L,
  deposit_expense_ytd_mn - previous_ytd, NA_real_)]
q3 <- pilot[quarter == 3L]
stopifnot(all(q3$independently_derived_expense == q3$deposit_expense_quarter_mn))
stopifnot(all(q3$independently_derived_expense >= 0))

raw <- rbindlist(lapply(c("TCB", "VPB"), function(bank) {
  path <- sprintf("data/raw/extracts/%s_2022Q2_Q3_transcription_v1.csv", bank)
  fread(path, colClasses = "character")
}), use.names = TRUE, fill = TRUE)
stopifnot(!anyDuplicated(raw[, .(bank, period, variable)]))
for (bank_value in c("TCB", "VPB")) {
  values <- raw[bank == bank_value]
  separator <- if (bank_value == "TCB") "," else "."
  values[, normalized := as.numeric(gsub(separator, "", raw_value, fixed = TRUE))]
  for (period_value in unique(values$period)) {
    amounts <- values[period == period_value]
    if (bank_value == "VPB") {
      categories <- amounts[variable %in% c("demand_deposits_mn", "term_deposits_mn",
                                            "margin_deposits_mn", "special_deposits_mn"), normalized]
      stopifnot(sum(categories) == amounts[variable == "customer_deposits_mn", normalized])
    }
  }
}

result <- list(
  checked_at_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  runtime = R.version.string,
  bank_quarters = nrow(pilot), banks = uniqueN(pilot$bank_code),
  raw_transcription_lines = nrow(raw),
  duplicate_bank_quarters = FALSE, ytd_arithmetic_passed = TRUE,
  vpb_category_reconciliation_passed = TRUE,
  expense_scope_unresolved = TRUE, missing_rates_preserved = TRUE,
  derived_q3_flows_vnd_mn = setNames(as.list(q3$independently_derived_expense), q3$bank_code),
  empirical_models_run = FALSE,
  reason = "Pilot lacks pre-event exposure, sufficient coverage, verified expense scope and realized bucket rates."
)
write_json(result, "outputs/R_pilot_validation_v1.json", auto_unbox = TRUE, pretty = TRUE)
print(result)
cat("CASA_R_REAL_PILOT_AUDIT_OK\n")
