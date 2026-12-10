# Reproducible Supplementary Analysis:
# 1. STB Matched-Scope All-Deposit Accounting Cost (2020H1-2024H2, 10 half-years + 5 annuals)
# 2. Validation against existing code/10_supplementary_all_deposit_cost.R and frozen main panel (cof_ttm_pct, reported_casa_pct)
# 3. VCB 2022Q2-Q3 scope audit summary
#
# Never interprets matched-scope all-deposit accounting cost as customer-only cost or realized bucket rates.
source(".Rprofile")
library(data.table)
library(jsonlite)

out_dir <- file.path("outputs", "submission", "agy_neon_20261208")
dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

# 1. Load new dated STB 10-half-year dataset & validate with existing project validator
stb_hy <- fread("data/processed/STB_half_year_all_deposit_cost_2020_2024_20261208_v1.csv", na.strings = c("", "NA"))
stb_fy <- fread("data/processed/STB_annual_all_deposit_cost_2020_2024_20261208_v1.csv", na.strings = c("", "NA"))
vcb_audit <- fread("data/processed/VCB_2022Q2_Q3_scope_resolution_20261208_v1.csv", na.strings = c("", "NA"))
main_panel <- fread("outputs/submission/20261207T165620Z/transformed_panel.csv", na.strings = c("", "NA"))

stopifnot(nrow(stb_hy) == 10L, nrow(stb_fy) == 5L, nrow(vcb_audit) == 2L)

source("code/10_supplementary_all_deposit_cost.R")
validated_stb <- calculate_six_month_all_deposit_cost(stb_hy)
stopifnot(nrow(validated_stb) == 10L)

# 2. Merge STB half-years with frozen main panel at half-year end quarters (Q2 and Q4)
stb_main <- main_panel[bank == "STB", .(
  end_quarter = period,
  main_tight = tight,
  main_ease = ease,
  cof_ttm_pct,
  reported_casa_pct,
  main_customer_deposits_mn = customer_deposits_mn,
  main_interbank_deposits_mn = interbank_deposits_mn
)]

m <- merge(validated_stb, stb_main, by = "end_quarter", all.x = TRUE, sort = FALSE)
setorder(m, year, half)

# Exact stock reconciliation between our visually verified PDF extracts and the frozen main panel
stopifnot(
  all(abs(m$customer_deposits_end_vnd_mn - m$main_customer_deposits_mn) == 0),
  all(abs(m$interbank_deposits_end_vnd_mn - m$main_interbank_deposits_mn) == 0)
)

m[, regime := fifelse(
  year < 2022 | (year == 2022 & half == 1), "Pre-tightening (2020H1-2022H1)",
  fifelse((year == 2022 & half == 2) | (year == 2023 & half == 1), "Tightening (2022H2-2023H1)",
          "Easing (2023H2-2024H2)")
)]
m[, gap_6m_minus_cofttm_pp := annualized_6m_all_deposit_cost_pct - cof_ttm_pct]
m[, half_index := .I]

# Table 1: Full 10-half-year STB matched-scope series merged with main panel
table1 <- m[, .(
  bank,
  period,
  end_quarter,
  regime,
  flow_derivation,
  expense_6m_vnd_mn,
  average_all_deposits_vnd_mn = round(endpoint_average_deposits_mn, 1),
  annualized_6m_all_deposit_cost_pct = round(annualized_6m_all_deposit_cost_pct, 4),
  naive_customer_only_denom_cost_pct = round(naive_customer_only_denom_cost_pct, 4),
  scope_mismatch_bias_pp = round(scope_mismatch_bias_pp, 4),
  interbank_share_of_all_deposits_pct = round(interbank_share_of_all_deposits_pct, 4),
  cof_ttm_pct = round(cof_ttm_pct, 4),
  gap_6m_minus_cofttm_pp = round(gap_6m_minus_cofttm_pp, 4),
  reported_casa_pct = round(reported_casa_pct, 4),
  expense_note,
  source_id
)]
fwrite(table1, file.path(out_dir, "table1_stb_half_year_all_deposit_cost_2020_2024.csv"))

# Table 2: Regime summary & validation metrics (including TTM lag analysis)
regime_summary <- m[, .(
  n_half_years = .N,
  n_direct_h1 = sum(flow_derivation == "DIRECT_REVIEWED_6M"),
  n_derived_h2 = sum(flow_derivation == "DERIVED_AUDITED_FY_MINUS_REVIEWED_H1"),
  mean_6m_all_deposit_cost_pct = round(mean(annualized_6m_all_deposit_cost_pct), 4),
  min_6m_all_deposit_cost_pct = round(min(annualized_6m_all_deposit_cost_pct), 4),
  max_6m_all_deposit_cost_pct = round(max(annualized_6m_all_deposit_cost_pct), 4),
  mean_cof_ttm_pct = round(mean(cof_ttm_pct), 4),
  mean_reported_casa_pct = round(mean(reported_casa_pct), 4),
  mean_interbank_share_pct = round(mean(interbank_share_of_all_deposits_pct), 4),
  mean_scope_mismatch_bias_pp = round(mean(scope_mismatch_bias_pp), 4)
), by = regime]
fwrite(regime_summary, file.path(out_dir, "table2_stb_regime_summary_2020_2024.csv"))

