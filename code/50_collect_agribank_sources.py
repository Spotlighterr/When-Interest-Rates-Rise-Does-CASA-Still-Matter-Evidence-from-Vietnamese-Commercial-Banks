"""Discover Agribank's official statements without confusing it with AGR.

Bundled/separate documents are retained as sources, never merged into the main
consolidated panel. Archive dates are labelled candidates, not verified release dates.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import re
from urllib.parse import urljoin

import requests
from lxml import html

spec = importlib.util.spec_from_file_location('expanded', __file__.replace('50_collect_agribank_sources.py', '49_collect_expanded_sample.py'))
expanded = importlib.util.module_from_spec(spec)
spec.loader.exec_module(expanded)
ROOT = expanded.ROOT
BASE = 'https://www.agribank.com.vn'
ARCHIVE = BASE + '/wcm/connect/agbank/ve-agribank/cong-bo-thong-tin/bao-cao-tai-chinh'
COMPONENT = 'f5e1b63a-891f-4706-ad45-047790fd40d4'
OFFERINGS = [
    BASE + '/wcm/connect/AGBank/ve-agribank/tin-tuc/tin-ve-agribank/agribank-thong-bao/chao-ban-trai-phieu-2024?cmpntid=4609e0f6-4eae-4d19-b071-2eb05022c487&source=library&srv=cmpnt',
    BASE + '/wcm/connect/AGBank/ve-agribank/tin-tuc/tin-ve-agribank/agribank-thong-bao/Agribank-cong-bo-thong-tin-phat-hanh-trai-phieu-nam-2020?cmpntid=4609e0f6-4eae-4d19-b071-2eb05022c487&source=library&srv=cmpnt']


def discover(url):
    response = requests.get(url, timeout=(10, 30))
    response.raise_for_status()
    digest = hashlib.sha256(response.content).hexdigest()
    path = ROOT / f'data/raw/public_archives/AGRB_{digest[:16]}.html'
    if not path.exists():
        path.write_bytes(response.content)
        path.with_suffix('.metadata.json').write_text(json.dumps(dict(
            source_url=url, sha256=digest, fetched_at_utc=datetime.now(timezone.utc).isoformat()), indent=2), encoding='utf-8')
    tree = html.fromstring(response.content.decode('utf-8'))
    rows = []
    for anchor in tree.xpath('//a[@href]'):
        title = ' '.join(anchor.text_content().split())
        name = expanded.folded(title)
        link = urljoin(url, anchor.get('href'))
        if 'bao cao tai chinh' not in name or not re.search(r'20(?:19|2[0-4])', name):
            continue
        if '.pdf' not in link.lower():
            continue
        year = int(re.search(r'20(?:19|2[0-4])', name)[0])
        qmatch = re.search(r'quy\s*(iii|ii|iv|i|[1-4])\b', name)
        quarter = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4}.get(qmatch[1], int(qmatch[1]) if qmatch and qmatch[1].isdigit() else 0) if qmatch else 0
        if not quarter:
            quarter = 2 if ('giua nien do' in name or '6 thang' in name) else 4
        scope = 'consolidated' if 'hop nhat' in name else 'separate' if 'rieng' in name else 'mixed_or_unspecified'
        date = re.search(r'\((\d{1,2})/(\d{1,2})/(\d{4})\)', title)
        pub = f'{date[3]}-{int(date[2]):02d}-{int(date[1]):02d}' if date else ''
        period = f'{year}Q{quarter}'
        sid = f'AGRB_{period}_OFFICIAL_{hashlib.sha256(link.encode()).hexdigest()[:12]}'
        rows.append(dict(source_id=sid, bank='AGRB', period=period, report_scope=scope,
                         report_title=title, publication_date=pub, source_url=link,
                         source_host_class='official_bank', archive_url=url,
                         archive_sha256=digest, assurance_candidate='PENDING',
                         archive_quarter=str(quarter), content_validation='PENDING',
                         summary_only='yes' if 'tom tat' in name else 'no',
                         publication_date_evidence='Date in archive link title; not independently verified'))
    return rows


def main():
    urls = [ARCHIVE + f'?WCM_PI=1&WCM_Page.{COMPONENT}={page}&cmpntid={COMPONENT}&source=library&srv=cmpnt'
            for page in range(1, 5)] + OFFERINGS
    variants = []
    errors = []
    for url in urls:
        try:
            rows = discover(url)
            variants.extend(rows)
            print(f'{len(rows)} official report links', flush=True)
        except Exception as error:
            errors.append(dict(url=url, error=str(error)))
    variants = sorted({r['source_id']: r for r in variants}.values(), key=lambda r: (r['period'], r['source_id']))
    expanded.write_csv(ROOT / 'data/AGRB_official_archive_inventory_v1.csv', variants)
    selected = []
    for period in sorted({r['period'] for r in variants}):
        choices = [r for r in variants if r['period'] == period]
        chosen = max(choices, key=lambda r: (r['summary_only'] == 'no',
                      {'consolidated': 2, 'mixed_or_unspecified': 1, 'separate': 0}[r['report_scope']]))
        selected.append(chosen)
    expanded.write_csv(ROOT / 'data/AGRB_selected_reports_v1.csv', selected)
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(expanded.acquire, selected))
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    (ROOT / f'logs/AGRB_public_acquisition_{stamp}.json').write_text(
        json.dumps(dict(results=results, discovery_errors=errors), indent=2), encoding='utf-8')
    print(json.dumps(dict(variants=len(variants), selected=len(selected), results=results,
                         discovery_errors=errors), indent=2), flush=True)
    all_selected = expanded.read_csv(ROOT / 'data/public_22_selected_reports_v1.csv')
    expanded.coverage(all_selected + selected)
    return int(bool(errors) or any(r['status'] == 'ACQUISITION_FAILED' for r in results))


if __name__ == '__main__':
    raise SystemExit(main())
