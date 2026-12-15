source('.Rprofile')
library(data.table)
library(fixest)
library(jsonlite)
options(warn = 1)

args <- commandArgs(trailingOnly = TRUE)
reps <- if (length(args) >= 1L) as.integer(args[1]) else 9999L
if (is.na(reps) || reps != 9999L) stop('This analysis requires exactly 9999 wild-bootstrap draws')
out <- if (length(args) >= 2L) args[2] else 'outputs/revision/20261215_analysis_v2'
input <- if (length(args) >= 3L) args[3] else 'data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv'
dir.create(out, recursive = TRUE, showWarnings = FALSE)
if (length(list.files(out, recursive = FALSE, all.files = TRUE, no.. = TRUE)[!dir.exists(file.path(out, list.files(out, recursive = FALSE, all.files = TRUE, no.. = TRUE)))])) {
  stop('Preserve earlier output files; choose a new empty output directory')
}
writeLines(format(Sys.time(), tz = 'UTC'), file.path(out, 'RUN_STARTED.txt'))
input_md5 <- unname(tools::md5sum(input))
seed <- 20261215L
started <- Sys.time()
d <- fread(input, na.strings = c('', 'NA'))
stopifnot(nrow(d) == 480L, !anyDuplicated(d[, .(bank, period)]))
d[, tq := 4L * year + quarter - 1L]
setorder(d, bank, tq)
lag_exact <- function(x, k = 1L) x[match(paste(d$bank, d$tq - k), paste(d$bank, d$tq))]
base <- d[year == 2020L, .(baseline_assets_n = sum(is.finite(total_assets_mn)),
                          frozen_log_size2020 = log(mean(total_assets_mn))), by = bank]
stopifnot(all(base$baseline_assets_n == 4L))
d <- merge(d, base, by = 'bank', sort = FALSE)
setorder(d, bank, tq)
d[, `:=`(exposure10 = pre_casa2020_pct / 10,
          alt_exposure10 = exposure_2021_pct / 10,
          log_nonterm = log(reported_nonterm_deposits_mn),
          expense_assets_burden = 400 * nb151_deposit_expense_mn / avg_total_assets_mn,
          state_majority = as.integer(bank %in% c('BID', 'CTG', 'VCB')),
          Hike = as.integer(year == 2022L & quarter >= 3L),
          Adjust = as.integer(year == 2023L & quarter <= 2L),
          Later = as.integer((year == 2023L & quarter >= 3L) | year == 2024L),
          lag_log_assets = lag_exact(log(total_assets_mn)),
          lag_ldr = lag_exact(gross_loans_mn / customer_deposits_mn),
          lag_equity_assets = lag_exact(equity_assets_pct))]
windows <- c('Hike', 'Adjust', 'Later')
for (w in windows) {
  d[, (paste0('E_', w)) := exposure10 * get(w)]
  d[, (paste0('A_', w)) := alt_exposure10 * get(w)]
  d[, (paste0('size_', w)) := frozen_log_size2020 * get(w)]
  d[, (paste0('state_', w)) := state_majority * get(w)]
}
s <- d[eligible_main == TRUE & year >= 2021L & year <= 2024L]
terms_main <- paste0('E_', windows)
rhs_main <- c(terms_main, 'log_avg_all_deposits')
core <- c('log_deposit_expense', 'log_avg_all_deposits', 'exposure10',
          'log_nonterm', 'reported_casa_pct', 'cof_ttm_pct', 'expense_assets_burden')
stopifnot(nrow(s) == 320L, uniqueN(s$bank) == 20L,
          all(s[, .N, by = bank]$N == 16L),
          all(vapply(s[, ..core], function(x) all(is.finite(x)), logical(1))),
          max(abs(s$expense_assets_burden - s$deposit_expense_assets_burden_pct)) < 1e-10,
          s[nb151_exception_bank_year == 0L, .N] == 288L,
          uniqueN(s[nb151_exception_bank_year == 1L, .(bank, year)]) == 8L)
