# Matched-scope six-month accounting illustration; not realized category rates.
calculate_six_month_all_deposit_cost <- function(cases) {
 z <- data.table::copy(data.table::as.data.table(cases))
 fields <- c('expense_6m_vnd_mn','customer_deposits_begin_vnd_mn','interbank_deposits_begin_vnd_mn','customer_deposits_end_vnd_mn','interbank_deposits_end_vnd_mn','annualized_6m_all_deposit_cost_pct')
 if(!all(fields %in% names(z)) || anyNA(z[,..fields]) || anyDuplicated(z[,.(bank,period)])) stop('Invalid matched-scope case inputs')
 if(any(!grepl('customer.*credit',z$expense_scope))) stop('Explicit all-deposit scope required')
 z[,endpoint_average_deposits_mn:=(customer_deposits_begin_vnd_mn+interbank_deposits_begin_vnd_mn+customer_deposits_end_vnd_mn+interbank_deposits_end_vnd_mn)/2]
 if(any(z$endpoint_average_deposits_mn<=0)||any(z$expense_6m_vnd_mn<0)) stop('Invalid case amounts')
 z[,recomputed_cost_pct:=200*expense_6m_vnd_mn/endpoint_average_deposits_mn]
 if(any(abs(z$recomputed_cost_pct-z$annualized_6m_all_deposit_cost_pct)>1e-9)) stop('Six-month cost arithmetic mismatch')
 z[,measurement_boundary:='Annualized SIX-MONTH ALL-DEPOSIT accounting cost using endpoint-average stocks; not a quarter customer-only rate or realized category rate']
 z[]
}