# Annual comparison (FY 3pt matched-scope all-deposit cost vs Q4 cof_ttm_pct)
stb_fy_m <- merge(
  stb_fy,
  main_panel[bank == "STB" & quarter == 4, .(year, q4_cof_ttm_pct = cof_ttm_pct, q4_reported_casa_pct = reported_casa_pct)],
  by = "year", all.x = TRUE
)
stb_fy_m[, diff_fy3pt_minus_cofttm_pp := round(annual_all_deposit_cost_3pt_pct - q4_cof_ttm_pct, 4)]
fwrite(stb_fy_m, file.path(out_dir, "table2b_stb_annual_all_deposit_vs_cofttm_2020_2024.csv"))

# Table 3: VCB 2022Q2-Q3 scope audit
fwrite(vcb_audit, file.path(out_dir, "table3_vcb_2022q2_q3_scope_audit.csv"))

# Lag/contemporaneous correlation & MAE validation metrics
cor_contemp <- cor(m$annualized_6m_all_deposit_cost_pct, m$cof_ttm_pct)
mae_contemp <- mean(abs(m$annualized_6m_all_deposit_cost_pct - m$cof_ttm_pct))
# Does cof_ttm_pct(t+1) track contemporaneous 6M cost(t) more closely due to 4-quarter trailing average?
cor_lead1_cofttm <- cor(m$annualized_6m_all_deposit_cost_pct[1:9], m$cof_ttm_pct[2:10])
mae_lead1_cofttm <- mean(abs(m$annualized_6m_all_deposit_cost_pct[1:9] - m$cof_ttm_pct[2:10]))
cor_direct_h1 <- cor(
  m[flow_derivation == "DIRECT_REVIEWED_6M", annualized_6m_all_deposit_cost_pct],
  m[flow_derivation == "DIRECT_REVIEWED_6M", cof_ttm_pct]
)
cor_cost_casa <- cor(m$annualized_6m_all_deposit_cost_pct, m$reported_casa_pct)
cor_fy_cofttm <- cor(stb_fy_m$annual_all_deposit_cost_3pt_pct, stb_fy_m$q4_cof_ttm_pct)
mae_fy_cofttm <- mean(abs(stb_fy_m$annual_all_deposit_cost_3pt_pct - stb_fy_m$q4_cof_ttm_pct))

metrics <- list(
  stb_half_year_observations = nrow(m),
  stb_direct_h1_observations = sum(m$flow_derivation == "DIRECT_REVIEWED_6M"),
  stb_derived_h2_observations = sum(m$flow_derivation == "DERIVED_AUDITED_FY_MINUS_REVIEWED_H1"),
  stb_annual_observations = nrow(stb_fy_m),
  vcb_audited_filings = nrow(vcb_audit),
  exact_stock_reconciliation_with_main_panel = TRUE,
  stb_peak_6m_cost_period = m[which.max(annualized_6m_all_deposit_cost_pct), period],
  stb_peak_6m_cost_pct = round(max(m$annualized_6m_all_deposit_cost_pct), 4),
  stb_trough_6m_cost_period = m[which.min(annualized_6m_all_deposit_cost_pct), period],
  stb_trough_6m_cost_pct = round(min(m$annualized_6m_all_deposit_cost_pct), 4),
  stb_peak_cofttm_period = m[which.max(cof_ttm_pct), period],
  stb_peak_cofttm_pct = round(max(m$cof_ttm_pct), 4),
  corr_6m_cost_vs_cofttm_contemporaneous = round(cor_contemp, 4),
  mae_6m_cost_vs_cofttm_contemporaneous_pp = round(mae_contemp, 4),
  corr_6m_cost_t_vs_cofttm_t_plus_1_halfyear = round(cor_lead1_cofttm, 4),
  mae_6m_cost_t_vs_cofttm_t_plus_1_halfyear_pp = round(mae_lead1_cofttm, 4),
  corr_direct_h1_cost_vs_cofttm = round(cor_direct_h1, 4),
  corr_fy_3pt_cost_vs_q4_cofttm = round(cor_fy_cofttm, 4),
  mae_fy_3pt_cost_vs_q4_cofttm_pp = round(mae_fy_cofttm, 4),
  corr_6m_cost_vs_reported_casa_pct = round(cor_cost_casa, 4),
  interbank_share_2020H1_pct = round(m[period == "2020H1", interbank_share_of_all_deposits_pct], 4),
  interbank_share_2024H2_pct = round(m[period == "2024H2", interbank_share_of_all_deposits_pct], 4),
  scope_mismatch_bias_2020H1_pp = round(m[period == "2020H1", scope_mismatch_bias_pp], 4),
  scope_mismatch_bias_2024H2_pp = round(m[period == "2024H2", scope_mismatch_bias_pp], 4),
  interpretation_boundary = "STB matched-scope six-month and annual all-deposit accounting costs cover customer deposits plus other credit institution deposits; not customer-only cost, not realized demand/term bucket rates, and not a causal estimate."
)
write_json(metrics, file.path(out_dir, "stb_vcb_supplementary_metrics.json"), auto_unbox = TRUE, pretty = TRUE)

