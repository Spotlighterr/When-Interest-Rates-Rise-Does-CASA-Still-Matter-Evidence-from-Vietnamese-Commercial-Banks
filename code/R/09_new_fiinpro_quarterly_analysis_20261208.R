# Reproducible New-FiinPro Quarterly Analysis (2021Q1-2024Q4, 20 banks, 320 quarters)
# Preserves frozen TTM baseline as comparator; explicitly separates:
#   (a) full-panel quarterly reported deposit-interest expense amounts (with volume controls)
#   (b) full-panel annualized deposit-interest expense-to-average-assets accounting burden
#   (c) verified matched-scope quarterly all-deposit accounting rate (STB only, n_banks = 1)
# Never claims customer-only deposit rate or identified realized demand/term repricing.
source(".Rprofile")
library(data.table)
library(fixest)
library(jsonlite)

args <- commandArgs(trailingOnly = TRUE)
reps <- if (length(args) >= 1) as.integer(args[1]) else 9999L
stopifnot(!is.na(reps), reps >= 999L)

input_path <- "data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv"
out_dir <- file.path("outputs", "submission", "agy_new_fiinpro_20261208")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

d <- fread(input_path, na.strings = c("", "NA"))
stopifnot(!anyDuplicated(d[, .(bank, period)]), nrow(d) == 480L)
d[, tq := year * 4L + quarter - 1L]
setorder(d, bank, tq)

lag_exact <- function(x, k = 1L) x[match(paste(d$bank, d$tq - k), paste(d$bank, d$tq))]
d[, `:=`(
  exposure10 = pre_casa2020_pct / 10,
  alt_exposure10 = exposure_2021_pct / 10,
  repline_exposure10 = alt_reported_line_casa2020_pct / 10,
  tight = as.integer(tq >= 2022L * 4L + 2L & tq <= 2023L * 4L + 1L),
  ease = as.integer(tq >= 2023L * 4L + 2L & tq <= 2024L * 4L + 3L)
)]
d[, `:=`(
  exp_tight = exposure10 * tight,
  exp_ease = exposure10 * ease,
  alt_tight = alt_exposure10 * tight,
  alt_ease = alt_exposure10 * ease,
  repline_tight = repline_exposure10 * tight,
  repline_ease = repline_exposure10 * ease,
  lag_log_assets = lag_exact(log(total_assets_mn)),
  lag_ldr = lag_exact(gross_loans_mn / customer_deposits_mn),
  lag_equity_assets = lag_exact(equity_assets_pct)
)]

s <- d[eligible_main == TRUE & year >= 2021L & year <= 2024L]
stopifnot(
  nrow(s) == 320L,
  uniqueN(s$bank) == 20L,
  all(is.finite(s$log_deposit_expense)),
  all(is.finite(s$deposit_expense_assets_burden_pct)),
  all(is.finite(s$cof_ttm_pct)),
  sum(is.finite(s$stb_verified_all_deposit_rate_pct)) == 16L
)

tables <- list()
boots <- list()
status <- list()

run_fe <- function(name, outcome_label, y, rhs = c("exp_tight", "exp_ease"),
                   data = s, bootstrap = FALSE, boot_terms = c("exp_tight", "exp_ease")) {
  cols <- c(y, rhs, "bank", "tq")
  z <- data[complete.cases(data[, ..cols])]
  z <- z[, if (.N >= 2L) .SD, by = bank]
  if (nrow(z) < 80L || uniqueN(z$bank) < 10L) stop("Insufficient sample: ", name)
  f <- as.formula(paste(y, "~", paste(rhs, collapse = " + "), "| bank + tq"))
  fit <- feols(f, data = z, vcov = ~bank, notes = FALSE)
  if (!all(rhs %in% names(coef(fit)))) stop("Collinear required term: ", name)
  ct <- as.data.table(coeftable(fit), keep.rownames = "term")
  setnames(ct, c("term", "estimate", "std_error", "t_value", "p_value"))
  df <- uniqueN(z$bank) - 1L
  ct[, `:=`(
    model = name,
    outcome_category = outcome_label,
    outcome = y,
    n = nobs(fit),
    banks = uniqueN(z$bank),
    quarters = uniqueN(z$tq),
    ci_low = estimate - qt(0.975, df) * std_error,
    ci_high = estimate + qt(0.975, df) * std_error
  )]
  tables[[name]] <<- ct
  # Independent lm dummy-variable algebra check
  lmfit <- lm(as.formula(paste(y, "~", paste(rhs, collapse = " + "), "+ factor(bank) + factor(tq)")), data = as.data.frame(z))
  if (max(abs(coef(lmfit)[rhs] - coef(fit)[rhs])) > 1e-8) stop("FE coefficient mismatch: ", name)
  status[[name]] <<- list(n = nobs(fit), banks = uniqueN(z$bank), quarters = uniqueN(z$tq), formula = deparse(f))
  if (bootstrap) {
    for (term in boot_terms) {
      set.seed(20261207)
      dqrng::dqset.seed(20261207)
      b <- fwildclusterboot::boottest(lmfit, clustid = "bank", param = term, B = reps, type = "webb", impose_null = TRUE)
      p <- as.numeric(b$p_val)
      if (length(p) != 1L || !is.finite(p)) stop("Cannot read wild p-value: ", name, " ", term)
      boots[[paste(name, term)]] <<- data.table(
        model = name,
        outcome_category = outcome_label,
        term = term,
        p_value = p,
        draws = reps,
        weights = "Webb six-point",
        null_imposed = TRUE
      )
    }
  }
  invisible(fit)
}

