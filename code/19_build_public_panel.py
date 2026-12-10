"""Build current pilot v4 from immutable line-level observations, without filling."""
from pathlib import Path
import csv,json,hashlib,argparse
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',default='data/processed/pilot_bank_quarter_input_v4.csv')
    parser.add_argument('--validation-output',default='outputs/public_pilot_validation_v4.json')
    parser.add_argument('--baseline-output',default='outputs/public_pilot_2020_exposure_v1.csv')
    args=parser.parse_args()
    fields=list(read(ROOT/'data/processed/pilot_bank_quarter_input_v3.csv')[0])
    rows=[]
    for path in (ROOT/'data/processed').glob('*pilot_values_v1.csv'):rows.extend(read(path))
    keys=[(r['bank'],r['period'],r['variable']) for r in rows];assert len(keys)==len(set(keys))
    panel={};by_key={}
    for row in rows:
        bank,period=row['bank'],row['period'];key=bank,period
        if key not in panel:
            p=dict.fromkeys(fields,'');p.update(bank=bank,bank_code=bank,year=int(period[:4]),quarter=int(period[-1]),
              report_scope='consolidated',deposit_expense_scope='unknown',expense_period_basis='unknown',rate_measure_type='unknown',
              source_url=row['source_url'],source_file_name=row['source_id']+'.pdf',source_notes='Public-source pilot; see immutable line-level extracts and supplemental publication/alias register. Missing fields are not filled.')
            panel[key]=p
        p=panel[key];var=row['variable'];value=int(row['value_vnd_mn']);by_key[bank,period,var]=value
        if var in fields:p[var]=value
        if var=='deposit_expense_ytd_mn':
            p.update(expense_period_basis='ytd',expense_note_label=row.get('raw_source_label','Interest expenses for deposits'),expense_note=row['note'],
                     expense_page_printed=row['printed_page'],expense_report_date=row['report_period_end'])
        if var=='deposit_expense_annual_mn':p['expense_period_basis']='annual'
    for (bank,period),p in panel.items():
        def val(k):return by_key.get((bank,period,k))
        for stock in ['demand_deposits_mn','margin_deposits_mn','special_deposits_mn']:
            components=[val(stock.replace('_mn',suffix)) for suffix in ['_vnd_mn','_fx_mn']]
            if p[stock]=='' and all(v is not None for v in components):
                p[stock]=sum(components)
                p['source_notes']+=f' {stock} sums separately reported VND and FX-equivalent components; no imputation.'
        if bank=='ACB':
            p['source_notes']+=' Narrow demand-account line only; separately disclosed nonterm savings are excluded and retained in raw extracts. Published CASA may use a broader numerator.'
        if p['interbank_deposits_mn']=='':
            components=[val(k) for k in ['interbank_demand_vnd_mn','interbank_demand_fx_mn','interbank_term_vnd_mn','interbank_term_fx_mn']]
            if all(v is not None for v in components):p['interbank_deposits_mn']=sum(components)
        corp=val('corporate_deposits_mn')
        if corp is not None:p['corporate_deposit_share']=corp/p['customer_deposits_mn']
        assert p['demand_deposits_mn']<=p['customer_deposits_mn']
        if p['expense_period_basis']=='ytd' and p['quarter']>1:
            prior=(bank,f"{p['year']}Q{p['quarter']-1}")
            if prior in panel and panel[prior]['expense_period_basis']=='ytd' and panel[prior]['deposit_expense_scope']==p['deposit_expense_scope']:
                p['deposit_expense_quarter_mn']=p['deposit_expense_ytd_mn']-panel[prior]['deposit_expense_ytd_mn']
                assert p['deposit_expense_quarter_mn']>=0
                p['source_notes']+=' Quarter expense derived from adjacent same-year YTD, same unresolved counterparty scope.'
    target=ROOT/args.output
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(panel[k] for k in sorted(panel))
    baseline=[]
    for bank in sorted({k[0] for k in panel}):
        observations=[p for (b,period),p in panel.items() if b==bank and p['year']==2020]
        ratios=[100*p['demand_deposits_mn']/p['customer_deposits_mn'] for p in observations]
        baseline.append(dict(bank_code=bank,quarters_2020=len(ratios),pre_casa_pct=sum(ratios)/len(ratios) if len(ratios)>=3 else '',source='Computed from verified 2020 quarterly stocks; no imputation'))
    with (ROOT/args.baseline_output).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=baseline[0]);w.writeheader();w.writerows(baseline)
    result=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),bank_quarters=len(panel),banks=len(baseline),
       raw_lines=len(rows),baseline_2020_quarters={r['bank_code']:r['quarters_2020'] for r in baseline},
       event_q2_q3_2022_complete_banks=sum(all((r['bank_code'],q) in panel for q in ['2022Q2','2022Q3']) for r in baseline),
       missing_values_imputed=0,confirmed_customer_expense_observations=0,model_ready=False)
    (ROOT/args.validation_output).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
