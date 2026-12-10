# SYNTHETIC UNIT-TEST FIXTURE ONLY. Never merge into data/ or research outputs.
make_synthetic_panel <- function() {
  set.seed(20261203)
  fixture <- expand.grid(bank_id = sprintf("TEST_%02d", 1:15), quarter_id = 1:16,
                         KEEP.OUT.ATTRS = FALSE, stringsAsFactors = FALSE)
  bank_effect <- rep(rnorm(15), times = 16)
  time_effect <- rep(rnorm(16), each = 15)
  fixture$x <- rnorm(nrow(fixture)) + bank_effect + time_effect
  fixture$y <- 2.5 * fixture$x + bank_effect - 0.4 * time_effect + rnorm(nrow(fixture))
  fixture$data_origin <- "SYNTHETIC_TEST_ONLY"
  fixture
}
