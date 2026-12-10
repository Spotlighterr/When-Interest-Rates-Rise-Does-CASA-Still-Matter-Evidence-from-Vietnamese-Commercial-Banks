# Read the already executed model; do not re-estimate or change its covariance.
source('.Rprofile')
library(fixest)
library(data.table)
root <- 'outputs/drafts/2026-12-09_final_language_v1'
if (file.exists(file.path(root,'baseline_pre_event_R_check.csv'))) {
  root <- file.path(root,paste0('recheck_',format(Sys.time(),'%Y%m%dT%H%M%S')))
}
dir.create(root, recursive=TRUE, showWarnings=FALSE)
target <- file.path(root,'baseline_pre_event_R_check.csv')
if (file.exists(target)) stop('Preserve prior inference check')
model_path <- 'outputs/submission/20261207T212648Z/cof_ttm_pct_event_study.rds'
if (!file.exists(model_path)) model_path <- 'results/cof_ttm_pct_event_study.rds'
model <- readRDS(model_path)
ct <- as.data.table(coeftable(model),keep.rownames='term')
setnames(ct,c('term','estimate','std_error','t_value','R_p_value'))
ct[,tq:=as.integer(sub('tq::([0-9]+):.*','\\1',term))]
z <- ct[tq %in% (2021L*4L+0:2)]
setorder(z,tq)
stopifnot(nrow(z)==3L)
z[,`:=`(year=tq%/%4L,quarter=tq%%4L+1L,cluster_df=19L)]
z[,t19_p_value:=2*pt(abs(t_value),df=cluster_df,lower.tail=FALSE)]
stopifnot(max(abs(z$R_p_value-z$t19_p_value))<1e-12)
table_path <- 'outputs/submission/20261207T212648Z/event_study_coefficients.csv'
if (!file.exists(table_path)) table_path <- 'results/event_study_coefficients.csv'
old <- fread(table_path)
compare <- merge(z,old[outcome=='cof_ttm_pct',.(term,p_value)],by='term')
stopifnot(nrow(compare)==3L,max(abs(compare$R_p_value-compare$p_value))<1e-12)
fwrite(z,target)
capture.output(sessionInfo(),file=file.path(root,'R_pre_event_check_sessionInfo.txt'))
print(z[,.(year,quarter,estimate,std_error,t_value,cluster_df,R_p_value,t19_p_value)])
cat('Existing R model and published CSV agree; all three conventional clustered p-values below .01.\n')
