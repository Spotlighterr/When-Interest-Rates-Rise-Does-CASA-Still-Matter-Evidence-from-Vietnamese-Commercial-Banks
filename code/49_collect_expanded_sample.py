"""Public report discovery for the user-requested 22-bank collection scope.

Archive labels remain unverified. PDFs are sources, not extracted observations.
Existing official acquisitions take priority over disclosure mirrors. Agribank
has no equity ticker and is handled separately; AGR must never be queried.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import argparse
import csv
import hashlib
import io
import json
import time
import unicodedata

import requests
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = ROOT / 'data/raw/public_archives'
REPORTS = ROOT / 'data/raw/reports'
METADATA = ROOT / 'data/raw/metadata'
API = 'https://cafef.vn/du-lieu/Ajax/PageNew/FileBCTC.ashx'


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f'Empty output: {path}')
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def folded(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.lower())
                   if unicodedata.category(c) != 'Mn').replace('đ', 'd')


def supplement(rows):
    path = ROOT / 'data/public_22_supplemental_sources_v1.csv'
    cells = {(r['bank'], r['period']) for r in rows}
    return rows + [r for r in read_csv(path) if (r['bank'], r['period']) not in cells] if path.exists() else rows


def registry():
    old = read_csv(ROOT / 'data/bank_inventory_v3.csv')
    rows = []
    for record in old:
        code = record['bank_code']
        rows.append(dict(bank_code=code, bank_name='BVBank (Ban Viet)' if code == 'BVB'
                         else record['bank_name'], ticker=code,
                         collection_included='yes', final_panel_inclusion='PENDING_COMPARABILITY',
                         selection_basis='Original 20 commercial banks; physical branches retained',
                         notes='BVB is BVBank, not BaoViet Bank' if code == 'BVB' else ''))
    for code, name, ticker, note in [
        ('ABB', 'ABBank (An Binh Commercial Joint Stock Bank)', 'ABB', ''),
        ('AGRB', 'Agribank (Vietnam Bank for Agriculture and Rural Development)', '',
         'Internal ID only; AGR is Agriseco securities, not Agribank; quarterly coverage pending')]:
        rows.append(dict(bank_code=code, bank_name=name, ticker=ticker,
                         collection_included='yes', final_panel_inclusion='PENDING_COMPARABILITY',
                         selection_basis='User explicitly requested addition on 2026-12-04', notes=note))
    assert len(rows) == 22 and len({r['bank_code'] for r in rows}) == 22
    write_csv(ROOT / 'data/bank_collection_registry_v4.csv', rows)
    return rows


def discover(bank, year):
    response = requests.get(API, params={'Symbol': bank, 'Type': 1, 'Year': year}, timeout=(10, 25))
    response.raise_for_status()
    data = response.json()
    if data.get('Success') is not True or not isinstance(data.get('Data'), list):
        raise ValueError('Unexpected archive schema')
    digest = hashlib.sha256(response.content).hexdigest()
    stem = ARCHIVES / f'{bank}_{year}_CAFEF_{digest[:16]}'
    if not stem.with_suffix('.json').exists():
        stem.with_suffix('.json').write_bytes(response.content)
        stem.with_suffix('.metadata.json').write_text(json.dumps(dict(
            source_url=response.url, fetched_at_utc=datetime.now(timezone.utc).isoformat(),
            sha256=digest, source_host_class='issuer_disclosure_mirror',
            warning='Archive title/date/scope are candidates, not PDF-content verification'), indent=2), encoding='utf-8')
    rows = []
    for item in data['Data']:
        quarter = int(item.get('Quarter') or 0)
        if quarter not in (1, 2, 3, 4, 5) or int(item.get('Year') or 0) != year:
            continue
        title = item.get('Name') or ''
        url = item.get('Link') or ''
        if not url.startswith('https://'):
            continue
        name = folded(title)
        scope = 'consolidated' if 'hop nhat' in name else 'separate' if 'rieng' in name else 'unspecified'
        assurance = ('unaudited' if 'chua kiem toan' in name else
                     'audited' if 'kiem toan' in name else 'reviewed' if 'soat xet' in name else 'unspecified')
        period = f'{year}Q{min(quarter, 4)}'
        sid = f'{bank}_{period}_MIRROR_{hashlib.sha256(url.encode()).hexdigest()[:12]}'
        rows.append(dict(source_id=sid, bank=bank, period=period, report_scope=scope,
                         report_title=title, publication_date='', source_url=url,
                         source_host_class='issuer_disclosure_mirror', archive_url=response.url,
                         archive_sha256=digest, assurance_candidate=assurance,
                         archive_quarter=str(quarter), content_validation='PENDING'))
    return rows


def select(variants):
    known = []
    for path in sorted(METADATA.glob('*.json')):
        record = json.loads(path.read_text(encoding='utf-8'))
        if record.get('source_host_class') in ('official_bank', 'official_exchange'):
            known.append(record)
    rows = []
    for bank in [r['bank_code'] for r in registry() if r['ticker']]:
        for year in range(2019, 2025):
            for quarter in range(1, 5):
                period = f'{year}Q{quarter}'
                matching = [r for r in variants if r['bank'] == bank and r['period'] == period]
                official = [r for r in known if r.get('bank') == bank and r.get('period') == period
                            and r.get('report_scope') == 'consolidated'
                            and (REPORTS / (r['source_id'] + '.pdf')).exists()]
                if official:
                    chosen = sorted(official, key=lambda r: r['source_id'])[0]
                    rows.append({key: chosen.get(key, '') for key in variants[0]} |
                                {'content_validation': 'PDF_ACQUIRED_NOTE_REVIEW_SEPARATE'})
                elif matching:
                    chosen = max(matching, key=lambda r: (
                        {'consolidated': 2, 'separate': 1, 'unspecified': 0}[r['report_scope']],
                        {'audited': 3, 'reviewed': 2, 'unspecified': 1, 'unaudited': 0}[r['assurance_candidate']],
                        int(r['archive_quarter'] == '5')))
                    rows.append(chosen)
    rows = supplement(rows)
    write_csv(ROOT / 'data/public_22_selected_reports_v1.csv', rows)
    return rows


def acquire(source):
    sid = source['source_id']
    target = REPORTS / (sid + '.pdf')
    meta_path = METADATA / (sid + '.json')
    if target.exists():
        meta = json.loads(meta_path.read_text(encoding='utf-8'))
        assert hashlib.sha256(target.read_bytes()).hexdigest() == meta['sha256']
        return dict(source_id=sid, status='REUSED_HASH_VERIFIED', sha256=meta['sha256'])
    try:
        started = time.monotonic()
        with requests.get(source['source_url'], timeout=(10, 25), stream=True) as response:
            response.raise_for_status()
            chunks = []
            size = 0
            for chunk in response.iter_content(65536):
                size += len(chunk)
                if size > 128 * 1024 * 1024 or time.monotonic() - started > 120:
                    raise TimeoutError('Public PDF acquisition size/time limit exceeded')
                chunks.append(chunk)
            content = b''.join(chunks)
        if not content.startswith(b'%PDF-'):
            raise ValueError('Response is not a PDF')
        pages = len(PdfReader(io.BytesIO(content)).pages)
        meta = dict(source, sha256=hashlib.sha256(content).hexdigest(), bytes=len(content),
                    pdf_pages=pages, fetched_at_utc=datetime.now(timezone.utc).isoformat(),
                    resolved_url=response.url, http_status=response.status_code,
                    publication_date_status='PENDING_SOURCE_VERIFICATION')
        with target.open('xb') as stream:
            stream.write(content)
        with meta_path.open('x', encoding='utf-8') as stream:
            json.dump(meta, stream, ensure_ascii=False, indent=2)
        target.chmod(0o444)
        meta_path.chmod(0o444)
        return dict(source_id=sid, status='PDF_DOWNLOADED_NOTE_PENDING', sha256=meta['sha256'])
    except Exception as error:
        return dict(source_id=sid, status='ACQUISITION_FAILED', message=f'{type(error).__name__}: {error}')


def coverage(selected):
    agr_inventory = ROOT / 'data/AGRB_selected_reports_v1.csv'
    if agr_inventory.exists() and not any(r['bank'] == 'AGRB' for r in selected):
        selected = selected + read_csv(agr_inventory)
    rows = []
    for bank in registry():
        for year in range(2019, 2025):
            for q in range(1, 5):
                period = f'{year}Q{q}'
                source = next((r for r in selected if r['bank'] == bank['bank_code'] and r['period'] == period), {})
                acquired = bool(source and (REPORTS / (source['source_id'] + '.pdf')).exists())
                rows.append(dict(bank=bank['bank_code'], period=period,
                                 source_id=source.get('source_id', ''),
                                 report_scope_candidate=source.get('report_scope', ''),
                                 status='REPORT_FOUND_NOTE_PENDING' if acquired else 'LINK_FOUND_DOWNLOAD_PENDING' if source else 'SOURCE_SEARCH_PENDING',
                                 source_host_class=source.get('source_host_class', ''),
                                 source_url=source.get('source_url', ''),
                                 verified_observation_added='no'))
    assert len(rows) == 528
    write_csv(ROOT / 'data/processed/public_22_report_coverage_v1.csv', rows)
    print(json.dumps({b: {s: sum(r['bank'] == b and r['status'] == s for r in rows)
                         for s in sorted({r['status'] for r in rows})}
                      for b in [r['bank_code'] for r in registry()]}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--discover', action='store_true')
    parser.add_argument('--download', action='store_true')
    parser.add_argument('--bank', action='append', default=[])
    args = parser.parse_args()
    banks = registry()
    if args.discover:
        variants = []
        errors = []
        with ThreadPoolExecutor(max_workers=4) as executor:
            tasks = {executor.submit(discover, b['ticker'], year): (b['ticker'], year)
                     for b in banks if b['ticker'] for year in range(2019, 2025)}
            for task in as_completed(tasks):
                bank, year = tasks[task]
                try:
                    rows = task.result()
                    variants.extend(rows)
                    print(f'{bank} {year}: {len(rows)} archive variants', flush=True)
                except Exception as error:
                    errors.append(dict(bank=bank, year=year, error=str(error)))
        # A URL may be listed twice; retain one source ID, never overwrite raw bytes.
        variants = sorted({r['source_id']: r for r in variants}.values(), key=lambda r: (r['bank'], r['period'], r['source_id']))
        write_csv(ROOT / 'data/public_21_archive_variants_v1.csv', variants)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        (ROOT / f'logs/public_22_discovery_{stamp}.json').write_text(json.dumps(errors, indent=2), encoding='utf-8')
        selected = select(variants)
    else:
        selected = supplement(read_csv(ROOT / 'data/public_22_selected_reports_v1.csv'))
    failures = False
    if args.download:
        results = []
        jobs = [r for r in selected if not args.bank or r['bank'] in args.bank]
        with ThreadPoolExecutor(max_workers=4) as executor:
            for result in executor.map(acquire, jobs):
                results.append(result)
                print(json.dumps(result), flush=True)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        (ROOT / f'logs/public_22_acquisition_{stamp}.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
        failures = any(r['status'] == 'ACQUISITION_FAILED' for r in results)
    coverage(selected)
    return int(failures)


if __name__ == '__main__':
    raise SystemExit(main())
