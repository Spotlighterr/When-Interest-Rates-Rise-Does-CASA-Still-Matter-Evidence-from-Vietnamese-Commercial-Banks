"""Update the event-quarter feasibility queue from actual audited extractions."""
from pathlib import Path
import csv,json

ROOT=Path(__file__).resolve().parents[1]


def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    raw={}
    for p in (ROOT/'data/processed').glob('*pilot_values_v1.csv'):
        for r in read(p):raw[r['bank'],r['period'],r['variable']]=r
    panel=read(ROOT/'data/processed/pilot_bank_quarter_input_v6.csv')
    rows=[]
    for r in panel:
        if r['year']!='2022' or r['quarter'] not in ['2','3']:continue
        bank=r['bank_code'];period=f"2022Q{r['quarter']}"
        e=raw[bank,period,'deposit_expense_ytd_mn']
        assert r['deposit_expense_quarter_mn'] and r['deposit_expense_scope']=='unknown'
        rows.append(dict(bank=bank,period=period,report_scope=r['report_scope'],
          status='PARTIAL_SCOPE_UNRESOLVED',expense_line=e.get('raw_source_label') or e['raw_source_line'],
          reported_ytd_expense_mn=e['value_vnd_mn'],
          derived_quarter_expense_mn=r['deposit_expense_quarter_mn'],
          expense_scope='unknown',customer_only_cost_eligible=False,all_deposit_cost_eligible=False,
          realized_bucket_rates_verified=False,composition_repricing_identified=False,
          report_title=e['report_title'],publication_date=e['publication_date'],
          source_id=e['source_id'],pdf_page=e['pdf_page'],printed_page=e['printed_page'],note=e['note'],
          unit='VND million',source_url=e['source_url'],report_sha256=e['report_sha256'],
          extraction_date_utc=e['extraction_date_utc'],
          transformation='Quarter = current YTD minus immediately preceding same-year YTD; source values retained separately',
          next_action='Find explicit counterparty mapping and matching liability scope; do not infer customer-only from generic expense label'))
    assert len(rows)==8
    with (ROOT/'data/quarterly_expense_feasibility_v5.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(dict(event_bank_quarters=len(rows),banks=len({r['bank'] for r in rows}),
                         genuine_quarter_flows=8,confirmed_customer_only_costs=0,identified_decompositions=0)))


if __name__=='__main__':main()
