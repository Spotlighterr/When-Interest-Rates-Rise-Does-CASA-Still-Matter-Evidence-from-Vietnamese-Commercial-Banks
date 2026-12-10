"""Retrieve public VPBank document listings using the site's categoryPath filter."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urljoin
import csv,hashlib,json,re,unicodedata,requests

ROOT=Path(__file__).resolve().parents[1]
BASE='https://www.vpbank.com.vn'


def main():
    folder=ROOT/'data/raw/public_archives';folder.mkdir(exist_ok=True)
    rows=[]
    for year in range(2020,2025):
        params=dict(categoryPath=f'/quan-he-nha-dau-tu/bao-cao-tai-chinh/vas/{year}',lang='vi',pageSize=20)
        response=requests.get(BASE+'/uiux-api/api/document',params=params,timeout=30);response.raise_for_status();payload=response.json()
        assert payload['total']<=20, 'Implement pagination before proceeding'
        digest=hashlib.sha256(response.content).hexdigest();raw=folder/f'VPB_VAS_{year}_{digest[:16]}.json'
        if not raw.exists():
            raw.write_bytes(response.content);raw.chmod(0o444)
            meta=raw.with_suffix('.metadata.json');meta.write_text(json.dumps(dict(url=response.url,sha256=digest,downloaded_at_utc=datetime.now(timezone.utc).isoformat()),indent=2),encoding='utf-8');meta.chmod(0o444)
        for item in payload['data']:
            title=item['title'];clean=''.join(c for c in unicodedata.normalize('NFD',title) if unicodedata.category(c)!='Mn').lower()
            quarter_match=re.search(r'quy\s*([1-4])',clean)
            if quarter_match:quarter=int(quarter_match[1]);variant='QUARTER'
            elif any(t in clean for t in ['giua nien','soat xet','6 thang']):quarter=2;variant='REVIEWED'
            elif 'kiem toan' in clean:quarter=4;variant='AUDITED'
            else:raise ValueError('Ambiguous title: '+title)
            docs=[d for d in item['itemList'] if 'hop nhat' in ''.join(c for c in unicodedata.normalize('NFD',d['title']) if unicodedata.category(c)!='Mn').lower()]
            docs=[d for d in docs if d['url'].lower().endswith('.pdf')]
            if not docs:continue
            docs.sort(key=lambda d:('tra cứu' not in d['title'].lower(),d.get('orderIndex',0)))
            doc=docs[0]
            rows.append(dict(source_id=f'VPB_{year}Q{quarter}_OFFICIAL_{variant}',bank='VPB',period=f'{year}Q{quarter}',report_scope='consolidated',
              report_title=title,publication_date=item['publishDate'][:10],source_url=urljoin(BASE,doc['url']),
              source_host_class='official_bank',official_landing_url=urljoin(BASE,item['path']),
              publication_date_evidence=f"Official API publishDate {item['publishDate']}; archive {raw.relative_to(ROOT).as_posix()}",
              archive_json_sha256=digest,assurance_variant=variant))
    assert len({r['period'] for r in rows})==20
    with (ROOT/'data/VPB_official_archive_inventory_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(dict(report_candidates=len(rows),distinct_quarters=len({r['period'] for r in rows}))))


if __name__=='__main__':main()
