"""Append partial MB feasibility row, leaving the known-good v1 pilot unchanged."""
from pathlib import Path
import csv
import json
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def main():
    rows=read(ROOT/'data/processed/pilot_bank_quarter_input_v1.csv')
    fields=list(rows[0])
    source=read(ROOT/'data/processed/MBB_pilot_values_v1.csv')
    values={r['variable']:int(r['value_vnd_mn']) for r in source}
    mb=dict.fromkeys(fields,'')
    mb.update(bank='MB',bank_code='MBB',year=2022,quarter=3,report_scope='consolidated',
              deposit_expense_scope='unknown',expense_period_basis='ytd',rate_measure_type='unknown',
              source_url=source[0]['source_url'],source_file_name=source[0]['source_id']+'.pdf',
              expense_note_label='Chi lãi tiền gửi',expense_note='IV.1',expense_page_printed=36,
              expense_report_date='2022-09-30',
              source_notes='PARTIAL pilot: bank statement mirrored at CafeF; official-host equivalence and actual publication date pending. Disclosure letter dated 2022-10-27 is not a verified website publication date. Expense is 9M YTD; no Q2 source available; no quarter flow derived. Interbank deposits sum four components excluding borrowings.')
    for field,value in values.items():
        if field in fields: mb[field]=value
    mb['interbank_deposits_mn']=sum(values[k] for k in ['interbank_demand_vnd_mn','interbank_demand_fx_mn','interbank_term_vnd_mn','interbank_term_fx_mn'])
    mb['corporate_deposit_share']=values['corporate_deposits_mn']/values['customer_deposits_mn']
    assert mb['interbank_deposits_mn']==28666670
    assert mb['deposit_expense_quarter_mn']==''
    rows.append(mb)
    assert len({(r['bank_code'],int(r['year']),int(r['quarter'])) for r in rows})==len(rows)==5
    with (ROOT/'data/processed/pilot_bank_quarter_input_v2.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    result=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),banks=3,bank_quarters=5,
                complete_two_quarter_pilot_banks=2,mbb_status='PARTIAL_SCOPE_UNRESOLVED',
                immutable_raw_lines_total=42,models_ready=False,
                blocker='MBB Q2 download reset/404; missing baseline and later pilot periods; unknown expense counterparty scope; no realized bucket rates')
    (ROOT/'outputs/pilot_validation_v2.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
