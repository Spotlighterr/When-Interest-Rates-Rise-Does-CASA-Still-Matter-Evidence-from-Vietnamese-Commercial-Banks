"""Visually confirmed annual expense less immediately preceding 9M expense."""
from pathlib import Path
import csv, json
from transcription import record_images
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    sid='ABB_2022Q4_MIRROR_a3e1e7968817'
    specs=[('deposit_expense_annual_mn','3.831.132','Tra lai tien gui'),
           ('issued_paper_interest_expense_annual_mn','409.759','Tra lai phat hanh giay to co gia'),
           ('loan_interest_expense_annual_mn','154.274','Tra lai tien vay'),
           ('other_interest_expense_annual_mn','30','Chi phi hoat dong tin dung khac'),
           ('total_interest_expense_annual_mn','4.395.195','Chi phi lai va cac chi phi tuong tu: tong')]
    raw=record_images(sid,[(v,n,label,61,'59','27') for v,n,label in specs],'ABB_gap_review_2022Q4')
    assert sum(int(r['value_vnd_mn']) for r in raw[:-1])==int(raw[-1]['value_vnd_mn'])
    previous=next(r for r in read(ROOT/'data/processed/ABB_gap_review_2022Q3_pilot_values_v1.csv') if r['variable']=='deposit_expense_ytd_mn')
    annual=int(raw[0]['value_vnd_mn']);nine=int(previous['value_vnd_mn']);assert annual>=nine
    flows=read(ROOT/'data/processed/public_gap_verified_flows_20261207_v1.csv')
    flows.append(dict(bank='ABB',period='2022Q4',variable='deposit_expense_quarter_mn',value_vnd_mn=annual-nine,
        expense_scope='unknown',report_scope='consolidated',transformation='12M annual minus immediately preceding 9M YTD in same fiscal year; annual basis confirmed by note page 61 header and report cover page 1',
        source_ids=sid+';'+previous['source_id'],input_9m_mn=nine,input_6m_mn='',input_annual_mn=annual,
        status='VERIFIED_INPUT_VALUES_QUARTER_FLOW_DERIVED_COUNTERPARTY_SCOPE_UNRESOLVED'))
    p=ROOT/'data/processed/public_gap_verified_flows_20261207_v2.csv'
    keys=list(dict.fromkeys(k for r in flows for k in r))
    if not p.exists():
        with p.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(flows)
    else:assert read(p)[-1]['value_vnd_mn']==str(annual-nine)
    print(json.dumps(dict(bank='ABB',period='2022Q4',annual_mn=annual,nine_month_mn=nine,quarter_mn=annual-nine,counterparty_scope='unknown')))
if __name__=='__main__':main()
