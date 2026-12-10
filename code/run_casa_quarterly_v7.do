version 17.0
clear all
set more off
set seed 20261202
capture mkdir "output"
capture log close
log using "output/casa_v7_run.log", text replace

* CASA Phase 2 analysis template v7.0.
* Static review only: this version has NOT been executed in Stata.
* See docs/STATA_V7_REVIEW_2026-12-02.md for changes and pending runtime checks.
* Input files:
*   bank_quarter_input.csv  - one row per bank-quarter, consolidated statements only
*   market_rates.csv        - one row per calendar quarter (optional)
*
* Critical safeguards:
*   1. deposit_expense_scope must be customer_only, all_deposits, or unknown.
*   2. "unknown" expense scope is never treated as customer-deposit expense.
*   3. all_deposits cost uses customer deposits + deposits from other CIs as denominator.
*   4. mix decomposition runs ONLY with quarterly realized average rates for demand
*      and all non-demand customer deposits. Rate ranges/caps are not treated as averages.
*   5. the annual audit CSV is NOT a quarterly panel.

capture noisily import delimited "bank_quarter_input.csv", varnames(1) clear stringcols(_all)
if _rc {
    di as error "bank_quarter_input.csv not found. No estimation performed."
    log close
    exit 601
}
quietly count
if r(N)==0 {
    di as error "Input file has headers but no bank-quarter observations. No estimation performed."
    log close
    exit 2000
}

* Required numeric fields. Blank optional fields remain missing.
foreach v in year quarter demand_deposits_mn customer_deposits_mn interbank_deposits_mn ///
    margin_deposits_mn special_deposits_mn total_assets_mn gross_loans_mn ///
    state_owned_flag corporate_deposit_share deposit_expense_quarter_mn ///
    deposit_expense_ytd_mn demand_rate_avg_pct other_customer_rate_avg_pct {
    confirm variable `v'
    capture confirm numeric variable `v'
    if _rc destring `v', replace ignore(",")
}

foreach field in bank report_scope deposit_expense_scope expense_period_basis rate_measure_type {
    confirm string variable `field'
}
assert inlist(expense_period_basis,"quarter","ytd","annual") if !missing(expense_period_basis)
assert quarter==4 if expense_period_basis=="annual"
assert !missing(bank,year,quarter,report_scope)
assert inrange(quarter,1,4)
assert inrange(year,2019,2026)
assert inlist(report_scope,"consolidated","separate")
assert inlist(deposit_expense_scope,"customer_only","all_deposits","unknown") ///
    if !missing(deposit_expense_scope)
assert inlist(rate_measure_type,"quarterly_realized_avg","annual_realized_avg", ///
    "range","ceiling","unknown") if !missing(rate_measure_type)

keep if report_scope=="consolidated"
quietly count
if r(N)==0 {
    di as error "No consolidated observations in the input file."
    log close
    exit 2000
}

isid bank year quarter, sort
encode bank, gen(bank_id)
gen int tq=yq(year,quarter)
format tq %tq
xtset bank_id tq