fwrite(s[, .(bank, year, quarter, period)], file.path(out, 'sample_keys.csv'))
original_names <- names(fread(input, nrows = 0))
fwrite(s[, ..original_names], file.path(out, 'VuDucHuy_Phase2_Main_Panel.csv'), na = '')
derived_names <- setdiff(names(s), original_names)
fwrite(s[, c('bank', 'period', derived_names), with = FALSE], file.path(out, 'derived_analysis_fields.csv'), na = '')
fwrite(rbindlist(lapply(names(s), function(v) data.table(variable = v, rows = nrow(s),
        missing = sum(is.na(s[[v]])), nonfinite = if (is.numeric(s[[v]])) sum(!is.finite(s[[v]])) else NA_integer_))),
       file.path(out, 'coverage_missingness.csv'))
fwrite(s[, .(n = .N, first_period = min(period), last_period = max(period),
             baseline_casa2020_pct = pre_casa2020_pct[1], frozen_log_size2020 = frozen_log_size2020[1],
             state_majority = state_majority[1]), by = bank], file.path(out, 'sample_by_bank.csv'))
fwrite(s[nb151_exception_bank_year == 1L, .(quarters = .N), by = .(bank, year)],
       file.path(out, 'excluded_eight_bankyears.csv'))

tables <- list(); boots <- list(); status <- list(); fits <- list()
flush <- function() {
  if (length(tables)) fwrite(rbindlist(tables, fill = TRUE), file.path(out, 'model_coefficients.csv'))
  if (length(boots)) fwrite(rbindlist(boots, fill = TRUE), file.path(out, 'wild_bootstrap_pvalues.csv'))
  if (length(status)) fwrite(rbindlist(status, fill = TRUE), file.path(out, 'model_sample_counts.csv'))
}
run <- function(name, y, rhs, data = s, boot_terms = character(), family = 'robustness') {
  cols <- c(y, rhs, 'bank', 'tq')
  z <- data[complete.cases(data[, ..cols])]
  if (nrow(z) < 80L || uniqueN(z$bank) < 10L) stop('Insufficient sample: ', name)
  if (!all(vapply(z[, c(y, rhs), with = FALSE], function(x) all(is.finite(x)), logical(1)))) stop('Nonfinite: ', name)
  f <- as.formula(paste(y, '~', paste(rhs, collapse = ' + '), '| bank + tq'))
  fit <- feols(f, data = z, vcov = ~bank, notes = FALSE)
  stopifnot(all(rhs %in% names(coef(fit))), nobs(fit) == nrow(z))
  G <- uniqueN(z$bank); df <- G - 1L
  ct <- as.data.table(coeftable(fit), keep.rownames = 'term')
  setnames(ct, c('term', 'estimate', 'std_error', 't_value', 'p_value_cluster_t'))
  ct[, `:=`(model = name, family = family, outcome = y, n = nrow(z), banks = G,
            quarters = uniqueN(z$tq), cluster_df = df,
            ci_low = estimate - qt(.975, df) * std_error,
            ci_high = estimate + qt(.975, df) * std_error)]
  stopifnot(max(abs(ct$p_value_cluster_t - 2 * pt(abs(ct$t_value), df, lower.tail = FALSE))) < 1e-10)
  lmfit <- lm(as.formula(paste(y, '~', paste(rhs, collapse = ' + '), '+ factor(bank) + factor(tq)')), data = as.data.frame(z))
  max_difference <- max(abs(coef(lmfit)[rhs] - coef(fit)[rhs]))
  if (max_difference > 1e-8) stop('Independent lm/fixest coefficient mismatch: ', name)
  fits[[name]] <<- fit
  tables[[name]] <<- ct
  status[[name]] <<- data.table(model = name, family = family, outcome = y,
    n = nrow(z), banks = G, quarters = uniqueN(z$tq), cluster_df = df,
    balanced = all(z[, .N, by = bank]$N == uniqueN(z$tq)),
    lm_fixest_max_coefficient_difference = max_difference,
    formula = paste(deparse(f), collapse = ' '), executed = TRUE)
  saveRDS(fit, file.path(out, paste0(name, '.rds')))
  cat('MODEL ', name, ' n=', nrow(z), ' G=', G, '\n', sep = '')
  print(ct[term %in% rhs[1:min(3L, length(rhs))], .(term, estimate, std_error, p_value_cluster_t)])
  flush()
  for (term in boot_terms) {
    set.seed(seed); dqrng::dqset.seed(seed)
    b <- fwildclusterboot::boottest(lmfit, clustid = 'bank', param = term, B = reps,
                                   type = 'webb', impose_null = TRUE)
    p <- as.numeric(b$p_val)
    stopifnot(length(p) == 1L, is.finite(p), p >= 0, p <= 1)
    boots[[paste(name, term)]] <<- data.table(model = name, family = family, term = term,
      p_value_wild = p, draws = reps, seed = seed, weights = 'Webb six-point',
      null_imposed = TRUE, clusters = G, null = 'coefficient equals zero')
    saveRDS(b, file.path(out, paste0(name, '_', term, '_wild.rds')))
    capture.output(print(b), file = file.path(out, paste0(name, '_', term, '_wild.txt')))
    cat('WILD ', name, ' ', term, ' p=', p, ' B=', reps, '\n', sep = '')
    flush()
  }
  invisible(fit)
}

