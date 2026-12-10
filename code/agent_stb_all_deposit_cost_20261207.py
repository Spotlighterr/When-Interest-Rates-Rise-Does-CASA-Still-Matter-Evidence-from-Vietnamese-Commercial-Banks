"""Source-matched six-month all-deposit accounting costs for STB.

Never interpret as quarterly customer-only cost or category-specific realized rates.
"""
from pathlib import Path
from decimal import Decimal
from datetime import datetime,timezone
import csv,hashlib,json,stat
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(p,rows):
    if p.exists():
        assert read(p)==[{k:str(v) for k,v in r.items()} for r in rows],p
        return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

# Independently read current and comparative columns of the same reviewed report.
# Year,source,expense PDF/printed/note,BS PDF/printed,
# expense/debt-paper/borrowings/other/total,
# beginning customer/interbank deposits; end customer/interbank deposits;
# beginning/end interbank borrowings (recorded separately and excluded).
CASES=[
(2022,'STB_2022Q2_MIRROR_be00bf121c51',69,67,26,9,7,
 [8118873,639768,96903,522949,9378493],427386772,9191147,456417837,8317159,6037952,6059247),
(2023,'STB_2023Q2_MIRROR_3512d536a440',72,69,26,10,7,
 [15810955,865822,275735,41182,16993694],454740496,21729677,501583494,14629453,6700771,3493879),
(2024,'STB_2024Q2_MIRROR_15e4515cc56c',67,66,24,8,7,
 [11380467,1033012,102470,283469,12799418],510744394,34386028,549184397,48718097,3564083,2615856),
]
def main():
    raw=[];norm=[];results=[]
    for year,sid,ep,eprinted,enote,bp,bprinted,expenses,bc,bi,ec,ei,bb,eb in CASES:
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        pdf=ROOT/f'data/raw/reports/{sid}.pdf';assert sha(pdf)==meta['sha256']
        assert sum(expenses[:-1])==expenses[-1]
        vals=[('deposit_expense_6m_mn',expenses[0],ep,eprinted,str(enote),'Tiền gửi của khách hàng và các tổ chức tín dụng khác',f'{year}H1'),
              ('issued_paper_expense_6m_mn',expenses[1],ep,eprinted,str(enote),'Phát hành giấy tờ có giá',f'{year}H1'),
              ('borrowing_expense_6m_mn',expenses[2],ep,eprinted,str(enote),'Vay NHNN Việt Nam và các tổ chức tín dụng khác',f'{year}H1'),
              ('other_credit_expense_6m_mn',expenses[3],ep,eprinted,str(enote),'Hoạt động tín dụng khác',f'{year}H1'),
              ('total_interest_expense_6m_mn',expenses[4],ep,eprinted,str(enote),'Chi phí lãi và các chi phí tương tự: tổng',f'{year}H1'),
              ('customer_deposits_mn',bc,bp,bprinted,'18' if year<2024 else '17','Tiền gửi của khách hàng',f'{year-1}Q4'),
              ('interbank_deposits_mn',bi,bp,bprinted,'17.1' if year<2024 else '16','Tiền gửi của các TCTD khác',f'{year-1}Q4'),
              ('customer_deposits_mn',ec,bp,bprinted,'18' if year<2024 else '17','Tiền gửi của khách hàng',f'{year}Q2'),
              ('interbank_deposits_mn',ei,bp,bprinted,'17.1' if year<2024 else '16','Tiền gửi của các TCTD khác',f'{year}Q2'),
              ('interbank_borrowings_excluded_mn',bb,bp,bprinted,'17.2' if year<2024 else '16','Vay các TCTD khác',f'{year-1}Q4'),
              ('interbank_borrowings_excluded_mn',eb,bp,bprinted,'17.2' if year<2024 else '16','Vay các TCTD khác',f'{year}Q2')]
        for variable,value,page,printed,note,label,period in vals:
            im=ROOT/f'outputs/source_pages/{sid}_page_{page}.png';assert im.exists()
            r=dict(bank='STB',observation_period=period,source_report_period=f'{year}Q2',variable=variable,raw_value=format(value,','),raw_unit='VND million',
                raw_label=label,flow_basis='SIX_MONTH_YTD' if 'expense' in variable else 'POINT_IN_TIME_STOCK',report_scope='consolidated',
                counterparty_scope='customer_and_other_credit_institution_deposits' if variable=='deposit_expense_6m_mn' else 'as_labelled',
                report_title=meta['report_title'],publication_date=meta.get('publication_date',''),publication_date_status='UNVERIFIED' if not meta.get('publication_date') else 'SOURCE_METADATA',
                source_id=sid,source_url=meta['source_url'],note=note,pdf_page=page,printed_page=printed,
                report_sha256=meta['sha256'],reviewed_image=im.relative_to(ROOT).as_posix(),reviewed_image_sha256=sha(im),
                extraction_date='2026-12-07',transformation='Digits manually read from source image; comma grouping used in transcription; no scaling or imputation')
            raw.append(r);norm.append(dict(r,value_vnd_mn=value,normalization='Remove grouping separators; identity in VND million'))
        beginning=bc+bi;ending=ec+ei;average=(Decimal(beginning)+Decimal(ending))/2
        annualized=Decimal(200)*Decimal(expenses[0])/average
        results.append(dict(bank='STB',period=f'{year}H1',start_date=f'{year}-01-01',end_date=f'{year}-06-30',report_scope='consolidated',
            expense_scope='customer_deposits_plus_other_credit_institution_deposits_explicit',denominator_scope='same deposit categories; interbank borrowings excluded',
            expense_6m_vnd_mn=expenses[0],customer_deposits_begin_vnd_mn=bc,interbank_deposits_begin_vnd_mn=bi,
            customer_deposits_end_vnd_mn=ec,interbank_deposits_end_vnd_mn=ei,all_deposits_begin_vnd_mn=beginning,all_deposits_end_vnd_mn=ending,
            average_all_deposits_vnd_mn=str(average),annualized_6m_all_deposit_cost_pct=str(annualized),
            transformation='200 * six_month_deposit_interest_expense / ((begin_customer+begin_interbank_deposits+end_customer+end_interbank_deposits)/2)',
            annualization='12/6 = 2, expressed as percent; arithmetic beginning/end average is an approximation to time-weighted balances',
            expense_pdf_page=ep,expense_printed_page=eprinted,expense_note=enote,balance_sheet_pdf_page=bp,balance_sheet_printed_page=bprinted,
            source_id=sid,source_url=meta['source_url'],report_sha256=meta['sha256'],
            source_evidence='Actual expense-note label expressly covers customer and other-credit-institution deposits; same report BS separately displays customer deposits, interbank deposits, and interbank borrowings',
            restriction='SIX-MONTH ALL-DEPOSIT ACCOUNTING COST ONLY; not quarterly customer-only cost, not realized demand/term bucket rates; not a causal estimate',
            verification_status='VISUALLY_VERIFIED_MATCHED_SCOPE_INPUTS; SOURCE_COMPONENT_SUM_PASSED'))
    p=ROOT/'data/raw/extracts/STB_six_month_all_deposit_20261207_v1.csv';save(p,raw);p.chmod(stat.S_IREAD)
    save(ROOT/'data/processed/STB_six_month_all_deposit_audit_20261207_v1.csv',norm)
    save(ROOT/'data/processed/STB_six_month_all_deposit_cost_20261207_v1.csv',results)
    print(json.dumps([dict(period=r['period'],cost_pct=r['annualized_6m_all_deposit_cost_pct']) for r in results],indent=2))
if __name__=='__main__':main()
