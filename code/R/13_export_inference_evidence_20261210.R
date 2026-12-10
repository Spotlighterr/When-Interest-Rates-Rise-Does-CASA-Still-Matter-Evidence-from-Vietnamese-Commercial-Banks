# Export the stored fitest covariance and inferential settings, without fitting.
source('.Rprofile')
library(fixest)
library(data.table)
library(jsonlite)
args <- commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==1L)
out <- args[1]
if (file.exists(file.path(out,'VERIFY_THREE_PVALUES.csv'))) stop('Preserve evidence')
dir.create(out,recursive=TRUE,showWarnings=FALSE)
mp <- 'outputs/submission/20261207T212648Z/cof_ttm_pct_event_study.rds'
if (!file.exists(mp)) mp <- 'results/cof_ttm_pct_event_study.rds'
cp <- 'outputs/submission/20261207T212648Z/event_study_coefficients.csv'
if (!file.exists(cp)) cp <- 'results/event_study_coefficients.csv'
fit <- readRDS(mp)
tab <- as.data.table(coeftable(fit),keep.rownames='term')
setnames(tab,c('term','estimate','std_error','t_value','R_p_value'))
tab[,tq:=as.integer(sub('tq::([0-9]+):.*','\\1',term))]
tab <- tab[tq %in% (2021L*4L+0:2)]
setorder(tab,tq)
stopifnot(nrow(tab)==3L)
stored_vcov <- fit$cov.scaled
inference_attributes <- attributes(stored_vcov)
cat('SAVED MODEL:',mp,'\nPUBLISHED COEFFICIENT CSV:',cp,'\n')
cat('FIXEST VERSION:',as.character(packageVersion('fixest')),'\n')
cat('STORED COVARIANCE ATTRIBUTES:\n')
print(inference_attributes)
df <- inference_attributes$df.t
stopifnot(length(df)==1L,is.finite(df),df==19)
tab[,`:=`(year=tq%/%4L,quarter=tq%%4L+1L,cluster_df=as.integer(df))]
tab[,t_distribution_p_value:=2*pt(abs(estimate/std_error),df=cluster_df,lower.tail=FALSE)]
published <- fread(cp)[outcome=='cof_ttm_pct',.(term,p_value)]
tab <- merge(tab,published,by='term',sort=TRUE)
setnames(tab,'p_value','published_CSV_p_value')
stopifnot(nrow(tab)==3L,max(abs(tab$R_p_value-tab$t_distribution_p_value))<1e-12,
          max(abs(tab$R_p_value-tab$published_CSV_p_value))<1e-12)
fwrite(tab,file.path(out,'VERIFY_THREE_PVALUES.csv'))
portable_attributes <- inference_attributes[setdiff(names(inference_attributes),c('dim','dimnames'))]
portable_attributes$ssc <- unclass(portable_attributes$ssc)
write_json(list(model=mp,published_coefficients=cp,fixest_version=as.character(packageVersion('fixest')),
                covariance_type=inference_attributes$vcov_type,cluster_df=df,
                covariance_attributes=portable_attributes,
                coefficients_reestimated=FALSE,covariance_replaced=FALSE),
           file.path(out,'inference_settings.json'),pretty=TRUE,auto_unbox=TRUE)
cat('\nVERIFIED PRE-EVENT COEFFICIENTS AND P-VALUES:\n')
print(tab[,.(year,quarter,estimate,std_error,t_value,cluster_df,R_p_value,t_distribution_p_value,published_CSV_p_value)])
cat('\nPASS: saved-model p-values = original CSV p-values = two-sided t(19) calculations.\n')
cat('This is conventional bank-clustered inference, not wild-bootstrap inference.\n')
capture.output(sessionInfo(),file=file.path(out,'R_sessionInfo.txt'))