main <- run('primary_NB151_three_windows', 'log_deposit_expense', rhs_main,
            boot_terms = terms_main, family = 'post_review_primary')
s[, `:=`(E_HikeAdjust = E_Hike + E_Adjust, delta_HikeAdjust = E_Hike)]
contrastfit <- run('primary_Hike_minus_Adjust', 'log_deposit_expense',
                  c('E_HikeAdjust', 'delta_HikeAdjust', 'E_Later', 'log_avg_all_deposits'),
                  boot_terms = 'delta_HikeAdjust', family = 'direct_contrast')
stopifnot(abs(coef(contrastfit)['delta_HikeAdjust'] - (coef(main)['E_Hike'] - coef(main)['E_Adjust'])) < 1e-10)
contrast <- copy(tables[['primary_Hike_minus_Adjust']][term == 'delta_HikeAdjust'])
contrast[, interpretation := 'Hike coefficient minus Adjust coefficient; direct linear contrast']
fwrite(contrast, file.path(out, 'direct_Hike_minus_Adjust_contrast.csv'))

for (y in c('log_nonterm', 'reported_casa_pct', 'cof_ttm_pct', 'expense_assets_burden')) {
  run(paste0('secondary_', y), y, terms_main, boot_terms = terms_main, family = 'secondary')
}
run('robust_frozen_size', 'log_deposit_expense', c(rhs_main, paste0('size_', windows)), boot_terms = 'E_Hike')
run('robust_state_majority', 'log_deposit_expense', c(rhs_main, paste0('state_', windows)), boot_terms = 'E_Hike')
run('robust_size_and_state', 'log_deposit_expense', c(rhs_main, paste0('size_', windows), paste0('state_', windows)), boot_terms = 'E_Hike')
run('robust_exclude_state3', 'log_deposit_expense', rhs_main,
    data = s[state_majority == 0L], boot_terms = 'E_Hike')
run('robust_exclude_eight_bankyears', 'log_deposit_expense', rhs_main,
    data = s[nb151_exception_bank_year == 0L], boot_terms = 'E_Hike')
run('robust_exposure2021', 'log_deposit_expense', c(paste0('A_', windows), 'log_avg_all_deposits'), boot_terms = 'A_Hike')
run('robust_lagged_controls', 'log_deposit_expense',
    c(rhs_main, 'lag_log_assets', 'lag_ldr', 'lag_equity_assets'), boot_terms = 'E_Hike')
run('robust_balanced_exclude_flagged_banks', 'log_deposit_expense', rhs_main,
    data = s[!bank %in% c('ABB', 'CTG', 'SHB', 'VCB')], boot_terms = terms_main)

# Pre-event placebo diagnostics (2021Q1-2022Q2, artificial break at 2021Q4) for all three event-study outcomes.
pre_sample <- copy(s[tq < 2022L * 4L + 2L])
pre_sample[, E_placebo := exposure10 * as.integer(tq >= 2021L * 4L + 3L)]
run('preperiod_placebo_log_deposit_expense', 'log_deposit_expense',
    c('E_placebo', 'log_avg_all_deposits'), data = pre_sample, family = 'preperiod_placebo')
run('preperiod_placebo_cof_ttm_pct', 'cof_ttm_pct',
    c('E_placebo'), data = pre_sample, family = 'preperiod_placebo')
run('preperiod_placebo_log_nonterm', 'log_nonterm',
    c('E_placebo'), data = pre_sample, family = 'preperiod_placebo')
