"""Audited MB annual expenses and independent confirmation of earlier stocks."""
import csv,hashlib,json
from datetime import datetime,timezone
from transcription import ROOT,record_images


def main():
    for year,sid,page,printed,amount in [
        (2022,'MBB_2022Q4_AUDITED_PUBLISHER',63,59,10889240),
        (2023,'MBB_2023Q4_AUDITED_BROKER',65,61,20827140)]:
        record_images(sid,[('deposit_expense_annual_mn',f'({amount:,})','Trả lãi tiền gửi',page,printed,'28')],
                      f'MBB_audited_expense_{year}Q4')
    selected={}
    for p in (ROOT/'data/processed').glob('*pilot_values_v1.csv'):
        for r in csv.DictReader(p.open(encoding='utf-8-sig',newline='')):
            selected[r['bank'],r['period'],r['variable']]=r
    checks=[]
    def add(period,sid,page,printed,note,var,value,column):
        chosen=selected['MBB',period,var];assert int(chosen['value_vnd_mn'])==value,(period,var)
        m=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png';assert image.exists()
        checks.append(dict(bank='MBB',period=period,variable=var,raw_value=f'{value:,}',raw_unit='VND million',
            report_scope='consolidated',source_id=sid,source_report_period=m['period'],source_column=column,
            report_title=m['report_title'],publication_date=m['publication_date'],source_url=m['source_url'],
            report_sha256=m['sha256'],pdf_page=page,printed_page=printed,note=note,
            reviewed_image=image.relative_to(ROOT).as_posix(),reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
            extraction_date_utc=datetime.now(timezone.utc).isoformat(),transformation='none',
            selected_value_vnd_mn=value,selected_source_id=chosen['source_id'],difference_vnd_mn=0,
            selection_reason='Audited consolidated report independently confirms selected value; raw primary observation preserved'))
    variables=['demand_deposits_mn','term_deposits_mn','special_deposits_mn','margin_deposits_mn',
               'customer_deposits_mn','corporate_deposits_mn','individual_deposits_mn']
    for period,values,column in [
        ('2023Q4',[216092296,339421432,3263844,8755005,567532577,238813451,328719126],'current period'),
        ('2022Q4',[166971567,263452170,2827115,10354786,443605638,198871976,244733662],'prior year-end comparative')]:
        assert sum(values[:4])==values[4] and sum(values[5:])==values[4]
        for var,value in zip(variables,values):add(period,'MBB_2023Q4_AUDITED_BROKER',60,56,'22',var,value,column)
    for period,assets,loans,column in [
        ('2022Q4',728532373,460574482,'current period'),
        ('2021Q4',607140419,363554778,'prior year-end comparative')]:
        for var,value in [('total_assets_mn',assets),('gross_loans_mn',loans)]:
            add(period,'MBB_2022Q4_AUDITED_PUBLISHER',10,6,'B02 / note 10',var,value,column)
    for var,value in [('total_assets_mn',944953640),('gross_loans_mn',611048830)]:
        add('2023Q4','MBB_2023Q4_AUDITED_BROKER',10,6,'B02 / note 10',var,value,'current period')
    add('2021Q4','MBB_2022Q4_AUDITED_PUBLISHER',63,59,'28','deposit_expense_annual_mn',9031967,'prior-year annual comparative')
    target=ROOT/'data/raw/version_checks/MBB_audited_value_crosschecks_v1.csv'
    if target.exists():
        old=list(csv.DictReader(target.open(encoding='utf-8-sig',newline='')))
        keys=['period','variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[str(r[k]) for k in keys] for r in checks]==[[r[k] for k in keys] for r in old]
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=checks[0]);w.writeheader();w.writerows(checks)
        target.chmod(0o444)
    print(json.dumps(dict(new_main_lines=2,independent_audited_crosschecks=len(checks))))


if __name__=='__main__':main()
