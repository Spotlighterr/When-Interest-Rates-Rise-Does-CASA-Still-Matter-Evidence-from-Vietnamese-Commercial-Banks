# Available-data submission analysis: observational estimates, explicit proxies.
source('.Rprofile')
library(data.table)
library(fixest)
library(jsonlite)
args <- commandArgs(trailingOnly=TRUE)
if(length(args)<1) stop('Pass frozen analysis_input.csv')
input <- args[1]
reps <- if(length(args)>=2) as.integer(args[2]) else 9999L
if(is.na(reps)||reps<999) stop('At least999 wild bootstrap draws required')
out <- file.path('outputs','submission',format(Sys.time(),'%Y%m%dT%H%M%SZ',tz='UTC'))
if(!dir.create(out,recursive=TRUE)) stop('Preserve earlier run')
d <- fread(input,na.strings=c('','NA'))
stopifnot(!anyDuplicated(d[,.(bank,period)]),nrow(d)==504L)
d[,tq:=year*4L+quarter-1L];setorder(d,bank,tq)
lag_exact <- function(x,k=1L) x[match(paste(d$bank,d$tq-k),paste(d$bank,d$tq))]
d[,log_nonterm:=log(reported_nonterm_deposits_mn)]
d[,`:=`(exposure10=pre_casa2020_pct/10,alt_exposure10=exposure_2021_pct/10,
 tight=as.integer(tq>=2022*4+2 & tq<=2023*4+1),ease=as.integer(tq>=2023*4+2 & tq<=2024*4+3))]
d[,`:=`(exp_tight=exposure10*tight,exp_ease=exposure10*ease,alt_tight=alt_exposure10*tight,alt_ease=alt_exposure10*ease)]
d[,`:=`(lag_log_assets=lag_exact(log(total_assets_mn)),lag_ldr=lag_exact(gross_loans_mn/customer_deposits_mn),
 yoy_log_nonterm=100*(log_nonterm-lag_exact(log_nonterm,4L)),yoy_cof=cof_ttm_pct-lag_exact(cof_ttm_pct,4L),
 yoy_casa=reported_casa_pct-lag_exact(reported_casa_pct,4L),lag_equity_assets=lag_exact(equity_assets_pct))]
