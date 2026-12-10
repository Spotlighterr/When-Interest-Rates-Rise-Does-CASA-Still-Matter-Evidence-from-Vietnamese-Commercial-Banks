"""Manual original-page review of event-window interest-expense notes.

Original values and units stay immutable; quarter flows retain both YTD inputs.
This collection does not establish customer-only expense comparability.
"""
from pathlib import Path
import csv, json, hashlib, stat

ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows):
    if p.exists():
        assert read(p)==[{k:str(v) for k,v in r.items()} for r in rows],p
        return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)

# Literal source values read from retained images; no OCR glyph correction.
# sid, observation quarter, page, printed page, note, period header,
# deposit, loan, paper, lease (None if source dash), other, reported total.
TABLES=[
('NAB_2022Q1_MIRROR_547b4b5be038','2022Q1',16,'16','15','Kỳ ba tháng kết thúc ngày 31/03/2022','(1.543.559)','(17.087)','(160.377)','(853)','(2.801)','(1.724.677)'),
('NAB_2022Q2_MIRROR_f5d26f02dff1','2022Q2',64,'61','28','Cho kỳ kế toán sáu tháng kết thúc ngày 30 tháng 6 năm 2022','3.208.580','31.118','342.891','1.785','6.203','3.590.577'),
('NAB_2022Q3_MIRROR_159f3a6bc39f','2022Q3',16,'16','15','Kỳ chín tháng kết thúc ngày 30/09/2022','(4.976.782)','(47.415)','(529.216)','(2.864)','(9.228)','(5.565.505)'),
('NAB_2023Q1_MIRROR_a8b74d811797','2023Q1',30,'28','14','Cho giai đoạn từ ngày 01/01/2023 đến ngày 31/03/2023; Kỳ này','2.685.825','52.108','225.870','1.724','2.661','2.968.188'),
('NAB_2023Q2_MIRROR_d15c0b95c993','2023Q2',58,'55','27','Cho kỳ kế toán sáu tháng kết thúc ngày 30 tháng 6 năm 2023','5.829.109','108.987','460.955','3.466','9.074','6.411.591'),
('MSB_2022Q1_MIRROR_3319268ab423','2022Q1',42,'39','26','Lũy kế từ đầu năm đến Quý 1 năm 2022','734.636','146.953','154.357',None,'23.559','1.059.505'),
('MSB_2022Q2_MIRROR_4621d1b10bf9','2022Q2',53,'49','26','Giai đoạn tài chính 6 tháng kết thúc ngày 30 tháng 6 năm 2022','1.474.942','307.810','304.492',None,'34.770','2.122.014'),
('MSB_2022Q3_MIRROR_10d8bcb3a5b2','2022Q3',44,'40','26','Lũy kế từ đầu năm đến Quý 3 năm 2022','2.288.955','572.265','472.341',None,'43.358','3.376.919'),
('MSB_2024Q1_DISCLOSURE_24HMONEY_e69e34b59ca0','2024Q1',42,'39','25','Lũy kế từ đầu năm đến Quý 1 năm 2024; current column','1.355.929','444.279','130.043',None,'7.362','1.937.613'),
('MSB_2024Q1_DISCLOSURE_24HMONEY_e69e34b59ca0','2023Q1',42,'39','25','Lũy kế từ đầu năm đến Quý 1 năm 2023; prior-year comparative column','1.849.934','355.714','158.112',None,'16.240','2.380.000'),
('STB_2022Q1_MIRROR_b0d36b2d9dfc','2022Q1',35,'34','25','Cột kỳ này: số liệu phát sinh từ ngày 01/01/2022 đến 31/03/2022','3,964,289','42,680','314,394',None,'434,424','4,755,787'),
('STB_2022Q2_MIRROR_be00bf121c51','2022Q2',69,'67','26','Cho kỳ kế toán sáu tháng kết thúc ngày 30 tháng 6 năm 2022','8.118.873','96.903','639.768',None,'522.949','9.378.493'),
('STB_2022Q3_MIRROR_226aa9dc1fae','2022Q3',35,'34','15','Cột kỳ này: số liệu phát sinh từ ngày 01/01/2022 đến 30/09/2022','12,543,953','179,799','987,725',None,'538,730','14,250,207'),
('STB_2023Q1_MIRROR_3b35ef7dead3','2023Q1',36,'35','15','Cột kỳ này: số liệu phát sinh từ ngày 01/01/2023 đến 31/03/2023','7,461,791','200,176','391,354',None,'17,845','8,071,166'),
]
LABELS=[('deposit_expense_ytd_mn','Trả lãi tiền gửi'),('loan_interest_expense_ytd_mn','Trả lãi tiền vay'),('issued_paper_interest_expense_ytd_mn','Trả lãi phát hành giấy tờ có giá'),('finance_lease_interest_expense_ytd_mn','Trả lãi tiền thuê tài chính'),('other_interest_expense_ytd_mn','Chi phí hoạt động tín dụng khác'),('total_interest_expense_ytd_mn','Chi phí lãi và các chi phí tương tự: tổng')]
def number(s):return int(s.replace('.','').replace(',','').strip('()'))
def main():
    raw=[];normalized=[];by={}
    for sid,period,page,printed,note,header,*values in TABLES:
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png';assert image.exists(),image
        pdfhash=digest(ROOT/f'data/raw/reports/{sid}.pdf');assert pdfhash==meta['sha256']
        assert sum(number(v) for v in values[:-1] if v is not None)==number(values[-1]),(sid,values)
        for (var,label),value in zip(LABELS,values):
            if value is None:continue # Source dashes are not silently turned into zero.
            scope='all_deposits_including_other_credit_institutions' if sid=='STB_2022Q2_MIRROR_be00bf121c51' and var=='deposit_expense_ytd_mn' else 'unknown'
            if scope!='unknown':label='Cho lãi tiền gửi của khách hàng và các TCTD khác'
            r=dict(bank=meta['bank'],period=period,source_report_period='2024Q1' if sid.startswith('MSB_2024Q1') else meta['period'],
                variable=var,raw_value=value,raw_unit='VND million',raw_source_label=label,report_scope='consolidated',flow_basis='YTD',expense_scope=scope,
                period_header_evidence=header,source_id=sid,report_title=meta['report_title'],publication_date=meta.get('publication_date',''),publication_date_status='UNVERIFIED' if not meta.get('publication_date') else 'SOURCE_METADATA',
                note=note,printed_page=printed,pdf_page=page,source_url=meta['source_url'],report_sha256=pdfhash,
                reviewed_image=image.relative_to(ROOT).as_posix(),reviewed_image_sha256=digest(image),extraction_date='2026-12-07',
                unit_evidence='NAB statement accounting-note PDF page7 explicitly states reporting in VND million' if sid in ('NAB_2022Q1_MIRROR_547b4b5be038','NAB_2022Q3_MIRROR_159f3a6bc39f') else 'Triệu đồng printed on table or explicit section unit declaration',
                source_column='prior-year comparative' if sid.startswith('MSB_2024Q1') and period=='2023Q1' else 'current period',
                transformation='none',verification_status='MANUALLY_READ_SOURCE_PAGE; CUSTOMER_ONLY_SCOPE_NOT_ASSUMED')
            raw.append(r);normalized.append(dict(r,value_vnd_mn=number(value),transformation='remove thousands separators; parentheses converted to positive expense magnitude'))
            if var=='deposit_expense_ytd_mn':by[meta['bank'],period]=normalized[-1]
    rawpath=ROOT/'data/raw/extracts/agent_event_expense_review_20261207_v1.csv';write(rawpath,raw);rawpath.chmod(stat.S_IREAD)
    write(ROOT/'data/processed/agent_event_expense_review_20261207_v1.csv',normalized)
    flows=[]
    for (bank,period),row in by.items():
        q=int(period[-1]);prev=by.get((bank,f'{period[:4]}Q{q-1}'))
        if q>1 and not prev:continue
        value=row['value_vnd_mn']-(prev['value_vnd_mn'] if prev else 0);assert value>0
        flows.append(dict(bank=bank,period=period,deposit_expense_quarter_mn=value,
            expense_scope='unknown',report_scope='consolidated',source_ids=row['source_id']+(';' +prev['source_id'] if prev else ''),
            origin='SAME_YEAR_YTD_MINUS_IMMEDIATELY_PRECEDING_YTD' if prev else 'FIRST_QUARTER_EQUALS_YTD',
            input_current_ytd_mn=row['value_vnd_mn'],input_previous_ytd_mn=prev['value_vnd_mn'] if prev else '',
            evidence=json.dumps(dict(current=row,previous=prev),ensure_ascii=False),
            counterparty_caution='STB2022H1 explicitly combines customer and other-credit-institution deposits; quarterly labels generic; customer-only cost not identified' if bank=='STB' else 'Generic deposit expense; no explicit customer-only attribution',
            discrepancy='STB2022Q1 original 3964289; later 2023Q1 comparative 3964281; original and restated evidence must remain distinct' if bank=='STB' and period in ('2022Q1','2022Q2') else '',
            status='VISUALLY_VERIFIED_INPUTS_QUARTER_FLOW_COUNTERPARTY_SCOPE_UNRESOLVED'))
    write(ROOT/'data/processed/agent_event_expense_flows_20261207_v1.csv',flows)
    excluded=[dict(source_id='MSB_2023Q1_MIRROR_8b1816fd6dd6',metadata_period='2023Q1',actual_report_period='2024Q1',evidence_pdf_page=42,evidence_printed_page='39',
        evidence_image='outputs/source_pages/MSB_2023Q1_MIRROR_8b1816fd6dd6_page_42.png',action='Exclude all current-column observations from 2023Q1; retain original raw source. Actual 2024Q1 and 2023Q1 comparative read from correct 2024Q1 source separately.')]
    write(ROOT/'data/processed/agent_event_source_period_exclusions_20261207_v1.csv',excluded)
    summary=dict(raw_values=len(raw),manually_reviewed_tables=len(TABLES),quarter_flows=len(flows),source_period_mismatches=len(excluded),main_model_run=False)
    (ROOT/'outputs/source_review/agent_event_expense_review_20261207_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
