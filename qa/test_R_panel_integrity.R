# TEST ONLY: deliberate missing quarters, counterparty switches and data errors.
source(".Rprofile")
library(data.table)
source("code/R/02_prepare_panel.R")
base <- fread("data/processed/pilot_bank_quarter_input_v1.csv", na.strings=c("","NA"))[1]
fixture <- base[rep(1L,4L)]
fixture[, `:=`(bank_code="TEST_ONLY", year=2022L, quarter=1:4,
  demand_deposits_mn=c(20,30,40,50), customer_deposits_mn=c(100,110,120,130),
  total_assets_mn=200, gross_loans_mn=80, interbank_deposits_mn=10,
  deposit_expense_ytd_mn=c(1,3,6,10),deposit_expense_quarter_mn=NA_real_,
  deposit_expense_scope="customer_only",expense_period_basis="ytd")]
full <- prepare_casa_panel(fixture)
stopifnot(identical(full$deposit_expense_q,c(1,2,3,4)))
stopifnot(is.na(full$avg_customer_deposits[1]),abs(full$customer_deposit_cost_pct[2]-800/105)<1e-12)
gap <- prepare_casa_panel(fixture[quarter!=2])
stopifnot(is.na(gap$deposit_expense_q[2]),is.na(gap$dcasa_pp[2]),is.na(gap$avg_customer_deposits[2]))
switched <- copy(fixture)
switched[quarter==3,deposit_expense_scope:="all_deposits"]
switch_result <- prepare_casa_panel(switched)
stopifnot(is.na(switch_result$deposit_expense_q[3]),is.na(switch_result$deposit_expense_q[4]))
unknown <- copy(fixture); unknown[,deposit_expense_scope:="unknown"]
unknown_result <- prepare_casa_panel(unknown)
stopifnot(all(is.na(unknown_result$customer_deposit_cost_pct)),all(is.na(unknown_result$all_deposit_cost_pct)))
not_ytd <- copy(fixture); not_ytd[quarter==2,expense_period_basis:="quarter"]
stopifnot(is.na(prepare_casa_panel(not_ytd)$deposit_expense_q[3]))
must_fail <- function(x) stopifnot(inherits(tryCatch(prepare_casa_panel(x),error=identity),"error"))
must_fail(rbind(fixture,fixture[1]))
invalid <- copy(fixture); invalid[quarter==3,deposit_expense_ytd_mn:=2]; must_fail(invalid)
invalid <- copy(fixture); invalid[1,customer_deposits_mn:=1]; must_fail(invalid)
invalid <- copy(fixture); invalid[1,deposit_expense_quarter_mn:=9]; must_fail(invalid)
invalid <- copy(fixture); invalid[1,report_scope:="separate"]; must_fail(invalid)
invalid <- copy(fixture); invalid[,demand_deposits_mn:=as.character(demand_deposits_mn)]
invalid[1,demand_deposits_mn:="garbage"]; must_fail(invalid)
baseline <- rbind(copy(fixture)[,year:=2020L],copy(fixture)[,year:=2022L])
stopifnot(all(prepare_casa_panel(baseline)$pre_casa_n==4L))
stopifnot(all(is.na(prepare_casa_panel(baseline[!(year==2020 & quarter %in% c(2,3))])$pre_casa_pct)))
annual <- copy(fixture)
annual[,deposit_expense_annual_mn:=NA_real_]
annual[quarter==4,`:=`(expense_period_basis="annual",deposit_expense_ytd_mn=NA_real_,deposit_expense_annual_mn=10)]
annual_result <- prepare_casa_panel(annual)
stopifnot(annual_result$deposit_expense_q[4]==4,
          annual_result$expense_flow_origin[4]=="derived_annual_minus_9m")
stopifnot(is.na(prepare_casa_panel(annual[quarter!=3])$deposit_expense_q[3]))
changed <- copy(annual);changed[quarter==4,deposit_expense_scope:="all_deposits"]
stopifnot(is.na(prepare_casa_panel(changed)$deposit_expense_q[4]))
invalid <- copy(annual);invalid[quarter==4,deposit_expense_annual_mn:=5];must_fail(invalid)
invalid <- copy(annual);invalid[quarter==4,deposit_expense_quarter_mn:=10];must_fail(invalid)
old_year <- rbind(copy(annual)[quarter==3][,year:=2021L],copy(annual)[quarter==4])
stopifnot(is.na(prepare_casa_panel(old_year)$deposit_expense_q[2]))
writeLines("PASS: exact calendar lags, YTD adjacency/basis/scope, cost denominators, missing preservation, duplicates, negative flows, scope mixing, flow conflicts, invalid numbers and baseline coverage.","qa/results/R_panel_integrity_v1.txt")
cat("CASA_R_PANEL_INTEGRITY_TEST_OK\n")