# 1. Comparative Baseline (preserved TTM available-data proxy)
run_fe("BASE_cof_ttm", "Comparative TTM proxy (NOT customer-only rate)", "cof_ttm_pct", bootstrap = TRUE)

# 2. Primary New Quarterly Outcomes (20 banks, 320 quarters)
run_fe("NEW_log_exp_alldep", "Quarterly reported deposit-interest expense amount (log, volume-controlled)",
       "log_deposit_expense", c("exp_tight", "exp_ease", "log_avg_all_deposits"), bootstrap = TRUE)
run_fe("NEW_log_exp_custdep", "Quarterly reported deposit-interest expense amount (log, customer-deposit controlled)",
       "log_deposit_expense", c("exp_tight", "exp_ease", "log_avg_customer_deposits"), bootstrap = TRUE)
run_fe("NEW_exp_assets_burden", "Quarterly deposit-interest expense / average assets accounting burden (% ann.)",
       "deposit_expense_assets_burden_pct", c("exp_tight", "exp_ease"), bootstrap = TRUE)

# 3. Robustness Battery for both new quarterly outcomes
# 3a. Balance-sheet controls
run_fe("NEW_log_exp_alldep_controls", "Expense amount + controls",
       "log_deposit_expense", c("exp_tight", "exp_ease", "log_avg_all_deposits", "lag_log_assets", "lag_ldr", "lag_equity_assets"))
run_fe("NEW_exp_assets_burden_controls", "Expense/assets burden + controls",
       "deposit_expense_assets_burden_pct", c("exp_tight", "exp_ease", "lag_log_assets", "lag_ldr", "lag_equity_assets"))

# 3b. Alternative 2021 baseline exposure
run_fe("NEW_log_exp_alldep_exp2021", "Expense amount (2021 exposure)",
       "log_deposit_expense", c("alt_tight", "alt_ease", "log_avg_all_deposits"))
run_fe("NEW_exp_assets_burden_exp2021", "Expense/assets burden (2021 exposure)",
       "deposit_expense_assets_burden_pct", c("alt_tight", "alt_ease"))

# 3c. Alternative fixed 2020 reported-line CASA exposure: mean(NB121/BS178)
run_fe("NEW_log_exp_alldep_repline2020", "Expense amount (fixed 2020 reported-line CASA exposure)",
       "log_deposit_expense", c("repline_tight", "repline_ease", "log_avg_all_deposits"))
run_fe("NEW_exp_assets_burden_repline2020", "Expense/assets burden (fixed 2020 reported-line CASA exposure)",
       "deposit_expense_assets_burden_pct", c("repline_tight", "repline_ease"))

# 3d. Definition-sensitive banks excluded (ACB, HDB, EIB)
s_def <- s[!bank %in% c("ACB", "HDB", "EIB")]
run_fe("NEW_log_exp_alldep_no_defsens", "Expense amount (excl. ACB/HDB/EIB)",
       "log_deposit_expense", c("exp_tight", "exp_ease", "log_avg_all_deposits"), data = s_def)
run_fe("NEW_exp_assets_burden_no_defsens", "Expense/assets burden (excl. ACB/HDB/EIB)",
       "deposit_expense_assets_burden_pct", c("exp_tight", "exp_ease"), data = s_def)

