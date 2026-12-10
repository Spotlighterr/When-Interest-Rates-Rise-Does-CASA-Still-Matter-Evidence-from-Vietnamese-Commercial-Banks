"""Use the public document-list endpoint used by TCB's investor website.

Archive listing dates can be publication dates rather than report-end dates.
Titles are used to distinguish 3M/6M/9M/FY; every PDF still needs content review.
"""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urljoin
import csv,json,hashlib,re,requests

ROOT=Path(__file__).resolve().parents[1]
LANDING='https://techcombank.com/en/investors/financial-information/financial-statements-vas'
ENDPOINT='https://techcombank.com/graphql/execute.json/techcombank/viewDocumentList%3BcfPath%3D/content/dam/techcombank/master-data/en/list-view-document/financial-statements-vas/'


def main():
    response=requests.get(ENDPOINT,timeout=30);response.raise_for_status();payload=response.json()
    digest=hashlib.sha256(response.content).hexdigest()
    folder=ROOT/'data/raw/public_archives';folder.mkdir(exist_ok=True)
    raw=folder/f'TCB_VAS_{digest[:16]}.json'
    if not raw.exists():
        raw.write_bytes(response.content);raw.chmod(0o444)
        meta=dict(url=ENDPOINT,landing=LANDING,sha256=digest,downloaded_at_utc=datetime.now(timezone.utc).isoformat())
        m=raw.with_suffix('.metadata.json');m.write_text(json.dumps(meta,indent=2),encoding='utf-8');m.chmod(0o444)
    choices={}
    for item in payload['data']['listViewDocumentFragmentList']['items']:
        title=item['categoryTitle']['plaintext'] or ''
        year=int(item['date'][:4]);lower=title.lower()
        if not 2020<=year<=2024:continue
        if '3m' in lower:quarter=1
        elif any(t in lower for t in ['6m','1h','half-year','half year']):quarter=2
        elif '9m' in lower:quarter=3
        elif 'fy' in lower or 'year ended' in lower:quarter=4
        else:raise ValueError('Ambiguous reporting period: '+title)
        docs=[d for d in item['documentItems'] if 'consolidated' in (d.get('documentTitle',{}).get('plaintext') or '').lower()]
        pdfs=[d for d in docs if ((d.get('documentPath')or{}).get('_path')or'').lower().endswith('.pdf')]
        if not pdfs:continue
        pdfs.sort(key=lambda d:'searchable' in d['documentTitle']['plaintext'].lower(),reverse=True)
        selected=pdfs[0];url=urljoin(LANDING,selected['documentPath']['_path'])
        # A mislabelled separate-statement path is not accepted as consolidated.
        if '_sepa_' in url.lower():raise ValueError('Consolidated label points to separate report')
        priority=2 if 'audited' in lower else 1 if 'reviewed' in lower else 0
        dates=re.findall(r'(\d{2})/(\d{2})/(\d{4})',title)
        publication='-'.join(reversed(dates[-1])) if dates else ''
        row=dict(source_id=f'TCB_{year}Q{quarter}_OFFICIAL_ARCHIVE',bank='TCB',period=f'{year}Q{quarter}',report_scope='consolidated',
          report_title=title,publication_date=publication,source_url=url,source_host_class='official_bank',
          official_landing_url=LANDING,publication_date_evidence=f'Public archive title: {title}; immutable JSON {raw.relative_to(ROOT).as_posix()}',
          archive_listing_date=item['date'],assurance_priority=priority,archive_json_sha256=digest)
        key=year,quarter
        if key not in choices or priority>choices[key]['assurance_priority']:choices[key]=row
    rows=[choices[k] for k in sorted(choices)]
    assert len(rows)==20
    target=ROOT/'data/TCB_official_archive_inventory_v1.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    print(json.dumps(dict(official_quarterly_candidates=len(rows),years=[2020,2024],archive_sha256=digest)))


if __name__=='__main__':main()