# 3. Publication-quality 2-panel figure
png(file.path(out_dir, "fig1_stb_matched_scope_cost_vs_casa_and_cofttm_2020_2024.png"),
    width = 1600, height = 1150, res = 150)
par(mfrow = c(2, 1), mar = c(4.2, 4.8, 3.2, 4.8), family = "sans")

x <- m$half_index
labs <- m$period
is_h1 <- m$flow_derivation == "DIRECT_REVIEWED_6M"

# Panel A: Matched-scope 6M all-deposit cost vs Main-panel CoF TTM
plot(x, m$annualized_6m_all_deposit_cost_pct, type = "n",
     ylim = c(3.0, 7.0), xaxt = "n", xlab = "",
     ylab = "Annualized cost (%)",
     main = "Panel A: STB Matched-Scope 6M All-Deposit Cost vs. Vendor CoF TTM (2020H1-2024H2)")
rect(5.5, 3.0, 7.5, 7.0, col = rgb(0.95, 0.85, 0.85, 0.45), border = NA)
rect(7.5, 3.0, 10.4, 7.0, col = rgb(0.85, 0.93, 0.88, 0.45), border = NA)
grid(nx = NA, ny = NULL, col = "gray85", lty = "dotted")
lines(x, m$annualized_6m_all_deposit_cost_pct, col = "#1B4F72", lwd = 2.4)
points(x[is_h1], m$annualized_6m_all_deposit_cost_pct[is_h1], pch = 19, cex = 1.3, col = "#1B4F72")
points(x[!is_h1], m$annualized_6m_all_deposit_cost_pct[!is_h1], pch = 17, cex = 1.3, col = "#2E86C1")
lines(x, m$cof_ttm_pct, col = "#B03A2E", lwd = 2.2, lty = 2)
points(x, m$cof_ttm_pct, pch = 15, cex = 1.0, col = "#B03A2E")
axis(1, at = x, labels = labs, las = 1, cex.axis = 0.95)
text(6.5, 6.85, "Tightening", col = "#922B21", font = 2, cex = 0.9)
text(9.0, 6.85, "Easing", col = "#1E8449", font = 2, cex = 0.9)
legend("topleft",
       legend = c("6M All-Deposit Cost (Direct Reviewed H1)",
                  "6M All-Deposit Cost (Audited FY minus H1)",
                  "Main-Panel Vendor CoF TTM (End-of-Half)"),
       col = c("#1B4F72", "#2E86C1", "#B03A2E"),
       pch = c(19, 17, 15), lty = c(1, 1, 2), lwd = c(2.4, 2.4, 2.2),
       bty = "n", cex = 0.88)

# Panel B: STB Reported CASA Share (%) and Interbank Deposit Share (%)
plot(x, m$reported_casa_pct, type = "n",
     ylim = c(14, 24), xaxt = "n", xlab = "Half-Year Period",
     ylab = "Reported CASA share (%)",
     main = "Panel B: STB Reported CASA Share and Interbank Deposit Share of All Deposits")
rect(5.5, 14, 7.5, 24, col = rgb(0.95, 0.85, 0.85, 0.45), border = NA)
rect(7.5, 14, 10.4, 24, col = rgb(0.85, 0.93, 0.88, 0.45), border = NA)
grid(nx = NA, ny = NULL, col = "gray85", lty = "dotted")
lines(x, m$reported_casa_pct, col = "#117A65", lwd = 2.4)
points(x, m$reported_casa_pct, pch = 19, cex = 1.2, col = "#117A65")
axis(1, at = x, labels = labs, las = 1, cex.axis = 0.95)

par(new = TRUE)
plot(x, m$interbank_share_of_all_deposits_pct, type = "b", pch = 18, cex = 1.3,
     col = "#7D3C98", lwd = 2.0, lty = 3, ylim = c(0, 10),
     axes = FALSE, xlab = "", ylab = "")
axis(4, col.axis = "#7D3C98", col = "#7D3C98")
mtext("Interbank deposit share (% of all deposits)", side = 4, line = 3.0, col = "#7D3C98", cex = 0.95)
legend("topleft",
       legend = c("Reported CASA Share (left axis, %)",
                  "Interbank Share of All Deposits (right axis, %)"),
       col = c("#117A65", "#7D3C98"),
       pch = c(19, 18), lty = c(1, 3), lwd = c(2.4, 2.0),
       bty = "n", cex = 0.88)
dev.off()

writeLines(capture.output(sessionInfo()), file.path(out_dir, "supplementary_sessionInfo.txt"))
cat("SUPPLEMENTARY_ANALYSIS_OK\n")
cat(toJSON(metrics, auto_unbox = TRUE, pretty = TRUE), "\n")
