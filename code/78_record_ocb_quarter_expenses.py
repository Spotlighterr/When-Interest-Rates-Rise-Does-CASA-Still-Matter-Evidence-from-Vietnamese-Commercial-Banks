"""Original-image OCB quarter expense values, raw VND kept before conversion."""
from pathlib import Path
from decimal import Decimal
import csv,hashlib,json,stat
ROOT=Path(__file__).resolve().parents[1]
FACTS=[
 ('2023Q3','OCB_2023Q3_MIRROR_1f130f673cb9',30,'28','14','current quarter',[2051284137978,109822259241,621754808222,9222494509,2792083699950]),
 ('2022Q3','OCB_2023Q3_MIRROR_1f130f673cb9',30,'28','14','prior-year same-quarter comparative',[1359014635257,91964227955,293646746568,42432810933,1787058420713]),
 ('2024Q1','OCB_2024Q1_MIRROR_020bc832aa31',31,'29','14','current quarter',[1691909510847,99877796388,573617480719,8193428031,2373598215985]),
 ('2023Q1','OCB_2024Q1_MIRROR_020bc832aa31',31,'29','14','prior-year same-quarter comparative',[2102673643363,128497168910,525158082193,25052231764,2781381126230]),
 ('2024Q3','OCB_2024Q3_MIRROR_039a384f9a3d',28,'26','13','current quarter',[1710581499182,104678805689,482729049930,7239910240,2305229265041]),
]
VARS=['deposit_expense_quarter','loan_interest_expense_quarter','issued_paper_interest_expense_quarter','other_interest_expense_quarter','total_interest_expense_quarter']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,rows):
    if p.exists():return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    raw=[];flows=[]
    for period,sid,page,printed,note,column,values in FACTS:
        assert sum(values[:-1])==values[-1],period
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png';unit_image=ROOT/f'outputs/source_pages/{sid}_page_11.png'
        assert sha(ROOT/f'data/raw/reports/{sid}.pdf')==meta['sha256']
        for var,value in zip(VARS,values):
            raw.append(dict(bank='OCB',period=period,variable=var,raw_value=str(value),raw_unit='VND',
                report_scope='consolidated',flow_basis='QUARTER_ONLY_EXPLICIT_TABLE_HEADER',source_column=column,
                source_id=sid,source_report_period=meta['period'],report_title=meta['report_title'],
                publication_date=meta.get('publication_date',''),publication_date_status='UNVERIFIED',
                source_url=meta['source_url'],note=note,pdf_page=page,printed_page=printed,
                unit_pdf_page=11,unit_evidence='Accounting policy II.2: financial statements presented in Vietnamese dong',
                image_path=image.relative_to(ROOT).as_posix(),image_sha256=sha(image),unit_image_sha256=sha(unit_image),
                report_sha256=meta['sha256'],extraction_date='2026-12-07',transformation='Thousands grouping removed from manually read integer',expense_scope='unknown'))
        flows.append(dict(bank='OCB',period=period,deposit_expense_quarter_mn=str(Decimal(values[0])/1000000),
            source_ids=sid,source_url=meta['source_url'],pdf_page=page,printed_page=printed,note=note,
            report_scope='consolidated',expense_scope='unknown',flow_basis='QUARTER_ONLY_EXPLICIT_TABLE_HEADER',
            raw_vnd=values[0],unit_evidence_pdf_page=11,transformation='Observed raw VND / 1000000; no YTD difference',
            status='VISUALLY_VERIFIED_QUARTER_HEADER_COMPONENT_SUM_UNIT_POLICY; COUNTERPARTY_SCOPE_UNKNOWN'))
    p=ROOT/'data/raw/extracts/OCB_expense_quarter_review_20261207_v1.csv';save(p,raw);p.chmod(stat.S_IREAD)
    save(ROOT/'data/processed/OCB_expense_quarter_review_20261207_v1.csv',[dict(r,value_vnd_mn=str(Decimal(r['raw_value'])/1000000),normalization='VND / 1000000') for r in raw])
    save(ROOT/'data/processed/agent_parent_ocb_expense_flows_20261207_v1.csv',flows)
    print(json.dumps(dict(manual_values=len(raw),distinct_quarter_flows=len(flows))))
if __name__=='__main__':main()
