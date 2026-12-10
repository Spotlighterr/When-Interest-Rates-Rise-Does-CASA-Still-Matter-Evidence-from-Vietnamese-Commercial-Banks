"""Acquire missing public-statement cells from retained PDF-linked OCR caches.

Keep OCR candidates separate from verified research observations. Ratios are
independent checks only, never inputs to reconstruct a supposedly reported stock.
Each run writes a new output directory. Excludes AGRB by researcher instruction.
"""
from pathlib import Path
from datetime import datetime, timezone
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse
import csv
import hashlib
import importlib.util
import json
import re

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('reconcile', ROOT/'code/55_reconcile_quantity_candidates.py')
reconcile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reconcile)
locate = reconcile.locate
BANKS = set('ABB ACB BID BVB CTG EIB HDB LPB MBB MSB NAB OCB SHB SSB STB TCB TPB VAB VCB VIB VPB'.split())


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write(path, rows):
    if not rows:
        return
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def worker(source):
    sid = source['source_id']
    meta = json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
    cache = ROOT/f'outputs/ocr_page_cache/{sid}'
    pages = []
    paths = {p.name:p for p in (ROOT/f'outputs/native_page_cache/{sid}').glob('page_*_layout_v1.json')}
    paths.update({p.name:p for p in cache.glob('page_*_layout_v1.json')})
    for path in sorted(paths.values(), key=lambda p:p.name):
        page = json.loads(path.read_text(encoding='utf-8'))
        assert page['report_sha256'] == source['report_sha256'] == meta['sha256']
        page['cache_path'] = path.relative_to(ROOT).as_posix()
        pages.append(page)
    facts = []
    units = []
    for prior in pages:
        for line in prior['lines']:
            top = min((w['y'] for w in line['words']), default=prior['image_height'])
            if top > .40*prior['image_height']:
                continue
            u = reconcile.unit_line(line['text'])
            if locate.compact(line['text']) in ('vnd', 'dongvietnam'):
                u = ('VND', 1e-6)
            if u:
                units.append((prior['pdf_page'], line['text'], u))
    for page in pages:
        text = locate.fold(page.get('text', ''))
        is_early = page['pdf_page'] <= 15
        expense_page = 'lai' in text and ('gui' in text or 'gti' in text)
        if source.get('expense_only') and not expense_page:
            continue
        if not is_early and not expense_page:
            continue
        local = [u for u in units if u[0] == page['pdf_page']]
        prior_bs = [u for u in units if page['pdf_page']-2 <= u[0] < page['pdf_page']]
        selected_unit = (local or prior_bs)[-1] if local or prior_bs else None
        for row in locate.table_rows(page):
            kind = locate.classify(row['label'])
            if kind == 'deposit_interest_expense_basis_and_scope_pending':
                variable = 'deposit_interest_expense_flow_scope_basis_unresolved'
            elif not source.get('expense_only') and is_early and kind in ('customer_deposits','total_assets','loan_balance_requires_gross_net_review','loan_loss_allowance'):
                variable = kind
            elif not source.get('expense_only') and is_early and locate.score(row['label'], ['tien gui cua cac to chuc tin dung khac']) >= .84:
                variable = 'interbank_deposits_liability_candidate'
            elif not source.get('expense_only') and is_early and locate.score(row['label'], ['tong no phai tra va von chu so huu','tong cong nguon von']) >= .83:
                variable = 'total_liabilities_equity'
            else:
                continue
            # Never choose a stock from a cashflow-change description.
            label_folded = locate.fold(row['label'])
            if any(s in label_folded for s in ('tang', 'giam', 'luu chuyen')):
                continue
            printed = [w['text'] for l in page['lines'] for w in l['words']
                if w['y']>.92*page['image_height'] and .25*page['image_width']<w['x']<.75*page['image_width'] and re.fullmatch(r'\d{1,3}',w['text'])]
            facts.append(dict(bank=source['bank'], period=source['period'], variable=variable,
                raw_current_cell=row['raw_cells'][0], raw_all_cells=json.dumps(row['raw_cells']),
                candidate_value_mn=row['values'][0]*selected_unit[2][1] if selected_unit else None,
                unit=selected_unit[2][0] if selected_unit else 'UNRESOLVED',
                unit_pdf_page=selected_unit[0] if selected_unit else '',
                unit_evidence=selected_unit[1] if selected_unit else '',
                raw_label=row['label'], pdf_page=page['pdf_page'], printed_page_candidate=';'.join(printed),
                source_id=sid, report_title=meta['report_title'], report_scope=meta['report_scope'],
                publication_date=meta.get('publication_date',''), publication_date_status=meta.get('publication_date_status','UNVERIFIED'),
                source_url=meta['source_url'], source_host_class=meta['source_host_class'],
                report_sha256=meta['sha256'], cache_path=page['cache_path'],
                column_basis='UNRESOLVED_FLOW_COLUMNS' if 'expense' in variable else 'CURRENT_COLUMN_CANDIDATE',
                row_y=row['y'], status='MACHINE_EXTRACT_REQUIRES_REVIEW',
                extraction_date_utc=datetime.now(timezone.utc).isoformat()))
    return dict(bank=source['bank'],period=source['period'],source_id=sid,cached_pages=len(pages), facts=facts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--expense-only', action='store_true')
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out = ROOT/'outputs/public_gap_collection'/stamp
    out.mkdir(parents=True)
    sources = [r for r in read(ROOT/'data/processed/public_native_source_coverage_v1.csv') if r['bank'] in BANKS]
    for source in sources:
        source['expense_only'] = args.expense_only
    results = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(worker, source) for source in sources]
        for f in as_completed(futures):
            results.append(f.result())
            if len(results)%50 == 0:
                print(f'{len(results)}/{len(sources)} reports inspected', flush=True)
    facts = [f for r in results for f in r['facts']]
    vendor_dir = max((ROOT/'outputs/vendor_intake').glob('*/staged_21_bank_panel.csv'), key=lambda p:p.stat().st_mtime)
    vendor = {(r['bank'],r['period']):r for r in read(vendor_dir)}
    checks = []
    for result in results:
        v = vendor.get((result['bank'],result['period']),{})
        assets = [f for f in result['facts'] if f['variable']=='total_assets' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        deps = [f for f in result['facts'] if f['variable']=='customer_deposits' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        for a in assets:
            for d in deps:
                observed = float(v['vendor_deposits_assets_ratio']) if v.get('vendor_deposits_assets_ratio') else None
                calculated = d['candidate_value_mn']/a['candidate_value_mn']
                agrees = observed is not None and abs(calculated-observed)<=.000055
                checks.append(dict(bank=result['bank'],period=result['period'],source_id=result['source_id'],
                    asset_page=a['pdf_page'],deposits_page=d['pdf_page'],assets_mn=a['candidate_value_mn'],
                    customer_deposits_mn=d['candidate_value_mn'],calculated_deposit_asset_ratio=calculated,
                    vendor_ratio=observed,ratio_agrees_with_rounding=agrees,
                    status='INDEPENDENT_RATIO_MATCH_REVIEW_PENDING' if agrees else 'REVIEW_PENDING'))
    write(out/'public_statement_cell_candidates.csv',facts)
    write(out/'independent_ratio_checks.csv',checks)
    write(out/'source_coverage.csv',[{k:r[k] for k in ('bank','period','source_id','cached_pages')} | {'candidate_cells':len(r['facts'])} for r in results])
    matched = {(r['bank'],r['period']) for r in checks if r['ratio_agrees_with_rounding']}
    summary=dict(output=out.relative_to(ROOT).as_posix(),reports_inspected=len(results),
        reports_with_ocr=sum(r['cached_pages']>0 for r in results),candidate_cells=len(facts),
        source_periods_with_independent_balance_ratio_match=len(matched),
        candidate_variables={k:sum(f['variable']==k for f in facts) for k in sorted({f['variable'] for f in facts})},
        verified_observations_added=0, inferred_balances_from_ratios=0)
    (out/'collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__ == '__main__':
    main()
