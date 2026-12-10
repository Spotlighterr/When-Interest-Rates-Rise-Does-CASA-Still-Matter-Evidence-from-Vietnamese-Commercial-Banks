"""Build v5 with separate annual totals and auditable annual-minus-9M flows.

Matching an unknown scope within one bank does not verify a customer-only or
all-deposit denominator. Both cost outcomes remain unavailable for unknown scope.
"""
import csv,json,argparse
from datetime import datetime,timezone
from transcription import ROOT


def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def annual_less_nine_months(current,previous,annual):
    if annual is None or previous is None:return None
    if int(current['quarter'])!=4 or int(previous['quarter'])!=3:return None
    if current['bank_code']!=previous['bank_code'] or current['year']!=previous['year']:return None
    if current['report_scope']!=previous['report_scope']:return None
    if current['deposit_expense_scope']!=previous['deposit_expense_scope']:return None
    if previous['expense_period_basis']!='ytd' or not previous['deposit_expense_ytd_mn']:return None
    result=int(annual)-int(previous['deposit_expense_ytd_mn'])
    if result<0:raise ValueError('Negative annual-minus-9M expense; audit sources')
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',default='data/processed/pilot_bank_quarter_input_v4.csv')
    parser.add_argument('--output',default='data/processed/pilot_bank_quarter_input_v5.csv')
    parser.add_argument('--audit-output',default='data/processed/annual_to_quarter_flow_audit_v1.csv')
    parser.add_argument('--validation-output',default='outputs/public_pilot_validation_v5.json')
    args=parser.parse_args()
    rows=read(ROOT/args.input)
    values={}
    for p in (ROOT/'data/processed').glob('*pilot_values_v1.csv'):
        for r in read(p):values[r['bank'],r['period'],r['variable']]=r
    index={(r['bank_code'],r['year'],r['quarter']):r for r in rows}
    audit=[]
    for r in rows:
        key=r['bank_code'],f"{r['year']}Q{r['quarter']}"
        raw=values.get((*key,'deposit_expense_annual_mn'))
        annual=int(raw['value_vnd_mn']) if raw else None
        r['deposit_expense_annual_mn']=annual if annual is not None else ''
        r['expense_input_origin']=''
        if annual is None:continue
        previous=index.get((r['bank_code'],r['year'],'3'))
        quarter=annual_less_nine_months(r,previous,annual)
        if quarter is None:
            r['expense_input_origin']='annual_total_only'
            continue
        assert r['deposit_expense_quarter_mn']==''
        r['deposit_expense_quarter_mn']=quarter
        r['expense_input_origin']='derived_annual_minus_9m'
        r['source_notes']+=' Q4 flow is annual total minus immediately preceding 9M YTD; counterparty scope remains unverified.'
        prior=values[r['bank_code'],f"{r['year']}Q3",'deposit_expense_ytd_mn']
        audit.append(dict(bank_code=r['bank_code'],year=r['year'],quarter=4,
            annual_expense_mn=annual,nine_month_expense_mn=previous['deposit_expense_ytd_mn'],
            derived_quarter_expense_mn=quarter,report_scope=r['report_scope'],expense_scope=r['deposit_expense_scope'],
            annual_source_id=raw['source_id'],annual_pdf_page=raw['pdf_page'],annual_source_url=raw['source_url'],
            nine_month_source_id=prior['source_id'],nine_month_pdf_page=prior['pdf_page'],nine_month_source_url=prior['source_url'],
            transformation='annual expense magnitude minus immediately preceding same-year 9M YTD magnitude',
            scope_caveat='Same reported deposit-expense line within bank; counterparty scope unresolved; no customer funding cost inferred'))
    target=ROOT/args.output
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    with (ROOT/args.audit_output).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=audit[0]);w.writeheader();w.writerows(audit)
    summary=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),bank_quarters=len(rows),
        banks=len({r['bank_code'] for r in rows}),raw_lines=len(values),annual_totals=sum(r['deposit_expense_annual_mn']!='' for r in rows),
        q4_flows_derived=len(audit),reported_values_imputed=0,expense_counterparty_scope='unresolved',model_ready=False)
    (ROOT/args.validation_output).write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
