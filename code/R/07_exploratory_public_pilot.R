# Genuine-data descriptive FE fits; never final H1/H2 inference with four banks.
source(".Rprofile")
library(data.table)
library(jsonlite)
source("code/R/02_prepare_panel.R")
args <- commandArgs(trailingOnly=TRUE)
input <- if(length(args)) args[1] else "data/processed/pilot_bank_quarter_input_v6.csv"
out <- file.path("outputs/exploratory_public_pilot",format(Sys.time(),"%Y%m%dT%H%M%SZ",tz="UTC"))
if(!dir.create(out,recursive=TRUE)) stop("Refusing overwrite")
d <- prepare_casa_panel(fread(input,na.strings=c("","NA")))
rhs <- c("exp_tight","exp_ease","lag_log_assets","lag_ldr")
sample <- d[year %between% c(2021,2024)]
sample <- sample[complete.cases(sample[,c("ln_demand",rhs),with=FALSE])]
if(nrow(sample)<12L||uniqueN(sample$bank_code)<3L) stop("Too little data even for descriptive sensitivity")
fit_one <- function(dat,excluded="NONE",controls=TRUE) {
  terms <- if(controls) rhs else rhs[1:2]
  formula <- as.formula(paste("ln_demand ~",paste(terms,collapse=" + "),"| bank_code + tq"))
  fit <- fixest::feols(formula,data=dat,notes=TRUE)
  if(nobs(fit)!=nrow(dat)||!all(terms %in% names(coef(fit)))) stop("Sample/rank problem")
  explicit <- lm(as.formula(paste("ln_demand ~",paste(terms,collapse=" + "),
      "+ factor(bank_code) + factor(tq)")),data=as.data.frame(dat))
  if(any(abs(coef(fit)-coef(explicit)[names(coef(fit))])>1e-8)) stop("FE/lm crosscheck failed")
  label <- paste(if(controls) "controls" else "uncontrolled",excluded,sep="_")
  saveRDS(fit,file.path(out,paste0(label,".rds")))
  data.table(specification=if(controls) "bank_and_quarter_FE_lagged_controls" else "bank_and_quarter_FE",
    excluded_bank=excluded,term=names(coef(fit)),estimate=unname(coef(fit)),
    observations=nobs(fit),banks=uniqueN(dat$bank_code),quarters=uniqueN(dat$tq),
    unit="log demand balance per 1 percentage point of baseline CASA for regime interactions",
    evidence_status="EXPLORATORY_POINT_ESTIMATES_ONLY_NO_HYPOTHESIS_INFERENCE")
}
results <- list(fit_one(sample),fit_one(sample,controls=FALSE))
for(omitted_code in sort(unique(sample$bank_code)))
  results[[length(results)+1L]] <- fit_one(sample[bank_code!=omitted_code],omitted_code)
results <- rbindlist(results)
fwrite(results,file.path(out,"point_estimates.csv"))
fwrite(sample[,.(bank_code,year,quarter,pre_casa_pct,ln_demand,exp_tight,exp_ease,lag_log_assets,lag_ldr)],
       file.path(out,"estimation_sample.csv"),na="")
sensitivity <- results[excluded_bank!="NONE" & term %in% rhs[1:2],
  .(minimum=min(estimate),maximum=max(estimate),sign_changes=any(estimate<0)&any(estimate>0)),by=term]
fwrite(sensitivity,file.path(out,"leave_one_bank_out_sensitivity.csv"))
plot_data <- results[term %in% rhs[1:2]]
plot_data[, label:=ifelse(excluded_bank!="NONE",paste("Omit",excluded_bank),
    ifelse(specification=="bank_and_quarter_FE","Full pilot: no controls","Full pilot: controls"))]
plot_data[, regime:=ifelse(term=="exp_tight","Tightening interaction","Easing interaction")]
p <- ggplot2::ggplot(plot_data,ggplot2::aes(x=estimate,y=label))+ggplot2::geom_vline(xintercept=0,linetype=2,color="grey60")+
  ggplot2::geom_point(size=2.5,color="#24577a")+ggplot2::facet_wrap(~regime,scales="free_x")+
  ggplot2::labs(x="Log-point coefficient per 1 pp of 2020 CASA",y=NULL,
    title="Exploratory four-bank pilot: sensitivity of point estimates",
    subtitle="64 observations in full fits; 48 after omitting one bank. No confidence intervals or hypothesis tests.")+
  ggplot2::theme_minimal(base_size=11)
ggplot2::ggsave(file.path(out,"point_estimate_sensitivity.png"),p,width=11,height=4.8,dpi=180)
ggplot2::ggsave(file.path(out,"point_estimate_sensitivity.svg"),p,width=11,height=4.8,device=grDevices::svg)
status <- list(input=input,input_md5=unname(tools::md5sum(input)),real_data=TRUE,
  observations=nrow(sample),banks=sort(unique(sample$bank_code)),fits=2L+uniqueN(sample$bank_code),
  standard_errors_or_p_values_published=FALSE,primary_pipeline_gates_unchanged=TRUE,
  H1_executed=FALSE,final_hypothesis_tests=FALSE,
  limitation="Four-bank convenience pilot; associative descriptive fits; selection and concurrent bank-specific shocks unresolved")
write_json(status,file.path(out,"run_status.json"),auto_unbox=TRUE,pretty=TRUE)
capture.output(sessionInfo(),file=file.path(out,"sessionInfo.txt"))
cat("CASA_GENUINE_PILOT_EXPLORATORY_FITS_OK\n",out,"\n")
print(results[term=="exp_tight",.(specification,excluded_bank,estimate,observations,banks)])
print(sensitivity)