# 3e. Clean-reconciliation subsamples (excl. SHB 2021-2023 NB153 reclass; excl. all 8 Q-sum vs FY exception bank-years)
s_noshb <- s[shb_nb153_reclass_flag == 0L]
s_no8 <- s[nb151_exception_bank_year == 0L]
run_fe("NEW_log_exp_alldep_no_shb_reclass", "Expense amount (excl. SHB 2021-2023 NB153 reclass)",
       "log_deposit_expense", c("exp_tight", "exp_ease", "log_avg_all_deposits"), data = s_noshb, bootstrap = TRUE)
run_fe("NEW_exp_assets_burden_no_shb_reclass", "Expense/assets burden (excl. SHB 2021-2023 NB153 reclass)",
       "deposit_expense_assets_burden_pct", c("exp_tight", "exp_ease"), data = s_noshb, bootstrap = TRUE)
run_fe("NEW_log_exp_alldep_no_8exc", "Expense amount (excl. all 8 Q-sum vs FY exception bank-years)",
       "log_deposit_expense", c("exp_tight", "exp_ease", "log_avg_all_deposits"), data = s_no8, bootstrap = TRUE)
run_fe("NEW_exp_assets_burden_no_8exc", "Expense/assets burden (excl. all 8 Q-sum vs FY exception bank-years)",
       "deposit_expense_assets_burden_pct", c("exp_tight", "exp_ease"), data = s_no8, bootstrap = TRUE)

# 3f. Placebo test in pre-tightening window (2021Q1-2022Q2; placebo post = 2021Q4-2022Q2)
pre <- s[tq < 2022L * 4L + 2L]
pre[, exp_placebo := exposure10 * as.integer(tq >= 2021L * 4L + 3L)]
run_fe("NEW_log_exp_alldep_placebo", "Pre-tightening placebo (expense amount)",
       "log_deposit_expense", c("exp_placebo", "log_avg_all_deposits"), data = pre)
run_fe("NEW_exp_assets_burden_placebo", "Pre-tightening placebo (expense/assets burden)",
       "deposit_expense_assets_burden_pct", "exp_placebo", data = pre)

# 4. Leave-one-bank-out (LOO) stability for primary new outcomes
loo_rows <- list()
for (b_out in unique(s$bank)) {
  sub <- s[bank != b_out]
  f1 <- feols(log_deposit_expense ~ exp_tight + exp_ease + log_avg_all_deposits | bank + tq, data = sub, vcov = ~bank, notes = FALSE)
  f2 <- feols(deposit_expense_assets_burden_pct ~ exp_tight + exp_ease | bank + tq, data = sub, vcov = ~bank, notes = FALSE)
  loo_rows[[b_out]] <- data.table(
    bank_omitted = b_out,
    log_exp_tight = unname(coef(f1)["exp_tight"]),
    log_exp_ease = unname(coef(f1)["exp_ease"]),
    burden_tight = unname(coef(f2)["exp_tight"]),
    burden_ease = unname(coef(f2)["exp_ease"])
  )
}
loo_dt <- rbindlist(loo_rows)
fwrite(loo_dt, file.path(out_dir, "table_new_fiinpro_loo_by_bank.csv"))
loo_sum <- data.table(
  specification = c("NEW_log_exp_alldep: exp_tight", "NEW_log_exp_alldep: exp_ease",
                    "NEW_exp_assets_burden: exp_tight", "NEW_exp_assets_burden: exp_ease"),
  min_est = c(min(loo_dt$log_exp_tight), min(loo_dt$log_exp_ease), min(loo_dt$burden_tight), min(loo_dt$burden_ease)),
  max_est = c(max(loo_dt$log_exp_tight), max(loo_dt$log_exp_ease), max(loo_dt$burden_tight), max(loo_dt$burden_ease))
)
fwrite(loo_sum, file.path(out_dir, "table_new_fiinpro_loo_summary.csv"))