* Optional market-rate file: separate from bank data; one row per quarter.
capture confirm file "market_rates.csv"
if !_rc {
    preserve
    import delimited "market_rates.csv", varnames(1) clear stringcols(_all)
    foreach v in year quarter refi_rate_pct rediscount_rate_pct interbank_rate_avg_pct {
        confirm variable `v'
        capture confirm numeric variable `v'
        if _rc destring `v', replace ignore(",")
    }
    assert !missing(year,quarter)
    assert inrange(quarter,1,4)
    gen int tq=yq(year,quarter)
    isid tq
    keep tq refi_rate_pct rediscount_rate_pct interbank_rate_avg_pct
    tempfile marketquarter
    save `marketquarter', replace
    restore
    merge m:1 tq using `marketquarter', nogen keep(master match)
}
else {
    gen double refi_rate_pct=.
    gen double rediscount_rate_pct=.
    gen double interbank_rate_avg_pct=.
    di as text "market_rates.csv not found; interest-rate pass-through models will be skipped."
}
xtset bank_id tq

capture which boottest
local have_boottest = (_rc==0)
if !`have_boottest' di as text "boottest not installed. Install with: ssc install boottest"

* ---------- Deposit composition ----------
assert demand_deposits_mn>=0 if !missing(demand_deposits_mn)
assert customer_deposits_mn>0 if !missing(customer_deposits_mn)
assert demand_deposits_mn<=customer_deposits_mn if !missing(demand_deposits_mn,customer_deposits_mn)
assert interbank_deposits_mn>=0 if !missing(interbank_deposits_mn)

gen double casa_pct=100*demand_deposits_mn/customer_deposits_mn if customer_deposits_mn>0
gen double other_customer_deposits_mn=customer_deposits_mn-demand_deposits_mn ///
    if !missing(customer_deposits_mn,demand_deposits_mn)
gen double casa_plus_margin_pct=100*(demand_deposits_mn+margin_deposits_mn)/customer_deposits_mn ///
    if customer_deposits_mn>0 & !missing(demand_deposits_mn,margin_deposits_mn)
gen double ln_demand=ln(demand_deposits_mn) if demand_deposits_mn>0
gen double dcasa_pp=casa_pct-L.casa_pct
gen double dln_demand=100*(ln_demand-L.ln_demand)
gen double ycasa_pp=casa_pct-L4.casa_pct
gen double yln_demand=100*(ln_demand-L4.ln_demand)

* ---------- Reconstruct quarterly deposit-interest expense ----------
* Prefer a disclosed 3-month flow. Otherwise difference cumulative YTD within same year.
* Never difference across a missing quarter.
gen double deposit_expense_q=deposit_expense_quarter_mn
bys bank_id year (quarter): replace deposit_expense_q=deposit_expense_ytd_mn ///
    if missing(deposit_expense_q) & quarter==1 & !missing(deposit_expense_ytd_mn)
bys bank_id year (quarter): replace deposit_expense_q=deposit_expense_ytd_mn-deposit_expense_ytd_mn[_n-1] ///
    if missing(deposit_expense_q) & quarter>1 & _n>1 & quarter[_n-1]==quarter-1 ///
    & !missing(deposit_expense_ytd_mn,deposit_expense_ytd_mn[_n-1]) ///
    & deposit_expense_scope==deposit_expense_scope[_n-1]
* Negative flows are an audit failure, not silently discarded observations.
gen byte negative_expense_flag=deposit_expense_q<0 if !missing(deposit_expense_q)
assert negative_expense_flag!=1

* Use matching balance-sheet denominators for the declared expense scope.
gen double avg_customer_deposits=(customer_deposits_mn+L.customer_deposits_mn)/2 ///
    if !missing(customer_deposits_mn,L.customer_deposits_mn)
gen double total_deposit_liabilities=customer_deposits_mn+interbank_deposits_mn ///
    if !missing(customer_deposits_mn,interbank_deposits_mn)
gen double avg_total_deposit_liabilities=(total_deposit_liabilities+L.total_deposit_liabilities)/2 ///
    if !missing(total_deposit_liabilities,L.total_deposit_liabilities)

* Customer-only cost: estimate ONLY when the source explicitly identifies customer deposits.
gen double customer_deposit_cost_pct=400*deposit_expense_q/avg_customer_deposits ///
    if deposit_expense_scope=="customer_only" & avg_customer_deposits>0
* All-deposit cost: estimate separately, only when source scope is all deposits and
* the denominator includes customer deposits plus deposits from other CIs.
gen double all_deposit_cost_pct=400*deposit_expense_q/avg_total_deposit_liabilities ///
    if deposit_expense_scope=="all_deposits" & avg_total_deposit_liabilities>0

gen double d_customer_cost=customer_deposit_cost_pct-L.customer_deposit_cost_pct
gen double d_all_deposit_cost=all_deposit_cost_pct-L.all_deposit_cost_pct

* ---------- Controls and pre-shock exposure ----------
gen double log_assets=ln(total_assets_mn) if total_assets_mn>0
gen double lag_log_assets=L.log_assets
gen double ldr=gross_loans_mn/customer_deposits_mn if customer_deposits_mn>0
gen double lag_ldr=L.ldr
gen double interbank_share=interbank_deposits_mn/(customer_deposits_mn+interbank_deposits_mn) ///
    if !missing(interbank_deposits_mn,customer_deposits_mn) ///
    & customer_deposits_mn+interbank_deposits_mn>0
gen double lag_interbank_share=L.interbank_share
gen double lag_corporate_share=L.corporate_deposit_share

* Exposure = mean CASA over 2020Q1-2020Q4; at least 3 reported quarters.
gen double casa2020=casa_pct if year==2020
bys bank_id: egen double pre_casa_pct=mean(casa2020)
bys bank_id: egen byte pre_casa_n=count(casa2020)
replace pre_casa_pct=. if pre_casa_n<3

* Alternative exposure for sensitivity only.
gen double casa2021=casa_pct if year==2021
bys bank_id: egen double alt_casa2021=mean(casa2021)
bys bank_id: egen byte alt_casa_n=count(casa2021)
replace alt_casa2021=. if alt_casa_n<3

* Baseline ownership and corporate-deposit share are measured in 2020 only.
bys bank_id: egen double pre_state=mean(cond(year==2020,state_owned_flag,.))
bys bank_id: egen double pre_corp_share=mean(cond(year==2020,corporate_deposit_share,.))

gen byte tightening=inrange(tq,yq(2022,3),yq(2023,2))
gen byte easing=inrange(tq,yq(2023,3),yq(2024,4))
gen double exp_tight=pre_casa_pct*tightening
gen double exp_ease=pre_casa_pct*easing
gen double state_tight=pre_state*tightening
gen double corp_tight=pre_corp_share*tightening
gen double alt_exp_tight=alt_casa2021*tightening
gen double alt_exp_ease=alt_casa2021*easing
gen byte narrow_tight=inrange(tq,yq(2022,4),yq(2023,1))
gen double exp_narrow=pre_casa_pct*narrow_tight

* Coverage outputs before estimation.
export delimited using "output/transformed_bank_quarters_v7.csv", replace
preserve
collapse (count) n_casa=casa_pct n_demand=ln_demand n_customer_cost=customer_deposit_cost_pct ///
    n_all_deposit_cost=all_deposit_cost_pct n_yoy=ycasa_pp (max) exposure_quarters=pre_casa_n, by(bank)
export delimited using "output/coverage_by_bank_v7.csv", replace
restore
preserve
contract deposit_expense_scope
export delimited using "output/expense_scope_coverage_v7.csv", replace
restore

quietly count if !missing(casa_pct,ln_demand,pre_casa_pct) & inrange(tq,yq(2021,1),yq(2024,4))
local N = r(N)
egen byte banktag=tag(bank_id) if !missing(casa_pct,ln_demand,pre_casa_pct) ///
    & inrange(tq,yq(2021,1),yq(2024,4))
quietly count if banktag==1
local B = r(N)
di as result "Usable bank-quarters: `N'; usable banks: `B'"
if (`N'<150 | `B'<12) {
    di as error "Coverage below the pre-set threshold (150 observations / 12 banks). Audit only; no inferential models."
    log close
    exit 0
}

* ---------- Main panel models ----------
preserve
keep if inrange(tq,yq(2021,1),yq(2024,4))

* H2 (primary quantity test): positive beta means high-CASA banks have a smaller
* decline / stronger growth in demand-deposit balances during tightening.
xtreg ln_demand exp_tight exp_ease lag_log_assets lag_ldr i.tq, fe vce(cluster bank_id)
estimates store H2_demand
if `have_boottest' {
    capture noisily boottest exp_tight, cluster(bank_id) reps(9999) seed(20261202) weighttype(webb)
    if _rc di as error "Wild bootstrap failed for H2; inspect log and report clustered inference cautiously."
}

* CASA share is a secondary composition outcome, not a direct measure of withdrawals.
xtreg casa_pct exp_tight exp_ease lag_log_assets lag_ldr i.tq, fe vce(cluster bank_id)
estimates store secondary_casa

* H1: customer-deposit cost only if expense scope is explicitly customer_only.
quietly count if !missing(customer_deposit_cost_pct,exp_tight,exp_ease,lag_log_assets,lag_ldr)
local Nc = r(N)
egen byte customer_cost_banktag=tag(bank_id) if !missing(customer_deposit_cost_pct,exp_tight)
quietly count if customer_cost_banktag==1
local Bc = r(N)
if (`Nc'>=100 & `Bc'>=10) {
    xtreg customer_deposit_cost_pct exp_tight exp_ease lag_log_assets lag_ldr i.tq, fe vce(cluster bank_id)
    estimates store H1_customer_cost
    if `have_boottest' {
        capture noisily boottest exp_tight, cluster(bank_id) reps(9999) seed(20261202) weighttype(webb)
    }
}
else di as error "H1 customer-cost model skipped: insufficient observations with confirmed customer_only expense scope."

* Separate fallback: all-deposit cost is NOT pooled with customer-only cost.
quietly count if !missing(all_deposit_cost_pct,exp_tight,exp_ease,lag_log_assets,lag_ldr)
local Na = r(N)
egen byte all_cost_banktag=tag(bank_id) if !missing(all_deposit_cost_pct,exp_tight)
quietly count if all_cost_banktag==1
local Ba = r(N)
if (`Na'>=100 & `Ba'>=10) {
    xtreg all_deposit_cost_pct exp_tight exp_ease lag_log_assets lag_ldr lag_interbank_share i.tq, ///
        fe vce(cluster bank_id)
    estimates store H1_all_deposit_fallback
    if `have_boottest' {
        capture noisily boottest exp_tight, cluster(bank_id) reps(9999) seed(20261202) weighttype(webb)
    }
}
else di as text "All-deposit fallback skipped: insufficient observations with verified all_deposits scope and denominator."

* Optional heterogeneity by pre-shock state ownership and corporate deposit share.
quietly count if !missing(ln_demand,exp_tight,exp_ease,state_tight)
if r(N)>=100 {
    xtreg ln_demand exp_tight exp_ease state_tight lag_log_assets lag_ldr i.tq, ///
        fe vce(cluster bank_id)
    estimates store H2_state_heterogeneity
}
quietly count if !missing(ln_demand,exp_tight,exp_ease,corp_tight)
if r(N)>=100 {
    xtreg ln_demand exp_tight exp_ease corp_tight lag_log_assets lag_ldr i.tq, ///
        fe vce(cluster bank_id)
    estimates store H2_corporate_heterogeneity
}

* Balanced-panel robustness: exactly 16 quarters from 2021Q1 through 2024Q4.
gen byte complete_for_balanced=!missing(ln_demand,pre_casa_pct,lag_log_assets,lag_ldr,exp_tight,exp_ease)
bys bank_id: egen int usable_quarters=total(complete_for_balanced)
gen byte balanced_model=(usable_quarters==16)
quietly count if balanced_model
if r(N)>=100 {
    xtreg ln_demand exp_tight exp_ease lag_log_assets lag_ldr i.tq if balanced_model, ///
        fe vce(cluster bank_id)
    estimates store H2_balanced
}

* Same-quarter year-on-year outcomes reduce common seasonal effects.
quietly count if !missing(yln_demand,exp_tight,exp_ease)
if r(N)>=100 {
    xtreg yln_demand exp_tight exp_ease i.tq, fe vce(cluster bank_id)
    estimates store H2_yoy_demand
}
quietly count if !missing(ycasa_pp,exp_tight,exp_ease)
if r(N)>=100 {
    xtreg ycasa_pp exp_tight exp_ease i.tq, fe vce(cluster bank_id)
    estimates store secondary_yoy_casa
}

* Exposure robustness: 2021 CASA instead of 2020.
quietly count if !missing(ln_demand,alt_exp_tight,alt_exp_ease)
if r(N)>=100 {
    xtreg ln_demand alt_exp_tight alt_exp_ease lag_log_assets lag_ldr i.tq, ///
        fe vce(cluster bank_id)
    estimates store H2_exposure2021
}
estimates table H2_demand secondary_casa, b(%9.3f) se stats(N)
restore

* ---------- Event study: levels, relative to 2022Q2 ----------
* Coefficients are differences in the exposure gradient relative to 2022Q2.
* Joint pre-trend test uses 2021Q1-2022Q1 coefficients.
preserve
keep if inrange(tq,yq(2021,1),yq(2024,4))
local q0 = yq(2021,1)
local q1 = yq(2024,4)
local ref = yq(2022,2)
local terms ""
local preterms ""
forvalues q=`q0'/`q1' {
    if `q'!=`ref' {
        gen double xp_`q'=pre_casa_pct*(tq==`q')
        local terms "`terms' xp_`q'"
        if `q'<`ref' local preterms "`preterms' xp_`q'"
    }
}
foreach outcome in ln_demand casa_pct customer_deposit_cost_pct all_deposit_cost_pct {
    quietly count if !missing(`outcome',pre_casa_pct,lag_log_assets,lag_ldr)
    local no = r(N)
    egen byte event_banktag=tag(bank_id) if !missing(`outcome',pre_casa_pct)
    quietly count if event_banktag==1
    local nb = r(N)
    drop event_banktag
    if (`no'>=100 & `nb'>=10) {
        xtreg `outcome' `terms' lag_log_assets lag_ldr i.tq, fe vce(cluster bank_id)
        local stored_name "ev_demand"
        if "`outcome'"=="casa_pct" local stored_name "ev_casa"
        if "`outcome'"=="customer_deposit_cost_pct" local stored_name "ev_customer_cost"
        if "`outcome'"=="all_deposit_cost_pct" local stored_name "ev_all_cost"
        estimates store `stored_name'
        capture noisily test `preterms'
        if !_rc di as result "Joint pre-trend test for `outcome' completed; see log."
        tempfile event_data event_sample
        postfile pf int qtr double beta se using `event_data', replace
        forvalues q=`q0'/`q1' {
            if `q'==`ref' post pf (`q') (0) (0)
            else {
                capture noisily lincom xp_`q'
                if !_rc post pf (`q') (r(estimate)) (r(se))
                else post pf (`q') (.) (.)
            }
        }
        postclose pf
        save `event_sample', replace
        use `event_data', clear
        format qtr %tq
        gen double lower=beta-1.96*se
        gen double upper=beta+1.96*se
        export delimited using "output/event_`outcome'_v7.csv", replace
        twoway (rcap upper lower qtr) (connected beta qtr), ///
            yline(0) xline(`ref') legend(off) ///
            xtitle("Quarter") ytitle("Exposure gradient relative to 2022Q2")
        graph export "output/event_`outcome'_v7.png", replace
        use `event_sample', clear
        xtset bank_id tq
    }
    else di as text "Event study skipped for `outcome': insufficient coverage."
}
restore

* ---------- Placebo: false tightening window before the actual rate hikes ----------
preserve
keep if inrange(tq,yq(2021,1),yq(2022,2))
gen byte placebo_post=inrange(tq,yq(2021,4),yq(2022,2))
gen double placebo_int=pre_casa_pct*placebo_post
quietly count if !missing(ln_demand,pre_casa_pct)
if r(N)>=60 {
    xtreg ln_demand placebo_int i.tq, fe vce(cluster bank_id)
    estimates store placebo_demand
    if `have_boottest' {
        capture noisily boottest placebo_int, cluster(bank_id) reps(9999) seed(20261202) weighttype(webb)
    }
}
restore

* ---------- Price-quantity endpoint comparison: descriptive, not causal mediation ----------
preserve
keep if inlist(tq,yq(2021,4),yq(2023,2))
bys bank_id: egen byte endpoint_count=count(tq)
keep if endpoint_count==2
quietly count
if r(N)>0 {
keep bank_id bank tq casa_pct demand_deposits_mn customer_deposit_cost_pct all_deposit_cost_pct
reshape wide casa_pct demand_deposits_mn customer_deposit_cost_pct all_deposit_cost_pct, ///
    i(bank_id bank) j(tq)
local t0 = yq(2021,4)
local t1 = yq(2023,2)
gen double d_casa_pp=casa_pct`t1'-casa_pct`t0'
gen double demand_growth_pct=100*(demand_deposits_mn`t1'/demand_deposits_mn`t0'-1) ///
    if demand_deposits_mn`t0'>0
gen double d_customer_cost_pp=customer_deposit_cost_pct`t1'-customer_deposit_cost_pct`t0'
gen double d_all_cost_pp=all_deposit_cost_pct`t1'-all_deposit_cost_pct`t0'
export delimited using "output/price_quantity_link_v7.csv", replace
quietly count if !missing(demand_growth_pct,d_customer_cost_pp)
if r(N)>=8 {
    twoway scatter d_customer_cost_pp demand_growth_pct, ///
        xtitle("Demand-deposit balance growth (%), 2021Q4-2023Q2") ///
        ytitle("Customer-deposit cost change (pp)")
    graph export "output/price_quantity_customer_cost_v7.png", replace
}
}
else di as text "Price-quantity comparison skipped: no banks with both endpoints."
restore

* ---------- Shapley decomposition: only if actual quarterly realized component rates exist ----------
* Two components: demand deposits and all other customer deposits.
* Do not use rate ceilings, rate ranges, or year-end quoted rates as realized averages.
preserve
keep if inlist(tq,yq(2021,4),yq(2023,2)) ///
    & rate_measure_type=="quarterly_realized_avg" ///
    & !missing(demand_rate_avg_pct,other_customer_rate_avg_pct,customer_deposit_cost_pct)
bys bank_id: egen byte endpoint_count=count(tq)
keep if endpoint_count==2
quietly count
if r(N)>0 {
gen double demand_share=demand_deposits_mn/customer_deposits_mn if customer_deposits_mn>0
keep bank_id bank tq demand_share demand_rate_avg_pct other_customer_rate_avg_pct customer_deposit_cost_pct
reshape wide demand_share demand_rate_avg_pct other_customer_rate_avg_pct customer_deposit_cost_pct, ///
    i(bank_id bank) j(tq)
local t0 = yq(2021,4)
local t1 = yq(2023,2)
gen double composition_effect_pp=(demand_share`t1'-demand_share`t0') * ///
    ((demand_rate_avg_pct`t0'+demand_rate_avg_pct`t1')/2 - ///
     (other_customer_rate_avg_pct`t0'+other_customer_rate_avg_pct`t1')/2)
gen double repricing_effect_pp=((demand_share`t0'+demand_share`t1')/2) * ///
    (demand_rate_avg_pct`t1'-demand_rate_avg_pct`t0') + ///
    (1-(demand_share`t0'+demand_share`t1')/2) * ///
    (other_customer_rate_avg_pct`t1'-other_customer_rate_avg_pct`t0')
gen double observed_cost_change_pp=customer_deposit_cost_pct`t1'-customer_deposit_cost_pct`t0'
gen double decomposition_residual_pp=observed_cost_change_pp-composition_effect_pp-repricing_effect_pp
export delimited using "output/deposit_cost_shapley_decomposition_v7.csv", replace
quietly count
}
else di as text "No complete quarterly realized-rate pairs; Shapley decomposition not estimated."
restore

* ---------- Optional continuous pass-through model ----------
gen double d_interbank_rate=interbank_rate_avg_pct-L.interbank_rate_avg_pct
gen double exp_rate0=pre_casa_pct*d_interbank_rate
gen double exp_rate1=pre_casa_pct*L.d_interbank_rate
quietly count if !missing(d_customer_cost,exp_rate0,exp_rate1)
if r(N)>=100 {
    xtreg d_customer_cost exp_rate0 exp_rate1 i.tq, fe vce(cluster bank_id)
    estimates store customer_cost_pass_through
}
else di as text "Customer-cost pass-through model skipped: confirmed customer-only expense coverage insufficient."

di as result "v7 run completed. Check output coverage, expense scope, model sample sizes and log before interpreting."
di as error "This code does not establish causality; it does not repair missing or ambiguous accounting disclosures."
log close
