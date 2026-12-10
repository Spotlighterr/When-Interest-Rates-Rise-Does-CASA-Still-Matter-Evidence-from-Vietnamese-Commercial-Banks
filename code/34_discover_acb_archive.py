"""Read ACB's public IR listing API, retaining issuer dates as candidates only.

The bank migrated older posts in April 2023; CMS timestamps do not establish
original publication dates. Selected report contents must still be checked.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json, requests

ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = 'https://acb.com.vn/api/front/v1/posts'
# Explicitly selected consolidated statements; reviewed H1 and audited FY first.
SELECTION = {
    972: [(6441, '2020Q4', 'ANNUAL_COMBINED')],
    973: [(5128, '2021Q2', 'REVIEWED'), (5136, '2021Q3', 'QUARTER'), (5345, '2021Q4', 'AUDITED')],
    974: [(5180, '2022Q1', 'QUARTER'), (5210, '2022Q2', 'REVIEWED'),
          (5233, '2022Q3', 'QUARTER'), (5267, '2022Q4', 'AUDITED')],
    1291: [(6373, '2023Q1', 'QUARTER'), (7017, '2023Q2', 'REVIEWED'),
           (7400, '2023Q3', 'QUARTER'), (7960, '2023Q4', 'AUDITED')],
    1396: [(8445, '2024Q1', 'QUARTER'), (9230, '2024Q2', 'REVIEWED'),
           (9482, '2024Q3', 'QUARTER'), (9881, '2024Q4', 'AUDITED')],
}


def main():
    folder = ROOT/'data/raw/public_archives'; folder.mkdir(exist_ok=True)
    rows = []
    for category, choices in SELECTION.items():
        response = requests.get(ENDPOINT, params={'search[categories.category_id:is]': category,
                                'limit': 100, 'page': 1}, timeout=(10,20))
        response.raise_for_status(); payload = response.json()
        assert payload['meta']['last_page'] == 1
        sha = hashlib.sha256(response.content).hexdigest()
        raw = folder/f'ACB_VAS_{category}_{sha[:16]}.json'
        if not raw.exists():
            raw.write_bytes(response.content); raw.chmod(0o444)
            meta = raw.with_suffix('.metadata.json')
            meta.write_text(json.dumps(dict(url=response.url, sha256=sha,
                            downloaded_at_utc=datetime.now(timezone.utc).isoformat()), indent=2), encoding='utf-8')
            meta.chmod(0o444)
        items = {p['id']: p for p in payload['data']}
        for ident, period, variant in choices:
            post = items[ident]
            title = post['title']; url = post['featured_image']['path']
            assert 'acb.com.vn/acbwebsite/files/' in url and url.lower().endswith('.pdf')
            rows.append(dict(source_id=f'ACB_{period}_OFFICIAL_{variant}',bank='ACB',period=period,
                report_scope='consolidated',report_title=title,publication_date='',source_url=url,
                source_host_class='official_bank',
                official_landing_url=f'https://acb.com.vn/nha-dau-tu/bao-cao-tai-chinh-{period[:4]}',
                publication_date_evidence='Original publication date unresolved; CMS migration/date is not treated as original disclosure',
                archive_listing_date=post.get('published_start') or post.get('created_at') or '',
                archive_json_sha256=sha,archive_json=raw.relative_to(ROOT).as_posix(),
                assurance_variant=variant))
    target = ROOT/'data/ACB_official_archive_inventory_v1.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(dict(selected_reports=len(rows),missing_periods=['2020Q1','2020Q2','2020Q3','2021Q1'])))


if __name__ == '__main__':
    main()
