# Re-render the four article figures from frozen data/results with plain fonts.
# No regressions, bootstrap draws, input corrections or original-file overwrites.
source('.Rprofile')
library(data.table)
out <- 'outputs/drafts/2026-12-09_plain_figures_v1'
if (dir.exists(out)) stop('Preserve prior figure render')
dir.create(out, recursive=TRUE)
baseline <- 'outputs/submission/20261207T212648Z'
trends <- fread(file.path(baseline, 'group_quarter_trends.csv'))
ev <- fread(file.path(baseline, 'event_study_coefficients.csv'))
events <- lapply(c('cof_ttm_pct','log_nonterm'), function(y) ev[outcome==y])
names(events) <- c('cof_ttm_pct','log_nonterm')
changes <- fread(file.path(baseline, 'bank_joint_changes_2021Q4_2023Q2.csv'))
original <- readLines('code/R/08_submission_analysis.R', warn=FALSE)
render_block <- function(start, end, lines=original) {
  first <- grep(start, lines, fixed=TRUE)
  stopifnot(length(first)==1)
  last <- which(seq_along(lines)>first & trimws(lines)==end)[1]
  block <- lines[first:last]
  # Base R defaults to bold titles. Set the font explicitly for all elements.
  block[1] <- paste0(block[1], '; par(font=1, font.main=1, font.lab=1, font.axis=1, font.sub=1)')
  eval(parse(text=block), envir=.GlobalEnv)
}
render_block("png(file.path(out,'group_trends.png')", 'dev.off()')
render_block("png(file.path(out,'event_studies.png')", 'dev.off()')
render_block("png(file.path(out,'joint_cost_quantity_changes.png')", 'dev.off()')
d <- fread('data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv')
s <- d[eligible_main==TRUE & year>=2021L & year<=2024L]
stopifnot(nrow(s)==320L, uniqueN(s$bank)==20L)
event_dt <- fread('outputs/submission/agy_new_fiinpro_20261208/table_new_fiinpro_event_study_coefficients.csv')
bankbase <- unique(s[,.(bank,pre_casa2020_pct)])
thresh <- median(bankbase$pre_casa2020_pct)
s[,casa_group:=ifelse(pre_casa2020_pct>=thresh,'Higher baseline CASA','Lower baseline CASA')]
trends <- s[,.(burden=mean(deposit_expense_assets_burden_pct),cof_ttm=mean(cof_ttm_pct)),by=.(tq,casa_group)]
setorder(trends,tq)
out_dir <- out
quarterly <- readLines('code/R/09_new_fiinpro_quarterly_analysis_20261208.R', warn=FALSE)
render_block('png(file.path(out_dir, "fig_new_fiinpro_event_studies_and_trends.png")', 'dev.off()', quarterly)
writeLines(capture.output(sessionInfo()), file.path(out,'sessionInfo.txt'))
cat('Four plain-font figures rendered from frozen data and existing coefficient tables.\n')
