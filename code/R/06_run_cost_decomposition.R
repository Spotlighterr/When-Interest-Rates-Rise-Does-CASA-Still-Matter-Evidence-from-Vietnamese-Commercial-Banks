# Real-input preflight and exact accounting decomposition, without proxy substitution.
source(".Rprofile")
library(data.table)
library(jsonlite)
source("code/R/05_cost_decomposition.R")
args <- commandArgs(trailingOnly=TRUE)
input <- if(length(args)) args[1] else "data/processed/pilot_bank_quarter_input_v6.csv"
output_parent <- if(length(args)>=2L) args[2] else "outputs/R_decomposition"
out <- file.path(output_parent,format(Sys.time(),"%Y%m%dT%H%M%SZ",tz="UTC"))
if(!dir.create(out,recursive=TRUE)) stop("Refusing to overwrite decomposition run")
d <- fread(input,na.strings=c("","NA"))
required <- c("bank_code","year","quarter","demand_rate_avg_pct","other_customer_rate_avg_pct",
  "avg_demand_deposits_mn","avg_other_customer_deposits_mn","rate_measure_type",
  "rate_period_basis","balance_average_basis","deposit_expense_scope",
  "rate_source_evidence","balance_source_evidence")
missing_fields <- setdiff(required,names(d))
status <- list(input=input,input_md5=unname(tools::md5sum(input)),executed=FALSE,
  function_implemented=TRUE,missing_fields=missing_fields,rows=nrow(d),
  reference_period="2022Q2",interpretation="Accounting identity, not causal identification")
if(length(missing_fields)) {
  status$reason <- "Required reported average balances or source-evidence fields absent"
} else {
  if(anyDuplicated(d[,.(bank_code,year,quarter)])) stop("Duplicate bank-quarter")
  present <- function(x) !is.na(x)&nzchar(trimws(as.character(x)))
  eligible <- Reduce(`&`,lapply(d[,..required],present)) &
    d$rate_measure_type=="quarterly_realized_avg" & d$rate_period_basis=="quarter" &
    d$balance_average_basis=="reported_period_average" & d$deposit_expense_scope=="customer_only"
  eligible[is.na(eligible)] <- FALSE
  fwrite(d[,.(bank_code,year,quarter,eligible)],file.path(out,"eligibility.csv"),na="")
  results <- list()
  for(selected_code in unique(d$bank_code[eligible])) {
    base <- d[eligible & bank_code==selected_code & year==2022 & quarter==2]
    current <- d[eligible & bank_code==selected_code & (4*year+quarter>4*2022+2)]
    if(nrow(base)!=1L||!nrow(current)) next
    for(i in seq_len(nrow(current)))
      results[[length(results)+1L]] <- decompose_customer_cost(as.list(base),as.list(current[i]))
  }
  status$eligible_rows <- sum(eligible)
  status$comparisons <- length(results)
  status$executed <- length(results)>0L
  status$reason <- if(status$executed) "Exact decomposition computed from eligible inputs" else
    "No eligible observed base/current pair; no rate or balance proxy substituted"
  if(status$executed) fwrite(rbindlist(results),file.path(out,"cost_decomposition.csv"),na="")
}
write_json(status,file.path(out,"run_status.json"),auto_unbox=TRUE,pretty=TRUE,na="null")
cat("CASA_DECOMPOSITION_PREFLIGHT_OK; executed=",status$executed,"; ",status$reason,"\n",sep="")
