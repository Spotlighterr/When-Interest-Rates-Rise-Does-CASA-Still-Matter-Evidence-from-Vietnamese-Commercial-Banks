source(".Rprofile")
library(data.table)
library(jsonlite)
# SYNTHETIC TEST ONLY. Additional bank column reproduces a data.table name-shadowing risk.
fixture <- data.table(bank=c("SYNTHETIC_A","SYNTHETIC_A","SYNTHETIC_B","SYNTHETIC_B"),
 bank_code=c("SYNTHETIC_A","SYNTHETIC_A","SYNTHETIC_B","SYNTHETIC_B"),year=2022,
 quarter=c(2,3,2,3),demand_rate_avg_pct=c(.2,.3,.2,.3),other_customer_rate_avg_pct=c(4,6,4,6),
 avg_demand_deposits_mn=c(40,30,40,30),avg_other_customer_deposits_mn=c(60,70,60,70),
 rate_measure_type="quarterly_realized_avg",rate_period_basis="quarter",balance_average_basis="reported_period_average",
 deposit_expense_scope="customer_only",rate_source_evidence="SYNTHETIC_TEST_ONLY",balance_source_evidence="SYNTHETIC_TEST_ONLY")
dir.create("qa/fixtures",showWarnings=FALSE)
input <- "qa/fixtures/SYNTHETIC_decomposition_runner_v1.csv"
fwrite(fixture,input)
output_parent <- "qa/results/decomposition_runner_fixture"
rc <- system2(file.path(R.home("bin"),"Rscript.exe"),c("code/R/06_run_cost_decomposition.R",input,output_parent))
if(rc!=0L) stop("Synthetic runner failed")
status_files <- sort(list.files(output_parent,pattern="run_status.json",recursive=TRUE,full.names=TRUE))
latest <- tail(status_files,1)
status <- read_json(latest,simplifyVector=TRUE)
stopifnot(status$executed,status$comparisons==2L,status$eligible_rows==4L)
result <- fread(file.path(dirname(latest),"cost_decomposition.csv"))
stopifnot(setequal(result$bank_code,c("SYNTHETIC_A","SYNTHETIC_B")),all(abs(result$change_pp-1.81)<1e-10))
cat("PASS: SYNTHETIC runner resolves each bank separately; two exact comparisons; fixtures stay under qa.\n")
