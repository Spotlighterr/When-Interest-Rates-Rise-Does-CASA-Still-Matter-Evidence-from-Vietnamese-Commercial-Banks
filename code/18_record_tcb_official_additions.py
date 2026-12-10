"""Image-reviewed official Q1 2020 baseline and year-end 2024 stock values."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]


def main():
    rows=[]
    blocks=[('TCB_2020Q1_OFFICIAL_ARCHIVE',40,38,[
      ('demand_deposits_mn','72,172,295','Current deposits','18'),
      ('term_deposits_mn','159,368,455','Term deposits','18'),
      ('margin_deposits_mn','3,558,042','Marginal deposits','18'),
      ('customer_deposits_mn','235,098,792','Total deposits from customers','18'),
      ('interbank_deposits_mn','36,325,273','Deposits from financial institutions and CIs excluding borrowings','17')]),
     ('TCB_2024Q4_OFFICIAL_ARCHIVE',54,52,[
      ('demand_deposits_mn','191,719,796','Current accounts','18.1'),
      ('term_deposits_mn','334,149,944','Term deposits','18.1'),
      ('margin_deposits_mn','7,522,610','Margin deposits','18.1'),
      ('customer_deposits_mn','533,392,350','Total deposits from customers','18.1'),
      ('corporate_deposits_mn','173,932,674','Deposits from organizations','18.2'),
      ('individual_deposits_mn','359,459,676','Deposits from individuals','18.2')])]
    for sid,page,printed,specs in blocks:
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png';assert image.exists()
        for var,value,label,note in specs:
            rows.append(dict(bank='TCB',period=meta['period'],variable=var,raw_value=value,raw_unit='VND million',
              raw_source_label=label,report_scope='consolidated',flow_basis='quarter_end_stock',expense_scope='',
              source_id=sid,report_title=meta['report_title'],report_period_end='2020-03-31' if '2020Q1' in sid else '2024-12-31',
              publication_date=meta['publication_date'],publication_date_status='VERIFIED_OFFICIAL_ARCHIVE_TITLE',
              note=note,printed_page=printed,pdf_page=page,source_url=meta['source_url'],source_host_class='official_bank',
              report_sha256=meta['sha256'],reviewed_image=image.relative_to(ROOT).as_posix(),
              reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),extraction_date_utc=datetime.now(timezone.utc).isoformat(),
              extraction_method='visual review against original PDF page image',transformation='none',
              verification_status='VALUE_IMAGE_AND_OFFICIAL_ARCHIVE_PUBLICATION_VERIFIED'))
    target=ROOT/'data/raw/extracts/TCB_official_additions_transcription_v1.csv'
    if target.exists():
        with target.open(encoding='utf-8-sig',newline='') as f:old=list(csv.DictReader(f))
        keys=['source_id','variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[r[k] for k in keys] for r in rows]==[[r[k] for k in keys] for r in old];rows=old
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        target.chmod(0o444)
    norm=[dict(r,value_vnd_mn=int(r['raw_value'].replace(',','')),transformation='remove comma thousands separators') for r in rows]
    with (ROOT/'data/processed/TCB_official_additions_pilot_values_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=norm[0]);w.writeheader();w.writerows(norm)
    print(json.dumps(dict(new_raw_lines=len(rows),new_quarters=2,publication_dates_verified=True)))


if __name__=='__main__':main()
