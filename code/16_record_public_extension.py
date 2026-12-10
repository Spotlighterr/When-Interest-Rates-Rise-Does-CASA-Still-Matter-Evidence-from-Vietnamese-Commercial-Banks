"""Record source-page values visually checked during the public-source expansion.

Raw originals never overwritten; missing categories are not inferred as zero.
"""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]
CATEGORIES=['demand_deposits_mn','term_deposits_mn','special_deposits_mn','margin_deposits_mn','customer_deposits_mn']
LABELS={'demand_deposits_mn':'Tiền gửi không kỳ hạn','term_deposits_mn':'Tiền gửi có kỳ hạn',
 'special_deposits_mn':'Tiền gửi vốn chuyên dùng','margin_deposits_mn':'Tiền ký quỹ',
 'customer_deposits_mn':'Tổng tiền gửi khách hàng','corporate_deposits_mn':'Tiền gửi TCKT',
 'individual_deposits_mn':'Tiền gửi cá nhân','household_individual_deposits_mn':'Hộ kinh doanh, cá nhân',
 'interbank_deposits_mn':'Tiền gửi TCTD khác; không gồm khoản vay'}


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def write(path,rows,mode='w'):
    with path.open(mode,encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


def main():
    specs=[]
    # Exact values below were read from the retained page images, not accepted OCR.
    for q,values in {
     1:['71.852.625','161.129.722','1.964.394','5.790.384','240.737.125','115.450.504','125.286.621'],
     2:['83.934.685','165.734.341','1.781.000','5.928.847','257.378.873','125.113.890','132.264.983'],
     3:['90.177.259','167.626.626','4.409.136','6.976.307','269.189.328','131.075.371','138.113.957'],
     4:['115.194.453','183.647.782','5.049.715','7.068.404','310.960.354','164.756.442','146.203.912']}.items():
        sid=f'MBB_2020Q{q}_YEARPATH_MIRROR'
        for v,raw in zip(CATEGORIES+['corporate_deposits_mn','individual_deposits_mn'],values):
            specs.append((sid,v,raw,34,26,'III.15' if q==1 else 'III.16','quarter_end_stock'))
    for q,page,printed,note,values in [
     (1,42,40,'18',['25.243.196','189.386.938','484.197','601.431','215.715.762']),
     (2,43,41,'18',['28.040.161','208.211.434','36.575','488.544','236.776.714','144.907.866']),
     (3,44,42,'18',['37.173.180','203.896.702','35.593','552.487','241.657.962','134.420.806']),
     (4,45,43,'19',['35.489.592','197.028.362','39.290','870.709','233.427.953','121.299.803'])]:
        for v,raw in zip(CATEGORIES+['household_individual_deposits_mn'],values):
            specs.append((f'VPB_2020Q{q}_YEARPATH_MIRROR',v,raw,page,printed,note,'quarter_end_stock'))
    for q,page,values in [
     (2,42,['81.424.095','163.861.847','4.571.327','249.857.269','16.726.745']),
     (3,41,['93.825.733','155.146.949','3.599.797','252.572.479','16.856.490']),
     (4,42,['122.972.489','149.420.224','5.065.938','277.458.651','21.232.089'])]:
        for v,raw in zip(['demand_deposits_mn','term_deposits_mn','margin_deposits_mn','customer_deposits_mn','interbank_deposits_mn'],values):
            specs.append((f'TCB_2020Q{q}_YEARPATH_MIRROR',v,raw,page,39,'17' if v=='interbank_deposits_mn' else '18','quarter_end_stock'))
    sid='MBB_2022Q2_YEARPATH_MIRROR'
    for v,raw in zip(CATEGORIES+['corporate_deposits_mn','individual_deposits_mn'],
      ['166.353.328','216.469.096','4.506.415','9.580.954','396.909.793','178.422.385','218.487.408']):
        specs.append((sid,v,raw,41,33,'III.17','quarter_end_stock'))
    for v,raw,label in [('interbank_demand_vnd_mn','319.555','Tiền gửi không kỳ hạn TCTD khác VND'),
     ('interbank_demand_fx_mn','53.348','Tiền gửi không kỳ hạn TCTD khác ngoại tệ'),
     ('interbank_term_vnd_mn','21.640.000','Tiền gửi có kỳ hạn TCTD khác VND'),
     ('interbank_term_fx_mn','837.900','Tiền gửi có kỳ hạn TCTD khác ngoại tệ')]:
        LABELS[v]=label;specs.append((sid,v,raw,40,32,'III.16','quarter_end_stock'))
    LABELS.update(total_assets_mn='TỔNG TÀI SẢN CÓ',gross_loans_mn='Cho vay khách hàng trước dự phòng',deposit_expense_ytd_mn='Chi lãi tiền gửi')
    specs.extend([(sid,'total_assets_mn','658.274.396',3,'unnumbered first balance-sheet page','B02a/TCTD-HN','quarter_end_stock'),
      (sid,'gross_loans_mn','415.456.939',3,'unnumbered first balance-sheet page','III.5','quarter_end_stock'),
      (sid,'deposit_expense_ytd_mn','(4.678.577)',44,36,'IV.1','ytd')])
    rows=[]
    for sid,variable,value,page,printed,note,basis in specs:
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png'
        assert image.exists()
        year=int(meta['period'][:4]);quarter=int(meta['period'][-1]);end={1:'03-31',2:'06-30',3:'09-30',4:'12-31'}[quarter]
        rows.append(dict(bank=meta['bank'],period=meta['period'],variable=variable,raw_value=value,
          raw_unit='VND million',raw_source_label=LABELS[variable],report_scope='consolidated',flow_basis=basis,
          expense_scope='unknown' if basis=='ytd' else '',source_id=sid,
          report_title=f"{meta['bank']} consolidated financial statements for period ended {year}-{end}",
          report_period_end=f'{year}-{end}',publication_date='',publication_date_status='UNVERIFIED',
          note=note,printed_page=printed,pdf_page=page,source_url=meta['source_url'],
          source_host_class='publisher_statement_mirror',report_sha256=meta['sha256'],
          reviewed_image=image.relative_to(ROOT).as_posix(),reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
          extraction_date_utc=datetime.now(timezone.utc).isoformat(),extraction_method='Visual page-image review; text/OCR discovery only',
          transformation='none',verification_status='VALUE_VERIFIED_PUBLICATION_OFFICIAL_EQUIVALENCE_AND_EXPENSE_SCOPE_PENDING'))
    target=ROOT/'data/raw/extracts/PUBLIC_pilot_extension_transcription_v1.csv'
    if target.exists():
        old=read(target);keys=['source_id','variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[str(r[k]) for k in keys] for r in rows]==[[str(r[k]) for k in keys] for r in old]
        rows=old
    else:write(target,rows,'x');target.chmod(0o444)
    normalized=[dict(r,value_vnd_mn=int(r['raw_value'].replace('.','').strip('()')),
      transformation='Remove thousands dots; parentheses converted to positive expense magnitude where present') for r in rows]
    by_period={}
    for r in normalized:by_period.setdefault((r['bank'],r['period']),{})[r['variable']]=r['value_vnd_mn']
    for key,v in by_period.items():
        fields=CATEGORIES[:4] if key[0]!='TCB' else ['demand_deposits_mn','term_deposits_mn','margin_deposits_mn']
        assert sum(v[k] for k in fields)==v['customer_deposits_mn'],key
        if key[0]=='MBB':assert v['corporate_deposits_mn']+v['individual_deposits_mn']==v['customer_deposits_mn']
    write(ROOT/'data/processed/PUBLIC_extension_pilot_values_v1.csv',normalized)
    print(json.dumps(dict(new_raw_lines=len(rows),new_bank_quarters=len(by_period),three_baselines_supported=True)))


if __name__=='__main__':main()
