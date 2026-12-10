# Runtime/algorithm checks only. No genuine-bank inference occurs in this file.
source(".Rprofile")
source("qa/fixtures/synthetic_panel.R")
fixture <- make_synthetic_panel()
stopifnot(all(fixture$data_origin == "SYNTHETIC_TEST_ONLY"))
fit <- fixest::feols(y ~ x | bank_id + quarter_id, data = fixture,
                    vcov = ~bank_id,
                    ssc = fixest::ssc(K.adj = FALSE, G.adj = FALSE), notes = FALSE)
reference <- lm(y ~ x + factor(bank_id) + factor(quarter_id), data = fixture)
beta_error <- abs(unname(coef(fit)["x"]) - unname(coef(reference)["x"]))
stopifnot(beta_error < 1e-9)
reference_vcov <- sandwich::vcovCL(reference, cluster = fixture$bank_id,
                                   type = "HC0", cadjust = FALSE)
se_error <- abs(unname(sqrt(vcov(fit)["x", "x"])) - sqrt(reference_vcov["x", "x"]))
stopifnot(se_error < 1e-9)

# Explicit bank and quarter indicators preserve both FE sets in lm bootstrap.
# Use identical random seeds to check reproducibility, not statistical conclusions.
bootstrap_once <- function() {
  set.seed(20261203)
  dqrng::dqset.seed(20261203)
  fwildclusterboot::boottest(reference, param = "x", clustid = "bank_id", B = 199,
                            r = 2.5, type = "webb", engine = "R", conf_int = FALSE,
                            nthreads = 1)
}
boot_one <- bootstrap_once()
boot_two <- bootstrap_once()
stopifnot(is.finite(boot_one$p_val), boot_one$p_val > 0, boot_one$p_val < 1)
stopifnot(identical(boot_one$p_val, boot_two$p_val))
dir.create("qa/results", recursive = TRUE, showWarnings = FALSE)
jsonlite::write_json(list(
  checked_at_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  status = "PASS", data_origin = "SYNTHETIC_TEST_ONLY", runtime = R.version.string,
  bank_and_quarter_FE_matches_explicit_dummy_OLS = TRUE,
  coefficient_absolute_difference = beta_error,
  unadjusted_cluster_SE_matches_independent_sandwich = TRUE,
  standard_error_absolute_difference = se_error,
  Webb_bootstrap_runs = TRUE, bootstrap_replications_for_test_only = 199,
  seeded_bootstrap_reproducible = TRUE, research_findings = FALSE
), "qa/results/R_econometrics_smoke_v1.json", pretty = TRUE, auto_unbox = TRUE)
cat("CASA_R_SYNTHETIC_ECONOMETRICS_TEST_OK\n")
