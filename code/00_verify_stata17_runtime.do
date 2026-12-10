version 17.0
clear all
set more off

* Runtime smoke test only. No regression, generated bank rows or license output.
display "Observed Stata runtime version: " c(stata_version)
if floor(c(stata_version)) != 17 {
    display as error "This replication targets the actual Stata 17 runtime."
    exit 9
}
scalar casa_smoke_check = 5757423 - 3553426
if scalar(casa_smoke_check) != 2203997 {
    display as error "Reported-flow arithmetic smoke test failed."
    exit 459
}
display "CASA_STATA17_RUNTIME_OK"
exit, clear