s <- d[eligible_main==TRUE & year>=2021 & year<=2024]
stopifnot(nrow(s)==320L,uniqueN(s$bank)==20L,all(is.finite(s$log_nonterm)),all(is.finite(s$cof_ttm_pct)))
fwrite(d,file.path(out,'transformed_panel.csv'),na='')
fwrite(s[,.(rows=.N,first=min(period),last=max(period),baseline_casa_pct=pre_casa2020_pct[1]),by=bank],file.path(out,'sample_by_bank.csv'))
vars <- c('cof_ttm_pct','reported_casa_pct','reported_nonterm_deposits_mn','pre_casa2020_pct')
desc <- rbindlist(lapply(vars,function(v){x=if(v=='pre_casa2020_pct')unique(s[,.(bank,pre_casa2020_pct)])[[v]] else s[[v]];data.table(variable=v,n=sum(!is.na(x)),mean=mean(x,na.rm=TRUE),sd=sd(x,na.rm=TRUE),min=min(x,na.rm=TRUE),median=median(x,na.rm=TRUE),max=max(x,na.rm=TRUE))}))
fwrite(desc,file.path(out,'descriptive_statistics.csv'))
bankbase <- unique(s[,.(bank,pre_casa2020_pct)])
threshold <- median(bankbase$pre_casa2020_pct)
s[,casa_group:=ifelse(pre_casa2020_pct>=threshold,'Higher baseline CASA','Lower baseline CASA')]
regime <- s[,.(banks=uniqueN(bank),n=.N,cof_ttm_pct=mean(cof_ttm_pct),casa_pct=mean(reported_casa_pct),log_nonterm=mean(log_nonterm)),by=.(casa_group,regime=fifelse(tight==1,'Tightening',fifelse(ease==1,'Easing','Pre-tightening')))]
fwrite(regime,file.path(out,'group_regime_means.csv'))
tables <- list();status <- list();boots <- list()
run <- function(name,y,rhs=c('exp_tight','exp_ease'),data=s,bootstrap=FALSE){
 columns <- c(y,rhs,'bank','tq')
 z <- data[complete.cases(data[,..columns])]
 z <- z[,if(.N>=2L).SD,by=bank]
 if(nrow(z)<80 || uniqueN(z$bank)<10) stop('Insufficient sample: ',name)
 f <- as.formula(paste(y,'~',paste(rhs,collapse=' + '),'| bank + tq'))
 fit <- feols(f,data=z,vcov=~bank,notes=TRUE)
 if(!all(rhs %in% names(coef(fit)))) stop('Collinear required term: ',name)
 ct <- as.data.table(coeftable(fit),keep.rownames='term')
 setnames(ct,c('term','estimate','std_error','t_value','p_value'))
 df <- uniqueN(z$bank)-1
 ct[,`:=`(model=name,outcome=y,n=nobs(fit),banks=uniqueN(z$bank),quarters=uniqueN(z$tq),
 ci_low=estimate-qt(.975,df)*std_error,ci_high=estimate+qt(.975,df)*std_error)]
 tables[[name]] <<- ct
 saveRDS(fit,file.path(out,paste0(name,'.rds')))
 fwrite(z[,.(bank,period)],file.path(out,paste0(name,'_sample.csv')))
 # Explicit dummy-variable algebra checks this fit without re-auditing sources.
 lmfit <- lm(as.formula(paste(y,'~',paste(rhs,collapse=' + '),'+ factor(bank) + factor(tq)')),data=as.data.frame(z))
 if(max(abs(coef(lmfit)[rhs]-coef(fit)[rhs]))>1e-8) stop('FE coefficient mismatch: ',name)
 status[[name]] <<- list(n=nobs(fit),banks=uniqueN(z$bank),quarters=uniqueN(z$tq),formula=deparse(f),executed=TRUE)
 if(bootstrap){
   for(term in c('exp_tight','exp_ease')){
     set.seed(20261207);dqrng::dqset.seed(20261207)
     b <- fwildclusterboot::boottest(lmfit,clustid='bank',param=term,B=reps,type='webb',impose_null=TRUE)
     saveRDS(b,file.path(out,paste0(name,'_',term,'_wild.rds')))
     capture.output(print(b),file=file.path(out,paste0(name,'_',term,'_wild.txt')))
     p <- as.numeric(b$p_val)
     if(length(p)!=1||!is.finite(p)) stop('Cannot read wild p-value')
     boots[[paste(name,term)]] <<- data.table(model=name,term=term,p_value=p,draws=reps,weights='Webb six-point',null_imposed=TRUE)
   }
 }
 invisible(fit)
}
run('H1_cof_ttm','cof_ttm_pct',bootstrap=TRUE)
run('H2_reported_nonterm','log_nonterm',bootstrap=TRUE)
run('CASA_share','reported_casa_pct',bootstrap=TRUE)
for(y in c('cof_ttm_pct','log_nonterm','reported_casa_pct')){
 run(paste0(y,'_controls'),y,c('exp_tight','exp_ease','lag_log_assets','lag_ldr'))
 run(paste0(y,'_equity_control'),y,c('exp_tight','exp_ease','lag_equity_assets'))
 run(paste0(y,'_exposure2021'),y,c('alt_tight','alt_ease'))
 run(paste0(y,'_definition_sensitive_excluded'),y,data=s[!bank %in% c('ACB','HDB','EIB')])
}
run('H2_yoy','yoy_log_nonterm');run('H1_yoy','yoy_cof');run('CASA_yoy','yoy_casa')
pre <- s[tq<2022*4+2];pre[,exp_placebo:=exposure10*as.integer(tq>=2021*4+3)]
run('H1_placebo','cof_ttm_pct','exp_placebo',pre)
run('H2_placebo','log_nonterm','exp_placebo',pre)
# Omit-one-bank sensitivity, retaining only actual observations.
for(bank_out in unique(s$bank)){
 run(paste0('LOO_cost_',bank_out),'cof_ttm_pct',data=s[bank!=bank_out])
 run(paste0('LOO_nonterm_',bank_out),'log_nonterm',data=s[bank!=bank_out])
}
events <- list();pretests <- list()
for(y in c('cof_ttm_pct','log_nonterm')){
 f <- feols(as.formula(paste(y,'~ i(tq, exposure10, ref=',2022*4+1,') | bank + tq')),data=s,vcov=~bank)
 ct <- as.data.table(coeftable(f),keep.rownames='term');setnames(ct,c('term','estimate','std_error','t_value','p_value'))
 ct[,`:=`(outcome=y,tq=as.integer(sub('tq::([0-9]+):.*','\\1',term)))]
 ct[,`:=`(year=tq%/%4,quarter=tq%%4+1L,ci_low=estimate-qt(.975,19)*std_error,ci_high=estimate+qt(.975,19)*std_error)]
 events[[y]] <- ct
 keep <- paste0('tq::(',paste((2021*4):(2022*4),collapse='|'),'):')
 w <- fixest::wald(f,keep=keep,print=FALSE)
 pretests[[y]] <- data.table(outcome=y,statistic=unname(w$stat),p_value=unname(w$p),df1=unname(w$df1),df2=unname(w$df2),method='Bank-clustered joint Wald; reference2022Q2; pre2021Q1-2022Q1')
 saveRDS(f,file.path(out,paste0(y,'_event_study.rds')))
}
coeff <- rbindlist(tables);fwrite(coeff,file.path(out,'model_coefficients.csv'))
fwrite(rbindlist(boots),file.path(out,'wild_bootstrap_pvalues.csv'))
fwrite(rbindlist(events),file.path(out,'event_study_coefficients.csv'))
fwrite(rbindlist(pretests),file.path(out,'pretrend_tests.csv'))
trends <- s[,.(cof_ttm_pct=mean(cof_ttm_pct),reported_casa_pct=mean(reported_casa_pct),log_nonterm=mean(log_nonterm)),by=.(tq,casa_group)]
fwrite(trends,file.path(out,'group_quarter_trends.csv'))
png(file.path(out,'group_trends.png'),width=1800,height=1500,res=160)
par(mfrow=c(3,1),mar=c(3,5,2,1))
for(y in c('cof_ttm_pct','reported_casa_pct','log_nonterm')){
 groups <- unique(trends$casa_group);rng <- range(trends[[y]])
 plot(range(trends$tq),rng,type='n',xlab='',ylab=switch(y,cof_ttm_pct='Funding cost TTM (%)',reported_casa_pct='Reported CASA (%)',log_nonterm='Log reported non-term deposits'),xaxt='n')
 abline(v=c(2022*4+2,2023*4+2),lty=3,col='gray')
 for(i in seq_along(groups)){z=trends[casa_group==groups[i]];lines(z$tq,z[[y]],col=c('#17365D','#B45F06')[i],lwd=2)}
 axis(1,at=seq(2021*4,2024*4,4),labels=2021:2024)
 if(y=='cof_ttm_pct')legend('topleft',groups,col=c('#17365D','#B45F06'),lty=1,bty='n',cex=.8)
}
dev.off()
png(file.path(out,'event_studies.png'),width=1800,height=1100,res=160)
par(mfrow=c(2,1),mar=c(3,5,2,1))
for(y in names(events)){
 z=events[[y]];setorder(z,tq)
 plot(z$tq,z$estimate,ylim=range(c(z$ci_low,z$ci_high)),pch=19,xaxt='n',xlab='',ylab=if(y=='cof_ttm_pct')'COF TTM difference (pp)' else 'Log non-term difference',main=paste('Per 10 pp baseline CASA:',if(y=='cof_ttm_pct')'Funding cost TTM' else 'Reported non-term balances'))
 arrows(z$tq,z$ci_low,z$tq,z$ci_high,angle=90,code=3,length=.035,col='gray40');abline(h=0,lty=2);abline(v=2022*4+2,lty=3)
 axis(1,at=seq(2021*4,2024*4,4),labels=2021:2024)
}
dev.off()
start <- s[year==2021 & quarter==4,.(bank,start_cof=cof_ttm_pct,start_nonterm=reported_nonterm_deposits_mn,start_casa=reported_casa_pct,pre_casa2020_pct)]
end <- s[year==2023 & quarter==2,.(bank,end_cof=cof_ttm_pct,end_nonterm=reported_nonterm_deposits_mn,end_casa=reported_casa_pct)]
changes <- merge(start,end,by='bank')
changes[,`:=`(change_cof_pp=end_cof-start_cof,nonterm_growth_pct=100*(end_nonterm/start_nonterm-1),change_casa_pp=end_casa-start_casa)]
fwrite(changes,file.path(out,'bank_joint_changes_2021Q4_2023Q2.csv'))
joint_correlation <- cor(changes$change_cof_pp,changes$nonterm_growth_pct)
write_json(list(n=nrow(changes),pearson_cost_change_vs_nonterm_growth=joint_correlation,interpretation='Descriptive20-bank association; timing, TTM and composition prevent causal interpretation'),file.path(out,'joint_change_description.json'),pretty=TRUE,auto_unbox=TRUE)
png(file.path(out,'joint_cost_quantity_changes.png'),width=1600,height=1100,res=160)
plot(changes$nonterm_growth_pct,changes$change_cof_pp,pch=19,col='#17365D',xlab='Reported non-term balance growth, 2021Q4 to 2023Q2 (%)',ylab='COF TTM change (percentage points)',main='Joint quantity and funding-cost changes: descriptive comparison')
text(changes$nonterm_growth_pct,changes$change_cof_pp,labels=changes$bank,pos=3,cex=.65)
abline(h=0,v=0,lty=3,col='gray60')
dev.off()
capture.output(sessionInfo(),file=file.path(out,'sessionInfo.txt'))
supplement_path <- file.path(dirname(input),'STB_six_month_all_deposit_cost_20261207_v1.csv')
if(file.exists(supplement_path)){
 source('code/10_supplementary_all_deposit_cost.R')
 cost_cases <- calculate_six_month_all_deposit_cost(fread(supplement_path))
 fwrite(cost_cases,file.path(out,'STB_matched_scope_six_month_cost.csv'))
}
manifest <- list(output=out,input=input,input_md5=unname(tools::md5sum(input)),observations=nrow(s),banks=uniqueN(s$bank),balanced_main=all(s[,.N,by=bank]$N==16),
 models=status,bootstrap_draws=reps,interpretation='Associational; reported operational proxies; no customer-only quarterly cost or identified composition/repricing',created_at_utc=format(Sys.time(),tz='UTC'))
write_json(manifest,file.path(out,'run_manifest.json'),pretty=TRUE,auto_unbox=TRUE)
cat(toJSON(list(output=out,main_observations=nrow(s),banks=uniqueN(s$bank),models=length(status),bootstrap_draws=reps),pretty=TRUE,auto_unbox=TRUE),'\n')