# 5. Event-Study & Pre-Trend Joint Wald Tests (ref = 2022Q2, pre = 2021Q1-2022Q1)
events <- list()
pretests <- list()
es_specs <- list(
  list(name = "log_deposit_expense_alldep", form = paste0("log_deposit_expense ~ i(tq, exposure10, ref = ", 2022L * 4L + 1L, ") + log_avg_all_deposits | bank + tq")),
  list(name = "deposit_expense_assets_burden_pct", form = paste0("deposit_expense_assets_burden_pct ~ i(tq, exposure10, ref = ", 2022L * 4L + 1L, ") | bank + tq"))
)
keep_pre <- paste0("tq::(", paste((2021L * 4L):(2022L * 4L), collapse = "|"), "):")
for (sp in es_specs) {
  fit_es <- feols(as.formula(sp$form), data = s, vcov = ~bank, notes = FALSE)
  ct <- as.data.table(coeftable(fit_es), keep.rownames = "term")
  setnames(ct, c("term", "estimate", "std_error", "t_value", "p_value"))
  ct <- ct[grepl("^tq::", term)]
  ct[, `:=`(
    outcome = sp$name,
    tq = as.integer(sub("tq::([0-9]+):.*", "\\1", term))
  )]
  ct[, `:=`(
    year = tq %/% 4L,
    quarter = tq %% 4L + 1L,
    ci_low = estimate - qt(0.975, 19) * std_error,
    ci_high = estimate + qt(0.975, 19) * std_error
  )]
  events[[sp$name]] <- ct
  w <- fixest::wald(fit_es, keep = keep_pre, print = FALSE)
  pretests[[sp$name]] <- data.table(
    outcome = sp$name,
    statistic = unname(w$stat),
    p_value = unname(w$p),
    df1 = unname(w$df1),
    df2 = unname(w$df2),
    method = "Bank-clustered joint Wald; ref 2022Q2; pre 2021Q1-2022Q1"
  )
}

coeff_dt <- rbindlist(tables)
boot_dt <- rbindlist(boots)
event_dt <- rbindlist(events)
pretest_dt <- rbindlist(pretests)

fwrite(coeff_dt, file.path(out_dir, "table_new_fiinpro_main_and_robustness.csv"))
fwrite(boot_dt, file.path(out_dir, "table_new_fiinpro_wild_bootstrap_9999.csv"))
fwrite(event_dt, file.path(out_dir, "table_new_fiinpro_event_study_coefficients.csv"))
fwrite(pretest_dt, file.path(out_dir, "table_new_fiinpro_pretrend_tests.csv"))

# 6. Verified Matched-Scope Quarterly Accounting Rate Table (STB ONLY, n_banks = 1)
stb_q <- s[bank == "STB", .(
  bank, period, year, quarter,
  regime = fifelse(tight == 1L, "Tightening", fifelse(ease == 1L, "Easing", "Pre-tightening")),
  expense_scope_status,
  nb151_deposit_expense_mn,
  avg_all_deposits_mn = round(avg_all_deposits_mn, 1),
  stb_verified_all_deposit_rate_pct = round(stb_verified_all_deposit_rate_pct, 4),
  deposit_expense_assets_burden_pct = round(deposit_expense_assets_burden_pct, 4),
  cof_ttm_pct = round(cof_ttm_pct, 4),
  reported_casa_pct = round(reported_casa_pct, 4)
)]
fwrite(stb_q, file.path(out_dir, "table_stb_verified_quarterly_all_deposit_rate_2021_2024.csv"))

# 7. Publication-Quality 2x2 Figure
bankbase <- unique(s[, .(bank, pre_casa2020_pct)])
thresh <- median(bankbase$pre_casa2020_pct)
s[, casa_group := ifelse(pre_casa2020_pct >= thresh, "Higher baseline CASA", "Lower baseline CASA")]
trends <- s[, .(
  burden = mean(deposit_expense_assets_burden_pct),
  cof_ttm = mean(cof_ttm_pct)
), by = .(tq, casa_group)]
setorder(trends, tq)

png(file.path(out_dir, "fig_new_fiinpro_event_studies_and_trends.png"), width = 1800, height = 1380, res = 150)
par(mfrow = c(2, 2), mar = c(4.8, 4.8, 3.0, 1.5), oma = c(1.0, 0.2, 0.2, 0.2))

# Panel A: Quarterly Expense/Assets Burden Trends
groups <- c("Higher baseline CASA", "Lower baseline CASA")
cols <- c("#1B4F72", "#B45F06")
plot(range(trends$tq), range(trends$burden), type = "n", xaxt = "n", xlab = "Quarter",
     ylab = "Annualized expense / avg assets (%)",
     main = "A. Quarterly Deposit-Expense / Assets Burden (20 Banks)")
abline(v = c(2022 * 4 + 2, 2023 * 4 + 2), lty = 3, col = "gray50")
for (i in 1:2) {
  z <- trends[casa_group == groups[i]]
  lines(z$tq, z$burden, col = cols[i], lwd = 2.2)
  points(z$tq, z$burden, col = cols[i], pch = c(19, 17)[i], cex = 0.85)
}
axis(1, at = seq(2021 * 4, 2024 * 4, 4), labels = 2021:2024)
legend("topleft", groups, col = cols, pch = c(19, 17), lty = 1, lwd = 2.2, bty = "n", cex = 0.85)

