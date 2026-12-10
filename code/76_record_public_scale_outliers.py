"""Resolve public-table scale outliers from original statement images."""
from pathlib import Path
import csv, json, importlib.util, stat
ROOT=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('manual',ROOT/'code/75_record_balance_completion.py')
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def main():
    source={(r['bank'],r['period']):r for r in m.read(ROOT/'data/processed/public_native_source_coverage_v1.csv')}
    facts=[('BID','2019Q1','total_assets_mn',1342938577,2,'1',''),
           ('BID','2019Q1','customer_deposits_mn',1014934561,3,'2','09'),
           ('BID','2019Q1','interbank_deposits_mn',33746022,3,'2','08'),
           ('CTG','2019Q2','total_assets_mn',1183795177,9,'7',''),
           ('CTG','2019Q2','gross_loans_mn',885535114,9,'7','7')]
    rows=[]
    for bank,period,var,value,page,printed,note in facts:
        src=source[bank,period];sid=src['source_id'];meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        image=ROOT/f'outputs/source_review/completion_20261207/pages/{sid}_p{page}.png'
        rows.append(dict(bank=bank,period=period,variable=var,raw_value=str(value),unit='VND million',
            report_scope='consolidated',source_id=sid,report_title=meta.get('report_title',''),
            publication_date=meta.get('publication_date',''),publication_date_status='UNVERIFIED' if not meta.get('publication_date') else 'SOURCE_METADATA',
            pdf_page=page,printed_page=printed,note=note,source_url=src['source_url'],
            report_sha256=m.sha(ROOT/f'data/raw/reports/{sid}.pdf'),image_path=image.relative_to(ROOT).as_posix(),image_sha256=m.sha(image),
            extraction_date='2026-12-07',transformation='Grouping separators removed from manually read integer; no numeric digit changes',
            correction='Independent source observation; do not divide or otherwise repair erroneous aggregator figures'))
    p=ROOT/'data/raw/extracts/public_scale_outlier_review_20261207_v1.csv';m.save(p,rows);p.chmod(stat.S_IREAD)
    m.save(ROOT/'data/processed/public_scale_outlier_review_20261207_v1.csv',[dict(r,value_vnd_mn=r['raw_value'],normalization='identity') for r in rows])
    print(json.dumps(dict(additional_source_read_cells=len(rows))))
if __name__=='__main__':main()
