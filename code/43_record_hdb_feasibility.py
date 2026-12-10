"""Image-verified HDB source-note pilot, quarantined from the comparable panel.

Quarterly demand aggregates and reviewed demand-account categories disagree on
the same comparative date. Do not silently map these into the main CASA series.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json

ROOT=Path(__file__).resolve().parents[1]


def main():
    rows=[]
    def add(sid,asof,page,note,values,basis='quarter_end_stock'):
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png'
        assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
        assert image.exists()
        for field,value,label in values:
            rows.append(dict(bank='HDB',period=asof,source_report_period=meta['period'],
                report_scope='consolidated',variable=field,raw_value=str(value),raw_unit='VND million',
                raw_source_label=label,flow_basis=basis,expense_scope='unknown' if 'expense' in field else '',
                source_id=sid,report_title=meta['report_title'],publication_date=meta['publication_date'],
                publication_date_evidence=meta['publication_date_evidence'],note=note,pdf_page=page,printed_page=page-2,
                source_url=meta['source_url'],report_sha256=meta['sha256'],reviewed_image=image.relative_to(ROOT).as_posix(),
                reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
                extraction_date_utc=datetime.now(timezone.utc).isoformat(),transformation='none',
                verification_status='IMAGE_VALUE_VERIFIED_PANEL_DEFINITION_REVIEW_PENDING'))
    def aggregate(sid,asof,page,note,values):
        fields=['reported_demand_aggregate_mn','reported_term_aggregate_mn','special_mn','margin_mn','customer_total_mn']
        labels=['Tien gui khong ky han - aggregate quarterly presentation','Tien gui co ky han - aggregate quarterly presentation',
                'Tien gui von chuyen dung','Tien gui ky quy','Tong tien gui cua khach hang']
        add(sid,asof,page,note,list(zip(fields,values,labels)))
    def buckets(sid,asof,page,values):
        fields=['demand_account_vnd_mn','demand_account_fx_mn','term_account_vnd_mn','term_account_fx_mn',
            'savings_vnd_mn','savings_fx_mn','margin_vnd_mn','margin_fx_mn','special_vnd_mn','special_fx_mn','customer_total_mn']
        add(sid,asof,page,'15.1',[(f,v,f.replace('_mn','')+'; separately labelled savings category') for f,v in zip(fields,values)])
    aggregate('HDB_2020Q1_OFFICIAL_QUARTER','2020Q1',30,'9',[15557153,116705697,51529,508119,132822498])
    add('HDB_2020Q1_OFFICIAL_QUARTER','2020Q1',34,'15',[("deposit_expense_ytd_mn",1922671,'Tra lai tien gui')],'ytd')
    buckets('HDB_2022Q2_OFFICIAL_REVIEWED','2022Q2',51,
        [23621673,1181264,74706691,1629600,109555884,513126,1190010,46525,46904,28419,212520096])
    buckets('HDB_2022Q2_OFFICIAL_REVIEWED','2021Q4',51,
        [22714987,1210120,67479802,1603114,88841786,436762,878850,46364,61542,9790,183283117])
    add('HDB_2022Q2_OFFICIAL_REVIEWED','2022Q2',51,'15.2',[
        ('individual_customer_deposits_mn',118297962,'Tien gui cua ca nhan'),
        ('joint_stock_company_deposits_mn',33674095,'Cong ty co phan'),
        ('limited_company_deposits_mn',26226895,'Cong ty TNHH'),
        ('state_enterprise_deposits_mn',22386190,'Doanh nghiep Nha nuoc'),
        ('foreign_invested_enterprise_deposits_mn',4420054,'Doanh nghiep co von dau tu nuoc ngoai')])
    add('HDB_2022Q2_OFFICIAL_REVIEWED','2022Q2',57,'21',[("deposit_expense_ytd_mn",5034268,'Tra lai tien gui')],'ytd')
    aggregate('HDB_2022Q3_OFFICIAL_QUARTER','2022Q3',36,'9',[22545726,184383800,107802,743441,207780769])
    aggregate('HDB_2022Q3_OFFICIAL_QUARTER','2021Q4',36,'9',[23949408,158337163,71332,925214,183283117])
    add('HDB_2022Q3_OFFICIAL_QUARTER','2022Q3',41,'15',[("deposit_expense_ytd_mn",7992981,'Tra lai tien gui')],'ytd')
    # Blank FX term cell in the 2023 comparative is not encoded as a reported zero.
    buckets('HDB_2024Q4_OFFICIAL_AUDITED','2024Q4',54,
        [48661736,2640817,65693290,10933,318365813,1147098,549742,12208,364447,59081,437505165])
    add('HDB_2024Q4_OFFICIAL_AUDITED','2024Q4',62,'21',[("deposit_expense_annual_mn",20578179,'Chi phi lai tien gui')],'annual_total')
    folder=ROOT/'data/raw/feasibility';folder.mkdir(exist_ok=True)
    path=folder/'HDB_source_note_review_v1.csv'
    if path.exists():
        with path.open(encoding='utf-8-sig',newline='') as f:old=list(csv.DictReader(f))
        keys=['source_id','period','variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[str(r[k]) for k in keys] for r in old]==[[str(r[k]) for k in keys] for r in rows]
        rows=old
    else:
        with path.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        path.chmod(0o444)
    # Arithmetic uses separately preserved fields, never edits raw values.
    reviewed_demand=22714987+1210120
    quarterly_demand=23949408
    assert quarterly_demand-reviewed_demand==24301
    assert 183283117==reviewed_demand+67479802+1603114+88841786+436762+878850+46364+61542+9790
    result=dict(bank='HDB',retained_reports=20,reviewed_raw_values=len(rows),merged_into_main_panel=False,
        status='PARTIAL_SCOPE_AND_NUMERATOR_DEFINITION_UNRESOLVED',
        same_date='2021Q4',reviewed_demand_account_mn=reviewed_demand,quarterly_demand_aggregate_mn=quarterly_demand,
        difference_mn=quarterly_demand-reviewed_demand,same_customer_total_mn=183283117,
        cause='Classification or revision unresolved; do not impute an undisclosed savings split',
        q3_2022_expense_ytd_minus_6m_mn=7992981-5034268,
        expense_counterparty_scope='unknown',quarter_flow_status='Arithmetic only; not a verified customer funding-cost rate',
        rate_disclosure='Year-end/half-year applied ranges; not realized quarterly bucket rates')
    (ROOT/'data/processed/HDB_feasibility_audit_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
