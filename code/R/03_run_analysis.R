# Real-data audit and guarded FE models. Run from the project root.
source(".Rprofile")
library(data.table)
library(jsonlite)
source("code/R/02_prepare_panel.R")
args <- commandArgs(trailingOnly = TRUE)
input <- if (length(args)) args[1] else "data/processed/pilot_bank_quarter_input_v6.csv"
out <- if (length(args) >= 2) args[2] else "outputs/R_analysis"
bootstrap_reps <- if (length(args) >= 3) as.integer(args[3]) else 9999L
if (is.na(bootstrap_reps) || bootstrap_reps < 199L) stop("Bootstrap requires >=199 draws; use 9999 for research")
dir.create(out, recursive = TRUE, showWarnings = FALSE)
run_id <- format(Sys.time(), "%Y%m%dT%H%M%SZ", tz = "UTC")
out <- file.path(out, run_id)
if (!dir.create(out)) stop("Run directory exists; refusing overwrite")
d <- prepare_casa_panel(fread(input, na.strings = c("", "NA")))
fwrite(d, file.path(out, "transformed_panel.csv"), na = "")
coverage <- d[, .(rows = .N, first_quarter = min(tq), last_quarter = max(tq),
                  missing_internal_quarters = max(tq)-min(tq)+1L-.N,
                  casa_observed = sum(!is.na(casa_pct)), exposure_quarters = pre_casa_n[1],
                  customer_cost_observed = sum(!is.na(customer_deposit_cost_pct)),
                  all_deposit_cost_observed = sum(!is.na(all_deposit_cost_pct))), by = bank_code]
fwrite(coverage, file.path(out, "bank_coverage.csv"))
coverage_fields <- c("casa_pct","total_assets_mn","gross_loans_mn","lag_log_assets","lag_ldr",
                     "interbank_deposits_mn","deposit_expense_q","deposit_expense_annual_mn",
                     "customer_deposit_cost_pct","all_deposit_cost_pct")
variable_coverage <- rbindlist(lapply(coverage_fields,function(v) d[,.(variable=v,
    observed=sum(!is.na(get(v))),missing=sum(is.na(get(v))),
    main_2021_2024_observed=sum(year>=2021 & year<=2024 & !is.na(get(v)))),by=bank_code]))
fwrite(variable_coverage,file.path(out,"variable_coverage.csv"))
fwrite(d[, .(bank_code, year, quarter, casa_pct, demand_deposits_mn,
             deposit_expense_scope, customer_deposit_cost_pct, all_deposit_cost_pct)],
       file.path(out, "descriptive_observations.csv"), na = "")
# Thresholds are inherited operational safeguards, not evidence of identification.
specs <- list(
 H2_demand = list(y="ln_demand", rhs=c("exp_tight","exp_ease","lag_log_assets","lag_ldr"), n=150L,b=12L),
 secondary_casa = list(y="casa_pct",rhs=c("exp_tight","exp_ease","lag_log_assets","lag_ldr"),n=150L,b=12L),
 H1_customer_cost = list(y="customer_deposit_cost_pct",rhs=c("exp_tight","exp_ease","lag_log_assets","lag_ldr"),n=100L,b=10L),
 H1_all_deposit = list(y="all_deposit_cost_pct",rhs=c("exp_tight","exp_ease","lag_log_assets","lag_ldr","lag_interbank_share"),n=100L,b=10L))
d[, `:=`(narrow_tight=as.integer(tq>=2022*4+3 & tq<=2023*4),
         placebo_period=as.integer(tq>=2021*4+2 & tq<=2022*4+1))]
d[, `:=`(exp_narrow=pre_casa_pct*narrow_tight, exp_placebo=pre_casa_pct*placebo_period)]
specs$H2_balanced <- c(specs$H2_demand,list(balanced=TRUE))
specs$H2_yoy <- list(y="yln_demand",rhs=c("exp_tight","exp_ease"),n=100L,b=10L)
specs$secondary_yoy_casa <- list(y="ycasa_pp",rhs=c("exp_tight","exp_ease"),n=100L,b=10L)
specs$H2_exposure2021 <- list(y="ln_demand",rhs=c("alt_exp_tight","alt_exp_ease","lag_log_assets","lag_ldr"),n=100L,b=10L)
specs$H2_narrow_window <- list(y="ln_demand",rhs=c("exp_narrow","exp_ease","lag_log_assets","lag_ldr"),n=100L,b=10L,regimes=c("narrow_tight","easing"))
specs$H2_placebo <- list(y="ln_demand",rhs=c("exp_placebo","lag_log_assets","lag_ldr"),n=100L,b=10L,
                        max_tq=2022*4+1,regimes="placebo_period")