# Panel B: Comparative Baseline CoF TTM Trends
plot(range(trends$tq), range(trends$cof_ttm), type = "n", xaxt = "n", xlab = "Quarter",
     ylab = "CoF TTM (%)",
     main = "B. Comparative Baseline: Vendor CoF TTM (20 Banks)")
abline(v = c(2022 * 4 + 2, 2023 * 4 + 2), lty = 3, col = "gray50")
for (i in 1:2) {
  z <- trends[casa_group == groups[i]]
  lines(z$tq, z$cof_ttm, col = cols[i], lwd = 2.2)
  points(z$tq, z$cof_ttm, col = cols[i], pch = c(19, 17)[i], cex = 0.85)
}
axis(1, at = seq(2021 * 4, 2024 * 4, 4), labels = 2021:2024)
legend("topleft", groups, col = cols, pch = c(19, 17), lty = 1, lwd = 2.2, bty = "n", cex = 0.85)

# Panel C: Event Study - Log Deposit Expense (controlling for log avg all deposits)
z1 <- event_dt[outcome == "log_deposit_expense_alldep"]
setorder(z1, tq)
plot(z1$tq, z1$estimate, ylim = range(c(z1$ci_low, z1$ci_high, 0)), pch = 19, col = "#1B4F72",
     xaxt = "n", xlab = "Quarter (ref = 2022Q2)", ylab = "Log expense diff per +10 pp CASA",
     main = "C. Event Study: Log Deposit Expense (All-Deposit Vol. Ctrl)")
arrows(z1$tq, z1$ci_low, z1$tq, z1$ci_high, angle = 90, code = 3, length = 0.035, col = "gray45")
abline(h = 0, lty = 2)
abline(v = c(2022 * 4 + 2, 2023 * 4 + 2), lty = 3, col = "gray50")
axis(1, at = seq(2021 * 4, 2024 * 4, 4), labels = 2021:2024)

# Panel D: Event Study - Deposit Expense / Average Assets Burden
z2 <- event_dt[outcome == "deposit_expense_assets_burden_pct"]
setorder(z2, tq)
plot(z2$tq, z2$estimate, ylim = range(c(z2$ci_low, z2$ci_high, 0)), pch = 19, col = "#1B4F72",
     xaxt = "n", xlab = "Quarter (ref = 2022Q2)", ylab = "Burden diff (pp) per +10 pp CASA",
     main = "D. Event Study: Deposit Expense / Avg Assets Burden")
arrows(z2$tq, z2$ci_low, z2$tq, z2$ci_high, angle = 90, code = 3, length = 0.035, col = "gray45")
abline(h = 0, lty = 2)
abline(v = c(2022 * 4 + 2, 2023 * 4 + 2), lty = 3, col = "gray50")
axis(1, at = seq(2021 * 4, 2024 * 4, 4), labels = 2021:2024)
dev.off()

writeLines(capture.output(sessionInfo()), file.path(out_dir, "r_new_fiinpro_sessionInfo.txt"))

# Print concise summary to stdout for log
cat("NEW_FIINPRO_R_ANALYSIS_OK\n")
cat("=== PRIMARY & CLEAN-RECONCILIATION MODELS ===\n")
print(coeff_dt[model %in% c("BASE_cof_ttm", "NEW_log_exp_alldep", "NEW_log_exp_custdep", "NEW_exp_assets_burden",
                            "NEW_log_exp_alldep_no_shb_reclass", "NEW_exp_assets_burden_no_shb_reclass",
                            "NEW_log_exp_alldep_no_8exc", "NEW_exp_assets_burden_no_8exc") &
                 term %in% c("exp_tight", "exp_ease"),
               .(model, term, estimate = round(estimate, 4), se = round(std_error, 4), p = round(p_value, 4), n, banks)])
cat("\n=== WILD CLUSTER BOOTSTRAP (B =", reps, ") ===\n")
print(boot_dt[, .(model, term, wild_p = round(p_value, 4))])
cat("\n=== PRETREND WALD TESTS ===\n")
print(pretest_dt[, .(outcome, stat = round(statistic, 3), p = round(p_value, 4), df1, df2)])
cat("\n=== PLACEBO TESTS ===\n")
print(coeff_dt[grepl("placebo", model) & term == "exp_placebo", .(model, estimate = round(estimate, 4), se = round(std_error, 4), p = round(p_value, 4), n)])
