"""Reconcile ACB savings disaggregation without altering the demand-account line."""
from pathlib import Path
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]


def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    raw={}
    for p in (ROOT/'data/processed').glob('ACB*pilot_values_v1.csv'):
        for r in read(p):
            key=r['period'],r['variable'];assert key not in raw
            assert hashlib.sha256((ROOT/r['reviewed_image']).read_bytes()).hexdigest()==r['reviewed_image_sha256']
            raw[key]=r
    def value(period,var):return int(raw[period,var]['value_vnd_mn'])
    original_savings=value('2023Q4','all_savings_deposits_vnd_mn')+value('2023Q4','all_savings_deposits_fx_mn')
    split_savings=value('2023Q4','term_savings_deposits_mn')+value('2023Q4','nonterm_savings_deposits_mn')
    assert original_savings==split_savings
    original_demand=value('2023Q4','demand_deposits_vnd_mn')+value('2023Q4','demand_deposits_fx_mn')
    assert original_demand==value('2023Q4','demand_account_comparative_mn')
    panel=read(ROOT/'data/processed/pilot_bank_quarter_input_v6.csv')
    rows=[]
    for r in panel:
        if r['bank_code']!='ACB':continue
        period=f"{r['year']}Q{r['quarter']}"
        nonterm=None
        if (period,'nonterm_savings_deposits_mn') in raw:
            nonterm=value(period,'nonterm_savings_deposits_mn')
        elif all((period,v) in raw for v in ['nonterm_savings_deposits_vnd_mn','nonterm_savings_deposits_fx_mn']):
            nonterm=value(period,'nonterm_savings_deposits_vnd_mn')+value(period,'nonterm_savings_deposits_fx_mn')
        demand=int(r['demand_deposits_mn']);total=int(r['customer_deposits_mn'])
        evidence=raw.get((period,'nonterm_savings_deposits_mn')) or raw.get((period,'nonterm_savings_deposits_vnd_mn'))
        rows.append(dict(bank_code='ACB',period=period,demand_account_mn=demand,
          separately_disclosed_nonterm_savings_mn=nonterm if nonterm is not None else '',
          main_narrow_casa_pct=100*demand/total,
          demand_plus_nonterm_savings_pct=100*(demand+nonterm)/total if nonterm is not None else '',
          nonterm_savings_source_id=evidence['source_id'] if evidence else '',
          nonterm_savings_source_column=evidence['source_column'] if evidence else '',
          nonterm_savings_pdf_page=evidence['pdf_page'] if evidence else '',
          decision='Main panel retains consistently labelled demand-account line; savings-inclusive alternative only where explicitly disclosed; missing is not zero'))
    target=ROOT/'data/processed/ACB_numerator_definition_audit_v1.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    result=dict(bank='ACB',original_2023Q4_total_savings_mn=original_savings,
       later_2023Q4_term_plus_nonterm_savings_mn=split_savings,
       original_and_later_demand_account_mn=original_demand,comparative_reconciles=True,
       optional_expanded_numerator_observed_quarters=sum(r['separately_disclosed_nonterm_savings_mn']!='' for r in rows),
       missing_savings_not_zero=True,earlier_nonterm_savings_not_imputed=True,
       main_definition='Explicitly labelled customer demand-account balances / all customer deposits; excludes separately labelled savings and margin',
       source_boundary='Exact reviewed pages, not a claim of whole-report equivalence or original publication dates')
    (ROOT/'outputs/ACB_numerator_definition_validation_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