placebo_table <- rbindlist(list(
  tables[['preperiod_placebo_log_deposit_expense']][term == 'E_placebo'],
  tables[['preperiod_placebo_cof_ttm_pct']][term == 'E_placebo'],
  tables[['preperiod_placebo_log_nonterm']][term == 'E_placebo']
))
placebo_table[, `:=`(preperiod = '2021Q1-2022Q2', break_quarter = '2021Q4',
                     inference_note = 'Conventional bank-clustered t only; preperiod placebo diagnostic')]
fwrite(placebo_table, file.path(out, 'preperiod_placebo.csv'))

# Annual CASA interactions answer a different question; episode windows are absent.
annual_terms <- paste0('E_year', 2022:2024)
for (yr in 2022:2024) s[, (paste0('E_year', yr)) := exposure10 * as.integer(year == yr)]
annual <- run('annual_CASA_mean_reversion_association', 'reported_casa_pct', annual_terms,
              family = 'separate_annual_estimand')
fwrite(tables[['annual_CASA_mean_reversion_association']], file.path(out, 'annual_CASA_mean_reversion_check.csv'))

event_rows <- list(); pretests <- list()
for (y in c('log_deposit_expense', 'cof_ttm_pct', 'log_nonterm')) {
  extra <- if (y == 'log_deposit_expense') ' + log_avg_all_deposits' else ''
  f <- as.formula(paste0(y, ' ~ i(tq, exposure10, ref = ', 2022L * 4L + 1L, ')', extra, ' | bank + tq'))
  fit <- feols(f, data = s, vcov = ~bank, notes = FALSE)
  ct <- as.data.table(coeftable(fit), keep.rownames = 'term')
  setnames(ct, c('term', 'estimate', 'std_error', 't_value', 'p_value_cluster_t'))
  ct <- ct[grepl('^tq::', term)]
  ct[, `:=`(outcome = y, tq = as.integer(sub('tq::([0-9]+):.*', '\\1', term)), cluster_df = 19L)]
  ct[, `:=`(period = paste0(tq %/% 4L, 'Q', tq %% 4L + 1L),
            ci_low = estimate - qt(.975, 19) * std_error,
            ci_high = estimate + qt(.975, 19) * std_error)]
  event_rows[[y]] <- ct
  keep_pre <- paste0('tq::(', paste((2021L * 4L):(2022L * 4L), collapse = '|'), '):')
  w <- wald(fit, keep = keep_pre, print = FALSE)
  pretests[[y]] <- data.table(outcome = y, statistic = unname(w$stat), p_value = unname(w$p),
    df1 = unname(w$df1), df2 = unname(w$df2), n = nobs(fit), banks = 20L,
    test = 'Conventional bank-clustered joint Wald F, five pre-event quarters; reference 2022Q2')
  saveRDS(fit, file.path(out, paste0('event_study_', y, '.rds')))
}
events <- rbindlist(event_rows); pre <- rbindlist(pretests)
# Optional historical audit comparison if archive CSV is present; primary estimation is independent.
old_event_path <- 'outputs/submission/agy_new_fiinpro_20261208/table_new_fiinpro_event_study_coefficients.csv'
r09_audit_status <- 'SKIPPED_OPTIONAL_FILE_ABSENT'
if (file.exists(old_event_path)) {
  old <- fread(old_event_path)
  old <- old[outcome == 'log_deposit_expense_alldep', .(term, old_estimate = estimate, old_se = std_error)]
  comparison <- merge(events[outcome == 'log_deposit_expense'], old, by = 'term')
  stopifnot(nrow(comparison) == 15L, max(abs(comparison$estimate - comparison$old_estimate)) < 1e-10,
            max(abs(comparison$std_error - comparison$old_se)) < 1e-10)
  fwrite(comparison, file.path(out, 'event_study_R09_coefficient_verification.csv'))
  r09_audit_status <- 'MATCHED_OPTIONAL_ARCHIVE'
}
stopifnot(abs(pre[outcome == 'log_deposit_expense', p_value] - 0.026723868121124) < 1e-10)
fwrite(events, file.path(out, 'event_study_coefficients.csv'))
fwrite(pre, file.path(out, 'pretrend_tests.csv'))

