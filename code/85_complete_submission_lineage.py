"""Complete field-level documentation and exact original-provider cell links."""
from pathlib import Path
import csv,json,math
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    if p.exists():return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    run=max(ROOT.glob('outputs/submission/*/run_manifest.json'),key=lambda p:p.stat().st_mtime).parent
    manifest=json.loads((run/'run_manifest.json').read_text(encoding='utf-8'))
    folder=(ROOT/manifest['input']).parent;rows=read(folder/'analysis_input.csv')
    audit=read(ROOT/'outputs/vendor_intake/20261207T081524074007Z/original_cell_audit.csv')
    mapping={'reported_nonterm_deposits_mn':('reported_nonterm_deposits_mn','(14)',1),'reported_casa_pct':('vendor_casa_ratio','(19)',100),'cof_ttm_pct':('vendor_cof_ttm_ratio','(20)',100),'equity_assets_pct':('vendor_equity_assets_ratio','(19)',100)}
    indexed={(r['bank'],r['period'],r['variable'],tag):r for r in audit for tag in ['(14)','(19)','(20)'] if tag in r['file']}
    lineage=[]
    for row in rows:
        if row['eligible_main']!='True' or not 2020<=int(row['year'])<=2024:continue
        for field,(var,tag,multiplier) in mapping.items():
            if row[field]=='':continue
            src=indexed[row['bank'],row['period'],var,tag]
            expected=float(src['normalized_value'])*multiplier
            assert math.isclose(expected,float(row[field]),rel_tol=1e-12,abs_tol=1e-6),(row['bank'],row['period'],field)
            lineage.append(dict(bank=row['bank'],period=row['period'],analysis_field=field,analysis_value=row[field],
                source_file=src['file'],source_sha256=src['file_sha256'],sheet=src['sheet'],excel_cell=src['excel_cell'],
                original_value=src['raw_value'],original_unit=src['raw_unit'],original_scope=src['scope'],original_period_header=src['header'],
                normalization=src['transformation']+('; multiply stored fraction by100 for percentage points' if multiplier==100 else ''),
                role='baseline/YoY helper' if row['year']=='2020' else 'main-window observed input'))
    assert len(lineage)==1600
    write(folder/'analysis_cell_lineage.csv',lineage)
    known={
      'bank':('Bank ticker identifier','text','Researcher-approved commercial-bank sample; BVB=BVBank'),
      'year':('Calendar year','integer','Original export period header'),
      'quarter':('Calendar quarter1–4','integer','Original export period header'),
      'period':('Calendar year-quarter YYYYQq','text','Year andquarter identifier'),
      'reported_nonterm_deposits_mn':('Provider NB121 reported non-term customer-deposit line','VND million','Workbook14; original VND divided by1e6; uniformly broad savings coverage not established'),
      'reported_casa_pct':('Provider reported CASA ratio','percentage points','Workbook19 stored fraction multiplied by100; suspect zeros quarantined'),
      'cof_ttm_pct':('Provider RT0287 average financial/funding-cost proxy TTM','percentage points','Workbook20 stored fraction multiplied by100; not customer-only quarterly rate'),
      'equity_assets_pct':('Provider equity/assets ratio','percentage points','Workbook19 stored fraction multiplied by100'),
      'pre_casa2020_pct':('Mean observed2020 reported CASA, at least3 valid quarters','percentage points','Arithmetic mean of direct source ratio cells; no imputation'),
      'exposure_2021_pct':('Alternative mean observed2021 CASA, at least3 quarters','percentage points','Arithmetic mean of direct2021 ratio cells'),
      'baseline_2020_n':('Number of valid2020 CASA source cells','integer','Count after quarantine; not count of repeated main rows'),
      'eligible_main':('At least3 valid2020 baseline observations','boolean','Main sample also requires complete outcome coverage;20banks320rows'),
      'deposit_expense_quarter_mn':('Supplementary observed or sameyear adjacent-YTD-derived deposit interest expense','VND million','Source-specific primary/agent evidence; never used as customer-only cost withoutscope'),
      'expense_scope':('Counterparty classification for supplementary expense','categorical','Unknown remainsunknown; no implicit customer-only scope'),
      'nonterm_definition_status':('Measurement qualification for reported non-term line','text','Not uniformly harmonized savings-inclusive total'),
      'cost_definition':('Measurement qualification for provider cost proxy','text','TTM broad indicator; quarterly customer-only rate unavailable'),
    }
    balances={'customer_deposits_mn':'All reported customer deposits','total_assets_mn':'Total assets','gross_loans_mn':'Gross customer loans before lossallowance','interbank_deposits_mn':'Deposit liabilities to other credit institutions; excludes borrowing'}
    dictionary=[]
    for field in rows[0]:
        if field in known:definition,unit,source=known[field]
        elif field in balances:definition,unit,source=balances[field],'VND million','Source-reviewed original PDF preferred; labelled secondary data only for control sensitivity; source-scope qualifications retained'
        elif field.endswith('_origin'):definition,unit,source='Provenance and scope status for '+field[:-7],'text','collected_cell_provenance.csv; no numeric imputation'
        else:raise ValueError('Undocumented field '+field)
        dictionary.append(dict(variable=field,definition=definition,unit=unit,source_and_transform=source,missing_value_rule='Blank is missing, notzero'))
    write(folder/'complete_data_dictionary.csv',dictionary)
    coverage=[]
    for field in rows[0]:
        main=[r for r in rows if r['eligible_main']=='True' and 2021<=int(r['year'])<=2024]
        n=sum(r[field] not in ('',None) for r in main)
        coverage.append(dict(variable=field,main_expected=320,observed=n,missing=320-n))
    write(folder/'main_coverage.csv',coverage)
    # Versioned narrative correction: prior article and agent text stay preserved.
    narrative=json.loads((ROOT/'docs/paper_sections_20261207_results.json').read_text(encoding='utf-8'))
    model=read(run/'model_coefficients.csv');by={(r['model'],r['term']):r for r in model}
    a=by['cof_ttm_pct_controls','exp_tight'];b=by['log_nonterm_controls','exp_tight']
    for section in narrative:
        section['paragraphs']=[(f"Adding lagged log assets and a lagged loan-to-customer-deposit ratio yields a tightening cost coefficient of {float(a['estimate']):+.4f}, with a clustered p-value of {float(a['p_value']):.3f}. The corresponding non-term balance coefficient is {float(b['estimate']):+.4f}, with p = {float(b['p_value']):.3f}. This specification has 319 observations across twenty banks because one control observation does not satisfy the required input conditions. The unrestricted baseline retains all320 observations. Seven incorrectly scaled secondary-source NAB stock cells were replaced using directly read consolidated financial statements before these sensitivity estimates were finalized. Remaining secondary control figures retain their scope qualifications. This exercise is a sensitivity check rather than a claim that controls fully resolve differences in bank funding models.") if p.startswith('Adding lagged log assets and a lagged loan-to-customer-deposit ratio yields') else p for p in section['paragraphs']]
    target=ROOT/'docs/paper_sections_20261207_results_v2.json'
    if not target.exists():target.write_text(json.dumps(narrative,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(frozen_input=folder.relative_to(ROOT).as_posix(),exact_provider_cell_links=len(lineage),documented_fields=len(dictionary),main_coverage_rows=len(coverage),corrected_control_beta_cost=float(a['estimate']),corrected_control_beta_quantity=float(b['estimate'])),indent=2))
if __name__=='__main__':main()
