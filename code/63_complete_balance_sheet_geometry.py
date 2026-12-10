"""Fill missing first-12-page OCR geometry for the 21-bank source inventory.

Existing PDF/native/OCR caches are retained. This is document acquisition only,
not verification of amounts or final admission of observations to the panel.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import csv
import importlib.util
import json

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ocr',ROOT/'code/53_ocr_public_statements.py')
ocr=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ocr)


def worker(job):
    return ocr.worker(job)


def main():
    with (ROOT/'data/processed/public_native_source_coverage_v1.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    jobs=[]
    for r in rows:
        if r['bank']=='AGRB':
            continue
        dirs=[ROOT/f'outputs/{kind}_page_cache/{r["source_id"]}' for kind in ('ocr','native')]
        pages={p.name for d in dirs for p in d.glob('page_*_layout_v1.json') if int(p.name.split('_')[1])<=12}
        if len(pages)<min(8,int(r['pdf_pages'])):
            jobs.append(dict(r,limit=12))
    jobs.sort(key=lambda r:(r['period'][:4]!='2020',r['period'] not in ('2022Q2','2022Q3'),r['bank'],r['period']))
    print(f'{len(jobs)} documents need balance-sheet geometry',flush=True)
    results=[]
    errors=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        futures={pool.submit(worker,j):j['source_id'] for j in jobs}
        for f in as_completed(futures):
            try:
                r=f.result();results.append(r)
                print(f'{len(results)}/{len(jobs)} {r["source_id"]}: {r["pages"]} pages',flush=True)
            except Exception as e:
                errors.append(dict(source_id=futures[f],error=f'{type(e).__name__}: {e}'))
                print(json.dumps(errors[-1]),flush=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    (ROOT/f'logs/balance_sheet_geometry_{stamp}.json').write_text(json.dumps(dict(completed=results,errors=errors),indent=2),encoding='utf-8')
    print(json.dumps(dict(completed=len(results),errors=len(errors),numeric_values_verified=0)),flush=True)
    return bool(errors)


if __name__=='__main__':
    raise SystemExit(main())
