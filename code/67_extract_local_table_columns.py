"""Re-extract financial rows with local table columns, retaining old outputs.

A page may contain a share-count table and an expense table with different right
edges. Infer columns from nearby rows only; never fall back to a comparative
cell when the current cell is absent. Output remains a review dataset.
"""
from pathlib import Path
from statistics import median
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import csv
import importlib.util
import json

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('collect',ROOT/'code/61_collect_public_gap_candidates.py')
collect=importlib.util.module_from_spec(spec);spec.loader.exec_module(collect)
locate=collect.locate


def local_rows(page):
    words=[w for l in page['lines'] for w in l['words']]
    if not words:return []
    tolerance=max(5,median(w['height'] for w in words)*.5)
    groups=[]
    for w in sorted(words,key=lambda w:w['y']+w['height']/2):
        mid=w['y']+w['height']/2
        if groups and abs(mid-groups[-1]['mid'])<=tolerance:
            groups[-1]['words'].append(w);groups[-1]['mid']=median(x['y']+x['height']/2 for x in groups[-1]['words'])
        else:groups.append(dict(mid=mid,words=[w]))
    result=[]
    edge_tolerance=.022*page['image_width']
    for group in groups:
        ordered=sorted(group['words'],key=lambda w:w['x'])
        cells=[(w,locate.number(w['text'])) for w in ordered if w['x']>.43*page['image_width']]
        cells=[(w,n) for w,n in cells if n is not None]
        if not cells:continue
        label=' '.join(w['text'] for w in ordered if w['x']<cells[0][0]['x']-3)
        if not locate.classify(label) and max(locate.score(label,['tien gui cua cac to chuc tin dung khac']),locate.score(label,['tong no phai tra va von chu so huu','tong cong nguon von']))<.83:continue
        nearby=[w for w in words if abs(w['y']+w['height']/2-group['mid'])<=200 and w['x']>.43*page['image_width'] and locate.number(w['text']) is not None and ('.' in w['text'] or ',' in w['text'])]
        edges=sorted(w['x']+w['width'] for w in nearby)
        clusters=[]
        for edge in edges:
            if clusters and abs(edge-median(clusters[-1]))<edge_tolerance:clusters[-1].append(edge)
            else:clusters.append([edge])
        frequent=[c for c in clusters if len(c)>=3]
        # Two recurring columns are required. A lone comparative column cannot
        # become a current-period observation, even if it is the only number.
        if len(frequent)<2:continue
        dominant=sorted(sorted(frequent,key=len,reverse=True)[:2],key=median)
        current_edge=median(dominant[0])
        current=[(w,n) for w,n in cells if abs(w['x']+w['width']-current_edge)<edge_tolerance]
        if len(current)!=1:continue
        chosen=current+[(w,n) for w,n in cells if w['x']>current[0][0]['x']+current[0][0]['width']]
        first_x=chosen[0][0]['x']
        label=' '.join(w['text'] for w in ordered if w['x']<first_x-3)
        result.append(dict(label=label,y=group['mid'],values=[n for w,n in chosen],raw_cells=[w['text'] for w,n in chosen],cell_x=[w['x'] for w,n in chosen],label_x=min(w['x'] for w in ordered)))
    return result


def worker(source):
    collect.locate.table_rows=local_rows
    return collect.worker(source)


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'outputs/public_gap_collection'/stamp;out.mkdir(parents=True)
    sources=[r for r in collect.read(ROOT/'data/processed/public_native_source_coverage_v1.csv') if r['bank'] in collect.BANKS]
    results=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(worker,s) for s in sources]):
            results.append(f.result())
            if len(results)%50==0:print(f'{len(results)}/{len(sources)} local-column reports',flush=True)
    facts=[f for r in results for f in r['facts']]
    vendor_path=max((ROOT/'outputs/vendor_intake').glob('*/staged_21_bank_panel.csv'),key=lambda p:p.stat().st_mtime)
    vendor={(r['bank'],r['period']):r for r in collect.read(vendor_path)}
    checks=[]
    for r in results:
        v=vendor.get((r['bank'],r['period']),{})
        assets=[f for f in r['facts'] if f['variable']=='total_assets' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        deps=[f for f in r['facts'] if f['variable']=='customer_deposits' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        for a in assets:
            for d in deps:
                observed=float(v['vendor_deposits_assets_ratio']) if v.get('vendor_deposits_assets_ratio') else None
                ratio=d['candidate_value_mn']/a['candidate_value_mn']
                checks.append(dict(bank=r['bank'],period=r['period'],source_id=r['source_id'],asset_page=a['pdf_page'],deposits_page=d['pdf_page'],assets_mn=a['candidate_value_mn'],customer_deposits_mn=d['candidate_value_mn'],calculated_deposit_asset_ratio=ratio,vendor_ratio=observed,ratio_agrees_with_rounding=observed is not None and abs(ratio-observed)<=.000055,status='LOCAL_COLUMNS_REVIEW_PENDING'))
    collect.write(out/'public_statement_cell_candidates.csv',facts)
    collect.write(out/'independent_ratio_checks.csv',checks)
    summary=dict(output=out.relative_to(ROOT).as_posix(),reports_inspected=len(results),candidate_cells=len(facts),source_periods_with_independent_balance_ratio_match=len({(r['bank'],r['period']) for r in checks if r['ratio_agrees_with_rounding']}),expense_candidate_cells=sum('expense' in r['variable'] for r in facts),numeric_glyph_corrections=0,verified_observations_added=0)
    (out/'collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
