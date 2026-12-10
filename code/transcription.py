"""Shared writer for manually verified page-image values; raw output immutable."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]


def record_images(sid,specs,stem,publication_date='',publication_status='UNVERIFIED',observation_period=None):
    meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
    report_period=meta['period'];period=observation_period or report_period
    end={1:'03-31',2:'06-30',3:'09-30',4:'12-31'}[int(report_period[-1])]
    if observation_period:
        assert period[-2:]=='Q4' and int(period[:4])==int(report_period[:4])-1
    rows=[]
    for var,value,label,page,printed,note in specs:
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png';assert image.exists()
        basis='annual_total' if var.endswith('_annual_mn') else 'ytd' if var.endswith('_ytd_mn') else 'quarter_end_stock'
        rows.append(dict(bank=meta['bank'],period=period,variable=var,raw_value=value,raw_unit='VND million',
          raw_source_label=label,report_scope='consolidated',flow_basis=basis,expense_scope='unknown' if 'expense' in var else '',
          source_id=sid,report_title=meta['report_title'],report_period_end=f'{report_period[:4]}-{end}',
          source_report_period=report_period,source_column=('prior-year annual comparative' if basis=='annual_total' else 'prior year-end comparative') if observation_period else 'current period',
          publication_date=publication_date,publication_date_status=publication_status,
          note=note,printed_page=printed,pdf_page=page,source_url=meta['source_url'],source_host_class=meta['source_host_class'],
          report_sha256=meta['sha256'],reviewed_image=image.relative_to(ROOT).as_posix(),
          reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),extraction_date_utc=datetime.now(timezone.utc).isoformat(),
          extraction_method='manual visual check of retained original PDF page image',transformation='none',
          verification_status='VALUE_VERIFIED_COUNTERPARTY_SCOPE_UNRESOLVED_FOR_EXPENSE'))
    target=ROOT/f'data/raw/extracts/{stem}_transcription_v1.csv'
    if target.exists():
        with target.open(encoding='utf-8-sig',newline='') as f:old=list(csv.DictReader(f))
        keys=['period','variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[str(r[k]) for k in keys] for r in rows]==[[r[k] for k in keys] for r in old];rows=old
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        target.chmod(0o444)
    norm=[dict(r,value_vnd_mn=int(r['raw_value'].replace('.','').replace(',','').strip('()')),
      transformation='remove thousands separators; parentheses converted to positive expense magnitude if present') for r in rows]
    with (ROOT/f'data/processed/{stem}_pilot_values_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=norm[0]);w.writeheader();w.writerows(norm)
    return norm
