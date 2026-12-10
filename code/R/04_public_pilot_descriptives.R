# Checked public-source pilot descriptions; no causal or population inference.
source(".Rprofile")
library(data.table)
library(ggplot2)
source("code/R/02_prepare_panel.R")
args <- commandArgs(trailingOnly=TRUE)
input <- if(length(args)) args[1] else "data/processed/pilot_bank_quarter_input_v6.csv"
out <- if(length(args)>=2L) args[2] else "outputs/public_pilot_figures_v2"
d <- prepare_casa_panel(fread(input,na.strings=c("","NA")))
bank_count <- uniqueN(d$bank_code)
dir.create(out,showWarnings=FALSE)
event <- d[year==2022 & quarter %in% c(2,3)]
stopifnot(nrow(event)==2L*bank_count,uniqueN(event$bank_code)==bank_count)
event[, demand_index_q2 := 100*demand_deposits_mn/demand_deposits_mn[quarter==2],by=bank_code]
summary <- event[,.(pre_casa_2020_pct=pre_casa_pct[1],
  q2_demand_mn=demand_deposits_mn[quarter==2],q3_demand_mn=demand_deposits_mn[quarter==3],
  q2_casa_pct=casa_pct[quarter==2],q3_casa_pct=casa_pct[quarter==3],
  casa_change_pp=casa_pct[quarter==3]-casa_pct[quarter==2],
  demand_change_pct=100*(demand_deposits_mn[quarter==3]/demand_deposits_mn[quarter==2]-1)),by=bank_code]
fwrite(summary,file.path(out,"bank_Q2_Q3_2022_descriptive.csv"))
save_plot <- function(plot,name) {
  plot <- plot + labs(caption=paste(strwrap(plot$labels$caption,width=90),collapse="\n"))
  ggsave(file.path(out,paste0(name,".png")),plot=plot,width=9.5,height=5.5,dpi=180)
  ggsave(file.path(out,paste0(name,".svg")),plot=plot,width=9.5,height=5.5,device=grDevices::svg)
}
caption <- sprintf("%d-bank public-source pilot; consolidated statements. Narrow demand-account definition; not a causal estimate.",bank_count)
p <- ggplot(event,aes(x=quarter,y=casa_pct,colour=bank_code,group=bank_code))+
  geom_line(linewidth=0.8)+geom_point(size=2.5)+scale_x_continuous(breaks=2:3,labels=c("2022Q2","2022Q3"))+
  labs(title="Narrow CASA in the event-period feasibility pilot",x=NULL,y="Demand / customer deposits (%)",colour="Bank",caption=caption)+theme_minimal(base_size=12)
save_plot(p,"CASA_Q2_Q3_2022")
p <- ggplot(event,aes(x=quarter,y=demand_index_q2,colour=bank_code,group=bank_code))+
  geom_hline(yintercept=100,colour="grey70",linetype="dashed")+geom_line(linewidth=0.8)+geom_point(size=2.5)+
  scale_x_continuous(breaks=2:3,labels=c("2022Q2","2022Q3"))+
  labs(title="Demand-deposit balances in the feasibility pilot",x=NULL,y="Index: 2022Q2 = 100",colour="Bank",caption=caption)+theme_minimal(base_size=12)
save_plot(p,"demand_balances_index_Q2_Q3_2022")
tcb <- d[bank_code=="TCB"]
stopifnot(nrow(tcb)==20L,all(diff(tcb$tq)==1L))
tcb[, date:=as.Date(sprintf("%d-%02d-01",year,3L*quarter-2L))]
p <- ggplot(tcb,aes(date,casa_pct))+geom_line(colour="#16324f",linewidth=0.8)+geom_point(colour="#16324f",size=1.8)+
  labs(title="TCB narrow CASA: verified public-source observations",x=NULL,y="Demand / customer deposits (%)",
       caption="20 reported quarters, 2020-2024. One bank; not a sector estimate. See line-level source register.")+theme_minimal(base_size=12)
save_plot(p,"TCB_CASA_2020_2024")
fwrite(tcb[,.(bank_code,year,quarter,casa_pct,demand_deposits_mn,customer_deposits_mn)],file.path(out,"TCB_CASA_2020_2024.csv"))
stopifnot(nrow(d)==20L*bank_count,all(d[,.(n=.N,continuous=all(diff(tq)==1L)),by=bank_code]$n==20L))
stopifnot(all(d[,.(continuous=all(diff(tq)==1L)),by=bank_code]$continuous))
d[, date:=as.Date(sprintf("%d-%02d-01",year,3L*quarter-2L))]
p <- ggplot(d,aes(date,casa_pct,colour=bank_code,group=bank_code))+
  geom_line(linewidth=0.8)+geom_point(size=1.4)+
  labs(title=sprintf("Narrow CASA: %d public-source bank series",bank_count),x=NULL,y="Demand / customer deposits (%)",colour="Bank",
       caption=sprintf("%d reported bank-quarters, 2020-2024. ACB separately labelled nonterm savings excluded. Selected pilot, not a sector estimate.",nrow(d)))+theme_minimal(base_size=12)
save_plot(p,"bank_CASA_2020_2024")
fwrite(d[,.(bank_code,year,quarter,casa_pct,demand_deposits_mn,customer_deposits_mn)],file.path(out,"bank_CASA_2020_2024.csv"))
expense <- d[year>=2021 & year<=2024]
stopifnot(nrow(expense)==16L*bank_count,all(!is.na(expense$deposit_expense_q)),
          all(is.na(expense$customer_deposit_cost_pct)),all(is.na(expense$all_deposit_cost_pct)))
p <- ggplot(expense,aes(date,deposit_expense_q/1e6,colour=bank_code,group=bank_code))+
  geom_line(linewidth=0.8)+geom_point(size=1.4)+
  labs(title="Reported deposit-interest expense by quarter",x=NULL,y="VND trillion",colour="Bank",
       caption="Counterparty scope unresolved. Q4 = annual total minus 9M YTD. Amounts are not funding-cost rates.")+theme_minimal(base_size=12)
save_plot(p,"reported_deposit_expense_2021_2024")
fwrite(expense[,.(bank_code,year,quarter,deposit_expense_q,deposit_expense_annual_mn,
                  deposit_expense_scope,expense_flow_origin)],file.path(out,"reported_deposit_expense_2021_2024.csv"))
jsonlite::write_json(list(input=input,input_md5=unname(tools::md5sum(input)),banks=bank_count,
  total_bank_quarters=nrow(d),tcb_quarters=nrow(tcb),event_bank_quarters=nrow(event),inferential_models=FALSE,
  expense_quarters=nrow(expense),date_axis="First day of observation quarter, not report publication date"),
  file.path(out,"figure_metadata.json"),auto_unbox=TRUE,pretty=TRUE)
cat("CASA_PUBLIC_PILOT_DESCRIPTIVES_OK\n")