gates <- list()
for (name in names(specs)) {
  s <- specs[[name]]
  sample <- d[year %between% c(2021,2024)]
  if (!is.null(s$max_tq)) sample <- sample[tq<=s$max_tq]
  sample <- sample[complete.cases(sample[, c(s$y,s$rhs), with=FALSE])]
  if (isTRUE(s$balanced)) sample <- sample[,if(.N==16L) .SD,by=bank_code]
  # Singleton banks cannot identify within-bank effects; count only retained rows.
  sample <- sample[, if (.N >= 2L) .SD, by=bank_code]
  banks <- uniqueN(sample$bank_code)
  periods <- uniqueN(sample$tq)
  exposure_field <- if (s$rhs[1]=="alt_exp_tight") "alt_casa2021" else "pre_casa_pct"
  exposure_varies <- banks > 1L && uniqueN(sample[[exposure_field]]) > 1L
  regime_fields <- if (is.null(s$regimes)) c("tightening","easing") else s$regimes
  regimes <- all(vapply(regime_fields,function(field) all(c(0L,1L) %in% sample[[field]]),logical(1)))
  eligible <- nrow(sample)>=s$n && banks>=s$b && periods>=4L && exposure_varies && regimes
  gates[[name]] <- list(model=name, complete_rows=nrow(sample), banks=banks, periods=periods,
                       minimum_rows=s$n,minimum_banks=s$b, exposure_varies=exposure_varies,
                       required_regimes_present=regimes, executed=FALSE,
                       reason=if(eligible) "eligible_pending_rank_check" else "insufficient_comparable_complete_sample")
  if (!eligible) next
  formula <- as.formula(paste(s$y,"~",paste(s$rhs,collapse=" + "),"| bank_code + tq"))
  fit <- fixest::feols(formula, data=sample, vcov=~bank_code, notes=TRUE)
  if (nobs(fit)!=nrow(sample)) stop("Estimator changed counted sample; review singleton coverage: ",name)
  if (!all(s$rhs %in% names(coef(fit)))) stop("Required regressor absorbed/collinear: ",name)
  saveRDS(fit, file.path(out,paste0(name,".rds")))
  table <- as.data.table(fixest::coeftable(fit), keep.rownames="term")
  fwrite(table,file.path(out,paste0(name,"_clustered.csv")))
  # Explicit FE representation for the supported wild-bootstrap lm engine.
  lm_formula <- as.formula(paste(s$y,"~",paste(s$rhs,collapse=" + "),"+ factor(bank_code) + factor(tq)"))
  explicit <- lm(lm_formula, data=as.data.frame(sample))
  test_term <- s$rhs[1]
  if (abs(coef(explicit)[test_term]-coef(fit)[test_term])>1e-8) stop("FE coefficient crosscheck failed")
  set.seed(20261202); dqrng::dqset.seed(20261202)
  boot <- fwildclusterboot::boottest(explicit, clustid="bank_code", param=test_term,
             B=bootstrap_reps, type="webb", impose_null=TRUE)
  saveRDS(boot,file.path(out,paste0(name,"_wildbootstrap.rds")))
  capture.output(print(boot),file=file.path(out,paste0(name,"_wildbootstrap.txt")))
  fwrite(sample[,.(bank_code,year,quarter)],file.path(out,paste0(name,"_sample.csv")))
  gates[[name]]$executed <- TRUE
  gates[[name]]$reason <- "FE_and_wildbootstrap_completed_associational_only"
}
# Event-study diagnostics: 2022Q2 omitted, all quarter exposures interacted with
# fixed 2020 CASA. Joint pre-event test is clustered Wald, not a causal proof.
event_sample <- d[year %between% c(2021,2024)]
event_sample <- event_sample[complete.cases(event_sample[,.(ln_demand,pre_casa_pct,lag_log_assets,lag_ldr)])]
event_sample <- event_sample[,if(.N>=2L) .SD,by=bank_code]
event_grid <- (2021*4):(2024*4+3)
event_eligible <- nrow(event_sample)>=150 && uniqueN(event_sample$bank_code)>=12 &&
                  all(event_grid %in% event_sample$tq) && uniqueN(event_sample$pre_casa_pct)>1
gates$H2_event_study <- list(executed=FALSE,complete_rows=nrow(event_sample),banks=uniqueN(event_sample$bank_code),
                             reason="insufficient_full_event_grid_and_complete_sample")
if (event_eligible) {
  event_terms <- character()
  for (period in setdiff(event_grid,2022*4+1)) {
    prefix <- if(period<2022*4+1) "event_pre_" else "event_post_"
    term <- paste0(prefix,period)
    set(event_sample,j=term,value=event_sample$pre_casa_pct*as.integer(event_sample$tq==period))
    event_terms <- c(event_terms,term)
  }
  event_formula <- as.formula(paste("ln_demand ~",paste(c(event_terms,"lag_log_assets","lag_ldr"),collapse=" + "),"| bank_code + tq"))
  event_fit <- fixest::feols(event_formula,data=event_sample,vcov=~bank_code)
  if (nobs(event_fit)!=nrow(event_sample)) stop("Estimator changed event-study sample")
  if (!all(event_terms %in% names(coef(event_fit)))) stop("Event terms unidentified")
  joint <- fixest::wald(event_fit,keep="^event_pre_",print=FALSE)
  if (!is.finite(joint$p)) stop("Pre-event Wald test failed")
  saveRDS(event_fit,file.path(out,"H2_event_study.rds"))
  fwrite(as.data.table(fixest::coeftable(event_fit),keep.rownames="term"),file.path(out,"H2_event_study_clustered.csv"))
  fwrite(event_sample[,.(bank_code,year,quarter)],file.path(out,"H2_event_study_sample.csv"))
  write_json(joint,file.path(out,"H2_pretrend_joint_clustered_Wald.json"),auto_unbox=TRUE,pretty=TRUE)
  gates$H2_event_study$executed <- TRUE
  gates$H2_event_study$reason <- "clustered_event_study_and_joint_pretrend_Wald_completed; no joint wild-bootstrap test"
}
write_json(list(input=input, input_md5=unname(tools::md5sum(input)), runtime=R.version.string,
                wild_bootstrap_draws=bootstrap_reps,
                bank_quarters=nrow(d), banks=uniqueN(d$bank_code), models=gates,
                decomposition="not_estimated_requires_verified_realized_bucket_rates",
                inference_limit="Observational associations; concurrent SCB, bond-market and depositor-composition confounding remain."),
           file.path(out,"run_status.json"),pretty=TRUE,auto_unbox=TRUE)
capture.output(sessionInfo(),file=file.path(out,"sessionInfo.txt"))
cat("CASA_R_ANALYSIS_AUDIT_COMPLETE\n",out,"\n")
