# Synthetic fixture exclusively for exercising the full code path, never research.
source(".Rprofile")
library(data.table)
set.seed(91203)
base <- fread("data/processed/pilot_bank_quarter_input_v1.csv", na.strings=c("","NA"))[1]
grid <- CJ(bank_number=1:20, year=2020:2024, quarter=1:4)
d <- base[rep(1L,nrow(grid))]
d[, `:=`(bank=paste0("SYNTHETIC_TEST_ONLY_",grid$bank_number),
 bank_code=paste0("TEST",grid$bank_number),year=grid$year,quarter=grid$quarter,
 customer_deposits_mn=1000+grid$bank_number*30+runif(.N,10,100),
 total_assets_mn=3000+grid$bank_number*50+runif(.N,100,800),
 gross_loans_mn=700+grid$bank_number*10+runif(.N,10,80),
 interbank_deposits_mn=100+runif(.N,10,80),deposit_expense_ytd_mn=NA_real_,
 deposit_expense_quarter_mn=runif(.N,3,12),
 deposit_expense_scope=ifelse(grid$bank_number<=10,"customer_only","all_deposits"),
 expense_period_basis="quarter",source_url="SYNTHETIC_TEST_ONLY_NO_SOURCE",
 source_notes="SYNTHETIC_TEST_ONLY_NOT_RESEARCH")]
d[, demand_deposits_mn:=customer_deposits_mn*(0.1+grid$bank_number/100+runif(.N,0,0.03))]
dir.create("qa/results/pipeline_fixture",showWarnings=FALSE)
fwrite(d,"qa/results/pipeline_fixture/SYNTHETIC_TEST_ONLY.csv",na="")
cat("SYNTHETIC_TEST_ONLY_FIXTURE_READY\n")
