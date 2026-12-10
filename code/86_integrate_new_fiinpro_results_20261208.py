"""Create the source-checked quarterly manuscript integration and full input dictionary."""
from pathlib import Path
import csv
import hashlib
import json
import math
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DIRECTORY='outputs/submission/agy_new_fiinpro_20261208'
OUT=ROOT/DIRECTORY
FROZEN='data/processed/vendor/submission_20261207T165601055181Z'
INPUT='data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv'
SCRIPT='code/R/09_new_fiinpro_quarterly_analysis_20261208.R'

def read(path):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def save_csv(path,rows):
    target=ROOT/path
    if target.exists():
        assert read(path)==[{k:str(v) for k,v in row.items()} for row in rows],f'Preserve changed output: {path}'
        return
    with target.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    verification=json.loads((OUT/'independent_verification.json').read_text(encoding='utf-8'))
    assert verification['checks_passed'] and verification['input_sha256']==hashlib.sha256((ROOT/INPUT).read_bytes()).hexdigest()
    execution=json.loads((OUT/'r_new_fiinpro_exit.json').read_text(encoding='utf-8-sig'))
    assert execution['exit_code']==0 and execution['input_panel']==INPUT
    coef={(r['model'],r['term']):r for r in read(DIRECTORY+'/table_new_fiinpro_main_and_robustness.csv')}
    wild={(r['model'],r['term']):float(r['p_value']) for r in read(DIRECTORY+'/table_new_fiinpro_wild_bootstrap_9999.csv')}
    def b(model,term='exp_tight'):return float(coef[model,term]['estimate'])
    def p(model,term='exp_tight'):return wild[model,term]
    models=[('Log expense; deposit-base control','NEW_log_exp_alldep'),
            ('Log expense; customer-base control','NEW_log_exp_custdep'),
            ('Expense/assets burden (pp)','NEW_exp_assets_burden'),
            ('Log expense; omit 8 bank-years','NEW_log_exp_alldep_no_8exc'),
            ('Burden; omit 8 bank-years','NEW_exp_assets_burden_no_8exc')]
    table_rows=[]
    for label,model in models:
        values=[label]
        for term in ['exp_tight','exp_ease']:
            r=coef[model,term];values.extend([f"{float(r['estimate']):.3f} ({float(r['std_error']):.3f})",f'{p(model,term):.3f}'])
        values.append(coef[model,'exp_tight']['n']);table_rows.append(values)

    original_dictionary={r['variable']:r for r in read(FROZEN+'/complete_data_dictionary.csv')}
    d=pd.read_csv(ROOT/INPUT)
    dictionary=[]
    direct={
      'IS26_total_interest_expense_raw_signed_mn':('Total interest and similar expense, original signed presentation','Signed VND million; expenses are negative'),
      'BS_interbank_deposits_fiinpro_mn':('Reported BS176 deposits from other credit institutions; excludes the borrowing subline','VND million'),
      'BS178_customer_deposits_fiinpro_mn':('Reported BS178 total customer deposits','VND million'),
      'NB121_demand_deposits':('Reported NB121 non-term customer deposit line; non-term savings coverage is not uniformly verified','VND million'),
      'NB122_term_deposits':('Reported NB122 term deposit component','VND million'),
      'NB123_savings_deposits':('Reported NB123 total savings component; not exclusively non-term savings; provider zeros do not establish absence','VND million'),
      'NB124_margin_deposits':('Reported NB124 margin deposits (11.4 Tien gui ky quy); corrects the preliminary intake alias','VND million'),
      'NB125_special_purpose_deposits':('Reported NB125 special-purpose deposits (11.5); corrects the preliminary intake alias','VND million'),
      'NB151_deposit_interest_expense':('Reported NB151 quarter-only deposit-interest expense; counterparty scope unresolved except documented STB case','VND million'),
      'NB152_borrowing_interest_expense':('Reported NB152 borrowing-interest expense; retained separately','VND million'),
      'NB153_issued_paper_interest_expense':('Reported NB153 issued-paper interest expense; negative quarter values can reflect inconsistent cumulative classifications','VND million'),
    }
    derived={
      'IS26_total_interest_expense_abs_mn':('-1 times original signed IS26; original sign is retained separately','VND million'),
      'tq':('Calendar quarter index: year*4+quarter-1','integer'),
      'lag_total_assets_mn':('Immediately preceding calendar-quarter total assets, within the same bank','VND million'),
      'lag_BS178_customer_deposits_fiinpro_mn':('Immediately preceding quarter of newly exported BS178, within bank','VND million'),
      'lag_BS_interbank_deposits_fiinpro_mn':('Immediately preceding quarter of newly exported BS176, within bank','VND million'),
      'all_deposits_fiinpro_mn':('New BS178 plus new BS176; a deposit-volume covariate, not proof of expense matching','VND million'),
      'lag_all_deposits_fiinpro_mn':('Sum of immediately preceding quarter customer and interbank deposit stocks','VND million'),
      'avg_total_assets_mn':('Arithmetic mean of current and immediately preceding quarter total assets','VND million; endpoint approximation'),
      'avg_customer_deposits_mn':('Arithmetic mean of current and preceding quarter newly exported BS178','VND million; endpoint approximation'),
      'avg_all_deposits_mn':('Arithmetic mean of current and preceding quarter new BS178+BS176','VND million; endpoint approximation'),
      'nb151_deposit_expense_mn':('Analysis alias of newly exported NB151; separate from frozen legacy manual expense field','VND million'),
      'log_deposit_expense':('Natural logarithm of strictly positive NB151 in VND million','natural log'),
      'log_avg_all_deposits':('Natural logarithm of strictly positive average customer+interbank deposits; volume control','natural log'),
      'log_avg_customer_deposits':('Natural logarithm of strictly positive average customer deposits; alternative volume control','natural log'),
      'deposit_expense_assets_burden_pct':('400*NB151/average total assets; annualized accounting burden, NOT a deposit rate','annualized percentage points of assets'),
      'expense_scope_status':('Conservative bank-level documentary screen; does not establish customer-only expense','category; see 20-bank scope audit'),
      'stb_verified_all_deposit_rate_pct':('400*NB151/average(customer+interbank deposits), STB2020-2024 only; scope supported by H1/FY notes and reconciliation; not a customer-only or realized category rate','annualized accounting percentage; endpoint approximation'),
      'reported_line_casa_pct':('100*new NB121/new BS178; reported-line share, not uniformly savings-inclusive CASA','percentage points'),
      'alt_reported_line_casa2020_pct':('Within-bank mean reported-line CASA across observed 2020 quarters; all20 included banks have four quarters','percentage points'),
      'nb151_exception_bank_year':('1 for eight bank-years where sum of quarterly NB151 differs from FY by more than2 VND million','0/1 indicator; arithmetic flag, not proof of cause'),
      'shb_nb153_reclass_flag':('1 for SHB2021-2023, whose reported expense components show a classification inconsistency','0/1 indicator; reported values retained'),
    }
    for column in d.columns:
        if column in original_dictionary:
            row=dict(original_dictionary[column]);row['source_and_transform']+='; preserved frozen comparator/helper field'
        else:
            spec=(direct if column in direct else derived)[column]
            row=dict(variable=column,definition=spec[0],unit=spec[1],
                     source_and_transform=('File7 original cells in fiinpro_new_intake_20261208_v1.csv; VND/1000000; normalized aliases corrected' if column in direct else 'Explicit arithmetic in build_new_fiinpro_panel_20261208.py; no imputation'),
                     missing_value_rule='Missing stays missing; reported zeros retained with definition caveats; logs require positive inputs; rate restricted to supported STB periods')
        dictionary.append(row)
    assert len(dictionary)==56
    save_csv(DIRECTORY+'/data_dictionary_all_56_fields.csv',dictionary)
    mainrows=d[d.year.between(2021,2024)]
    coverage=[]
    for column in d.columns:
        x=mainrows[column];n=pd.to_numeric(x,errors='coerce')
        coverage.append(dict(variable=column,main_rows=len(x),observed=int(x.notna().sum()),missing=int(x.isna().sum()),numeric_zero=int(n.eq(0).sum())))
    save_csv(DIRECTORY+'/coverage_all_56_fields.csv',coverage)

    front=json.loads((ROOT/'docs/paper_sections_20261207_front.json').read_text(encoding='utf-8'))
    back=json.loads((ROOT/'docs/paper_sections_20261207_results_v2.json').read_text(encoding='utf-8'))
    old_intro=front[0]['paragraphs'][4]
    old_conclusion=next(s for s in back if s['heading'].startswith('8.'))['paragraphs'][1]
    abstract=(
      'This study examines whether Vietnamese commercial banks with higher pre-tightening CASA retained a funding-cost advantage and non-term deposits during the2022 rate increases. '
      'A balanced panel covers20 banks and320 quarterly observations during2021-2024, with fixed2020 exposure. '
      'Bank and quarter fixed-effects models combine a broad provider TTM funding-cost proxy, newly collected quarterly deposit-interest expenses, and reported non-term balances. '
      'For ten-percentage-point greater initial CASA, tightening interactions are+0.088 percentage points for TTM cost and+0.025 log points for balances, with wild-cluster bootstrap p-values of0.318 and0.424. '
      f'Quarterly expense conditional on average customer and interbank deposits has a positive interaction of+{b("NEW_log_exp_alldep"):.3f} log points(p={p("NEW_log_exp_alldep"):.3f}). '
      f'An expense-to-assets measure instead gives{b("NEW_exp_assets_burden"):.3f} annualized percentage points(p={p("NEW_exp_assets_burden"):.3f}), but loses statistical significance after reconciliation exclusions and fails pre-event diagnostics. '
      'Inference therefore depends on the accounting measure; quarterly amounts and asset-normalized burden are not customer-only deposit rates. '
      'Higher-CASA banks retain lower average funding-cost levels, but the evidence does not establish robust protection against cost increases or stronger balance retention. '
      'Differential pretrends and concurrent banking shocks prevent causal interpretation. Unresolved expense scopes and unobserved realized category rates leave composition versus repricing unidentified.'
    )
    # Keep ordinary word spacing in the generated abstract before the DOCX stage.
    for a,z in [('the2022','the 2022'),('covers20','covers 20'),('and320','and 320'),('during2021','during 2021'),('fixed2020','fixed 2020'),('are+','are +'),('of0.','of 0.'),('of+','of +'),('points(p','points (p'),('gives-','gives -')]:abstract=abstract.replace(a,z)
    results=[
      f"The additional quarterly data permit a test without the four-quarter overlap of the provider COF measure. Per ten-percentage-point higher baseline CASA, log reported deposit-interest expense conditional on average customer plus interbank deposits has a tightening interaction of+{b('NEW_log_exp_alldep'):.4f}, or approximately{100*math.expm1(b('NEW_log_exp_alldep')):.2f}%, with wild-bootstrap p={p('NEW_log_exp_alldep'):.4f}. The easing interaction is+{b('NEW_log_exp_alldep','exp_ease'):.4f}, with p={p('NEW_log_exp_alldep','exp_ease'):.4f}. Using customer deposits alone as the volume control also yields a positive tightening interaction(+{b('NEW_log_exp_custdep'):.4f}, p={p('NEW_log_exp_custdep'):.4f}). These are conditional expense associations; a volume control does not convert a generic expense numerator into a customer-only rate.",
      f"The asset-normalized burden gives a different result: its tightening interaction is{b('NEW_exp_assets_burden'):.4f} annualized percentage points, with wild p={p('NEW_exp_assets_burden'):.4f}. This negative estimate is not robust to excluding the eight flagged bank-years: it becomes{b('NEW_exp_assets_burden_no_8exc'):.4f}, with p={p('NEW_exp_assets_burden_no_8exc'):.4f}. In that same288-row sample, volume-controlled log expense remains positive(+{b('NEW_log_exp_alldep_no_8exc'):.4f}, p={p('NEW_log_exp_alldep_no_8exc'):.4f}). The two outcomes measure expense changes relative to different bank-scale quantities; their signs cannot be treated as interchangeable estimates of a deposit price.",
      'Pre-event diagnostics further constrain interpretation. The quarterly log-expense joint pretrend test has p=0.0267, although its pre-period placebo has p=0.6442. The burden measure has a joint pretrend p below0.001 and a placebo p of0.0164. Appendix C plots these patterns. The quarterly evidence adds information about timing and measurement sensitivity, but does not isolate a monetary-policy effect or identify within-category repricing.'
    ]
    section_paragraphs={
      '1.':['Quarterly deposit-interest expense data extend the cost analysis. Conditional expense amounts and expense-to-assets burden produce different signs, and the negative burden result is sensitive to reconciliation exclusions and pre-event diagnostics. This extension makes the distinction between cheaper funding levels and resilience to tightening more explicit.'],
      '3.':['A second export obtained on8 December2026 supplies positive quarterly deposit-interest expense(NB151) for all320 main observations and five customer-deposit components. Two files contain an identical expense sheet, which is used once. All6,600 selected workbook cells retain file hashes and sheet/cell coordinates. Four-quarter expense totals agree with annual values within2 VND million in72 of80 bank-years; eight cases are flagged rather than adjusted to force agreement. Component offsets suggest reporting or classification differences, but the arithmetic does not establish each discrepancy\'s precise cause. Source notes support an all-deposit accounting match for STB; rate fields for the other nineteen banks remain missing.'],
      '4.':['The quarterly extension estimates log reported deposit-interest expense with log endpoint-average customer plus interbank deposits as a volume control; customer deposits alone provide an alternative control. A separate accounting-burden outcome equals400 times quarterly NB151 divided by endpoint-average total assets. The factor400 annualizes a quarterly ratio in percent. Neither outcome is labelled a customer-only deposit rate. Contemporaneous volume controls condition on funding quantities that may respond to the same shocks, so coefficients remain conditional associations. The documented COF methodology covers broader interest-bearing liabilities and uses annual or four-quarter totals(FiinGroup, n.d.).'],
      '6.':['The new quarterly analysis also uses alternative2021 exposure, a fixed2020 reported-line NB121/BS178 exposure, balance-sheet controls, exclusions of definition-sensitive banks and flagged bank-years, and twenty leave-one-bank-out runs per outcome. Log-expense tightening coefficients remain positive across the leave-one-out fits(0.0260-0.0792). The negative burden estimate loses conventional significance with balance-sheet controls(p=0.1561) and wild-bootstrap significance after reconciliation exclusions. Complete results are retained alongside the main tables.'],
      '7.':['The quarterly results qualify the TTM comparison through measurement sensitivity. Lower expenditure relative to assets is not the same as a smaller increase in a matched deposit rate: the funding-to-asset ratio and liability mix also enter the comparison. Positive conditional expense changes and fragile negative burden changes therefore do not jointly identify a repricing advantage. Observed component balances improve transparency, while the289 reported zero savings-component cells are not treated as proof that non-term savings are absent.']
    }
    paragraph_replacements={
      old_intro:'The cost evidence has two layers: a provider-calculated TTM funding-cost comparator and newly collected quarterly reported deposit-interest expense. The quarterly extension conditions expense amounts on funding volumes and also examines an expense-to-assets burden. These measures do not establish realized customer-only deposit rates. The main quantity outcome remains the provider-reported non-term customer-deposit balance, which does not uniformly reproduce all non-term deposits including separately disclosed non-term savings. Definitions and source limits are retained throughout the analysis; the additional data expand the empirical evidence without supplying the missing realized category rates.',
      old_conclusion:'H1\'s predicted negative interaction is not supported by the baseline TTM comparator, while H2\'s positive quantity estimate remains inconclusive. New quarterly expense measures give different signs, and their pretrend and reconciliation sensitivities prevent a robust funding-protection conclusion. The negative expense-to-assets estimate cannot be equated with customer-only repricing. Secondary CASA-share results describe composition changes, but cannot identify the price contribution of those changes. Customer-only expense scopes, harmonized category balances and realized deposit rates remain necessary for the stronger mechanism test.'
    }
    manifest=json.loads((OUT/'artifact_manifest.json').read_text(encoding='utf-8'))
    files=manifest['new_code']+manifest['new_raw_extracts_immutable']+[
      'data/processed/fiinpro_new_quarterly_wide_20261208_v1.csv',INPUT,FROZEN+'/analysis_input.csv',
      'data/processed/STB_half_year_all_deposit_cost_2020_2024_20261208_v1.csv',
      'data/processed/STB_annual_all_deposit_cost_2020_2024_20261208_v1.csv',
      DIRECTORY+'/r_new_fiinpro_exit.json','qa/verify_new_fiinpro_submission.py']
    note={
      'directory':DIRECTORY,'execution_evidence':DIRECTORY+'/r_new_fiinpro_exit.json',
      'abstract':abstract,'section_paragraphs':section_paragraphs,'paragraph_replacements':paragraph_replacements,
      'results_section':dict(heading='5.6. Quarterly deposit-interest expenses and accounting burden',paragraphs=results),
      'table':dict(caption='Table S2. Quarterly reported expense and asset-normalized burden',headers=['Outcome/specification','Tightening beta(SE)','Wild p','Easing beta(SE)','Wild p','N'],rows=table_rows,
                  note='All specifications have20 bank clusters. Exposure is per10 percentage points of fixed2020 reported CASA. Log-expense specifications control for log average customer+interbank deposits or customer deposits alone. Burden is annualized expense/average assets, in percentage points. Parentheses give bank-clustered SEs; wild p-values use9,999 null-imposed Webb draws. Omitting eight flagged bank-years leaves288 observations. None is a customer-only deposit rate.'),
      'appendix_audit_paragraph':'The new quarterly export and raw-cell audit are supplied separately from the original partial manual collection. The active normalized input is fiinpro_new_quarterly_analysis_panel_20261208_v2.csv; v1 is superseded. Preliminary aliases for NB124 and NB125 were corrected to margin and special-purpose deposits without changing the original cells. NB123 is total savings and is not added wholesale to CASA. Annual/quarter differences and their component offsets are preserved as flags; explanatory categories are arithmetic patterns, not proof of a particular audited accrual adjustment. VCB\'s2022Q2/Q3 expense taxonomy remains unresolved for rate construction. STB\'s scope-supported quarterly accounting approximations use a customer+interbank deposit base and remain separate from customer-only or realized category rates.',
      'ai_disclosure':'Antigravity CLI using Gemini4 Neon(Medium) performed the new Excel intake, documentary scope screen, quarterly panel construction and R execution with9,999 bootstrap draws. Codex integrated the results and independently checked6,600 original workbook cells, corrected normalized field semantics, and checked six model coefficients using dummy-variable OLS. Frozen inputs, original exports, runtime logs and source-coordinate audits are included.',
      'provider_reference':'FiinGroup. (2026). FiinPro-X Data Explorer corporate exports obtained5 and8 December2026: reported deposit balances and components, interest expenses, CASA and average financial cost(TTM),2019-2024. Licensed data supplied by the researcher; original workbook cells and hashes retained in the replication materials.',
      'references':['FiinGroup. (n.d.). Banking ratios: F5.73 Average Cost of Financing. FiinPro-X User Guide. https://docs.fiinpro.com/english/methodology/calculating-financial-ratios-for-fiinpro-x/banking-ratios'],
      'replication_paragraph':'For the new quarterly analysis, run Rscript code/R/09_new_fiinpro_quarterly_analysis_20261208.R9999 from the package root, with a space before9999. The active normalized v2 input is under data/processed/. The script reproduces quarterly model tables, bootstrap results, event-study diagnostics and the STB case. Their supplied reference copies and actual execution evidence are under supplementary/agy_new_fiinpro_20261208/. The workbook contains separate quarterly-panel, coefficients, bootstrap, scope and reconciliation sheets.',
      'appendix_figure':dict(path=DIRECTORY+'/fig_new_fiinpro_event_studies_and_trends.png',caption='Figure4. Quarterly expense-burden trends and event-study diagnostics. Panels A-B compare fixed high/low2020 CASA groups. Panels C-D show interactions per10 percentage points of exposure relative to2022Q2, with95% bank-clustered intervals. Expense/assets is an annualized accounting burden; log expense controls for average customer+interbank deposits. Differential pretrends prevent causal interpretation.'),
      'r_script':SCRIPT,'package_files':sorted(set(files)),
      'replication_outputs':['table_new_fiinpro_main_and_robustness.csv','table_new_fiinpro_wild_bootstrap_9999.csv','table_new_fiinpro_pretrend_tests.csv','table_new_fiinpro_event_study_coefficients.csv','table_new_fiinpro_loo_by_bank.csv','table_new_fiinpro_loo_summary.csv','table_stb_verified_quarterly_all_deposit_rate_2021_2024.csv'],
      'excel_tables':[dict(sheet=name,path=DIRECTORY+'/'+filename) for name,filename in [
        ('Quarterly_estimates','table_new_fiinpro_main_and_robustness.csv'),('Quarterly_wild','table_new_fiinpro_wild_bootstrap_9999.csv'),
        ('Expense_scope','audit_20bank_expense_scope_and_savings.csv'),('Quarter_year_checks','audit_nb151_qsum_vs_fy.csv'),
        ('Quarterly_dictionary','data_dictionary_all_56_fields.csv'),('Quarterly_coverage','coverage_all_56_fields.csv')]]+[
            dict(sheet='Quarterly_panel',path=INPUT)],
      'package_readme':'New FiinPro quarter-only NB151 contains320 positive main-sample observations. For replication run: Rscript code/R/09_new_fiinpro_quarterly_analysis_20261208.R9999 (separate the script path and9999 with a space). Active data: data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv. This supersedes the preliminary panel v1, which is retained only in the working project. The analysis uses quarterly expense amounts with volume controls and an expense/average-assets burden. Scope-supported accounting rates are restricted to STB2020-2024; other banks\' rate fields stay missing. Eight quarter-sum/FY discrepancies are flagged, not redistributed; component-offset labels do not prove definitive bank-specific causes. New source extraction can be rerun from the supplied original workbooks; documentary PDF searches require the original indexed PDF archive. No source search is necessary to replicate the supplied R estimates.'
    }
    # Restore plain prose spacing without modifying paths or numerical fields.
    replacements=[('on8 ','on 8 '),('December2026','December 2026'),('all320','all 320'),('All6,600','All 6,600'),('within2 ','within 2 '),('in72 ','in 72 '),('of80 ','of 80 '),('equals400','equals 400'),('factor400','factor 400'),('totals(FiinGroup','totals (FiinGroup'),('alternative2021','alternative 2021'),('fixed2020','fixed 2020'),('fits(','fits ('),('controls(p','controls (p'),('the289','the 289'),('of+','of +'),('approximately6','approximately 6'),('same288','same 288'),('interaction(+','interaction (+'),('is-','is -'),('becomes-','becomes -'),('positive(+','positive (+'),('below0','below 0'),('of0','of 0'),('Gemini4','Gemini 4'),('Neon(Medium)','Neon (Medium)'),('with9,999','with 9,999'),('checked6,600','checked 6,600'),('obtained5','obtained 5'),('and8 ','and 8 '),('Figure4.','Figure 4.'),('high/low2020','high/low 2020'),('per10','per 10'),('to2022','to 2022'),('with95%','with 95%'),('have20','have 20'),('leaves288','leaves 288'),('contains320','contains 320'),('STB2020','STB 2020'),("VCB's2022","VCB's 2022")]
    def clean(value):
        if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
        if isinstance(value,list):return [clean(v) for v in value]
        if isinstance(value,str):
            for before,after in replacements:value=value.replace(before,after)
        return value
    note=clean(note)
    # Keep executable commands and paths literal, with normal argument spacing.
    note['replication_paragraph']=note['replication_paragraph'].replace('.R9999','.R 9999').replace(', with a space before9999','')
    note['package_readme']=note['package_readme'].replace('.R9999','.R 9999').replace(' (separate the script path and9999 with a space)','')
    note['replication_paragraph']='For the quarterly extension, run: Rscript code/R/09_new_fiinpro_quarterly_analysis_20261208.R 9999. Use the supplied normalized v2 data in data/processed/. Reference results, source-cell audits and actual runtime logs are in supplementary/agy_new_fiinpro_20261208/.'
    target=ROOT/'docs/quarterly_fiinpro_integration_20261208_v2.json'
    with target.open('x',encoding='utf-8') as f:json.dump(note,f,ensure_ascii=False,indent=2)
    print(json.dumps(dict(integration=target.relative_to(ROOT).as_posix(),new_fields_documented=len(dictionary),abstract_words=len(note['abstract'].split()),source_input=INPUT),indent=2))

if __name__=='__main__':main()