draw_event <- function() {
  z <- events[outcome == 'log_deposit_expense']; setorder(z, tq)
  z <- rbind(z, data.table(tq = 2022L * 4L + 1L, estimate = 0, ci_low = 0, ci_high = 0), fill = TRUE)
  setorder(z, tq)
  par(mar = c(5.2, 5.0, 2.5, 1.2))
  plot(z$tq, z$estimate, ylim = range(c(z$ci_low, z$ci_high, 0)), type = 'n', xaxt = 'n',
       xlab = '', ylab = 'Log deposit-expense difference per 10 pp baseline CASA',
       main = 'Quarterly deposit expense, controlling for deposit volume')
  usr <- par('usr')
  rect(2022L * 4L + 1.5, usr[3], 2022L * 4L + 3.5, usr[4], col = '#EDF2F7', border = NA)
  rect(2022L * 4L + 3.5, usr[3], 2023L * 4L + 1.5, usr[4], col = '#FFF3E4', border = NA)
  abline(h = 0, lty = 2, col = '#666666')
  intervals <- z[ci_high > ci_low]
  arrows(intervals$tq, intervals$ci_low, intervals$tq, intervals$ci_high, angle = 90, code = 3, length = .04, col = '#5E6D7A')
  points(z$tq, z$estimate, pch = 19, col = '#17365D')
  axis(1, at = z$tq, labels = paste0(z$tq %/% 4L, 'Q', z$tq %% 4L + 1L), las = 2, cex.axis = .8)
  mtext('Reference: 2022Q2. Conventional 95% bank-clustered intervals, t(19).', side = 1, line = 4.1, cex = .8)
}
png(file.path(out, 'primary_NB151_event_study.png'), width = 1900, height = 1050, res = 170)
draw_event(); dev.off()
pdf(file.path(out, 'primary_NB151_event_study.pdf'), width = 10.8, height = 6)
draw_event(); dev.off()

coeff <- rbindlist(tables); wild <- rbindlist(boots)
primary <- merge(coeff[model == 'primary_NB151_three_windows' & term %in% terms_main],
                 wild[model == 'primary_NB151_three_windows', .(model, term, p_value_wild)], by = c('model', 'term'))
primary[, `:=`(p_holm_cluster = p.adjust(p_value_cluster_t, 'holm'), p_holm_wild = p.adjust(p_value_wild, 'holm'),
              percent_equivalent = 100 * expm1(estimate))]
fwrite(primary, file.path(out, 'primary_three_window_results.csv'))
combined <- merge(coeff, wild[, .(model, term, p_value_wild, draws, weights, null_imposed)],
                  by = c('model', 'term'), all.x = TRUE)
combined[, inference_note := fifelse(is.na(p_value_wild), 'Conventional bank-clustered t only; no wild test run for this term',
                                    'Conventional bank-clustered t and null-imposed Webb wild bootstrap')]
fwrite(combined, file.path(out, 'all_model_results_with_inference.csv'), na = '')
fwrite(combined[family == 'robustness' & term %in% c('E_Hike', 'A_Hike')], file.path(out, 'robustness_Hike_summary.csv'))

# New full-window robustness summary and control-interaction tables.
robust_windows <- combined[family == 'robustness' & term %in% c('E_Hike', 'E_Adjust', 'E_Later', 'A_Hike', 'A_Adjust', 'A_Later')]
robust_windows[, window := sub('^[EA]_', '', term)]
robust_windows[, window_order := match(window, windows)]
setorder(robust_windows, model, window_order)
robust_windows[, window_order := NULL]
fwrite(robust_windows[, .(model, term, window, estimate, std_error, t_value, p_value_cluster_t,
                          p_value_wild, draws, ci_low, ci_high, n, banks, quarters, inference_note)],
       file.path(out, 'robustness_all_windows.csv'), na = '')

control_interactions <- combined[model %in% c('robust_frozen_size', 'robust_state_majority', 'robust_size_and_state') &
                                   grepl('^(size|state)_', term)]
control_interactions[, `:=`(control_group = sub('_.*$', '', term),
                            window = sub('^(size|state)_', '', term))]
control_interactions[, window_order := match(window, windows)]
setorder(control_interactions, model, control_group, window_order)
control_interactions[, window_order := NULL]
fwrite(control_interactions[, .(model, term, control_group, window, estimate, std_error, t_value,
                                p_value_cluster_t, p_value_wild, ci_low, ci_high, n, banks, quarters, inference_note)],
       file.path(out, 'robustness_control_interactions.csv'), na = '')

stopifnot(identical(input_md5, unname(tools::md5sum(input))), nrow(wild) == 26L,
          nrow(placebo_table) == 3L,
          status[['robust_exclude_state3']]$n == 272L,
          status[['robust_exclude_state3']]$banks == 17L,
          status[['robust_exclude_eight_bankyears']]$n == 288L,
          status[['robust_balanced_exclude_flagged_banks']]$n == 256L,
          status[['robust_balanced_exclude_flagged_banks']]$banks == 16L)
write_json(list(status = 'COMPLETED', analysis_label = 'Post-review specification; not preregistered',
  input = input, input_md5_before_and_after = input_md5, input_rows = 480L, sample_rows = 320L, banks = 20L,
  primary = primary, direct_contrast = merge(contrast, wild[model == 'primary_Hike_minus_Adjust', .(model, term, p_value_wild)], by = c('model', 'term')),
  secondary = combined[family == 'secondary'],
  robustness_Hike = combined[family == 'robustness' & term %in% c('E_Hike', 'A_Hike')],
  robustness_all_windows = robust_windows,
  robustness_control_interactions = control_interactions,
  preperiod_placebo = placebo_table,
  annual_CASA_check = tables[['annual_CASA_mean_reversion_association']], pretrend = pre,
  bootstrap = list(draws = reps, seed = seed, weights = 'Webb six-point', null_imposed = TRUE,
                   tests = nrow(wild), fixed_seed_each_test = TRUE),
  model_status = rbindlist(status), R09_optional_audit_status = r09_audit_status,
  runtime = list(R_version = R.version.string, platform = R.version$platform,
                 working_directory = getwd(), command_arguments = commandArgs(), library_paths = .libPaths(),
                 package_versions = as.list(vapply(c('data.table', 'fixest', 'jsonlite', 'dqrng', 'fwildclusterboot'),
                                                  function(p) as.character(packageVersion(p)), character(1)))),
  elapsed_seconds = as.numeric(difftime(Sys.time(), started, units = 'secs'))),
  file.path(out, 'key_results.json'), pretty = TRUE, auto_unbox = TRUE, dataframe = 'rows', na = 'null')
writeLines(capture.output(sessionInfo()), file.path(out, 'sessionInfo.txt'))
writeLines(c('Input is immutable (480 rows including 2020 baseline and helper periods); normalized/derived fields are separate.',
 'Main estimation output panel data/VuDucHuy_Phase2_Main_Panel.csv (320 rows) is generated from the 480-row input.',
 'Primary outcome: log quarterly NB151 deposit-interest expense; not a realized customer-deposit rate.',
 'Exposure: frozen 2020 CASA percentage / 10. Bank and quarter fixed effects.',
 'Reference 2021Q1-2022Q2; Hike 2022Q3-Q4; Adjust 2023Q1-Q2; Later 2023Q3-2024Q4.',
 'All coefficient confidence intervals use conventional bank-clustered t(G-1).',
 'All 26 declared wild tests use 9,999 null-imposed Webb draws and fixed seed 20261215.',
 'Holm adjustment treats the three primary windows as one separate family; all raw p values retained.',
 'Balanced 16-bank restriction includes 9,999-draw Webb wild bootstrap tests for E_Hike, E_Adjust, and E_Later.',
 'Control interaction terms (size_* and state_*) report conventional bank-clustered t tests only (exploratory).',
 'Preperiod placebos (2021Q1-2022Q2, 2021Q4 break) are estimated for log_deposit_expense, cof_ttm_pct, and log_nonterm.',
 'Annual CASA interaction check has 2021 reference and no episode windows; it is a different estimand.',
 'Frozen 2020 size is a sensitivity control: 34/80 underlying asset observations have public-aggregator scope not stated.',
 'Pretrends do not support causal interpretation; concurrent SCB and corporate-bond stress remain confounders.'),
 file.path(out, 'analysis_notes.txt'))
cat('CASA_ANALYSIS_COMPLETED\n')
print(primary[, .(term, estimate, std_error, p_value_cluster_t, p_value_wild, p_holm_wild)])
print(placebo_table[, .(outcome, estimate, std_error, p_value_cluster_t)])
print(pre)
