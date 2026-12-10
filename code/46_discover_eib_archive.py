"""Retain and parse Eximbank's public server-rendered historical report archive."""
from pathlib import Path
from datetime import datetime, timezone
import csv,hashlib,json,re,unicodedata
import requests

ROOT=Path(__file__).resolve().parents[1]
URL='https://eximbank.com.vn/bao-cao-tai-chinh/bao-cao-tai-chinh-landing-page'


def clean(t):return ''.join(c for c in unicodedata.normalize('NFD',t) if unicodedata.category(c)!='Mn').lower()


def main():
    response=requests.get(URL,timeout=25);response.raise_for_status()
    flight=''.join(json.loads(m)[1] for m in re.findall(r'self\.__next_f\.push\((\[1,.*?\])\)</script>',response.text,re.S))
    posts={};decoder=json.JSONDecoder()
    for match in re.finditer(r'\{"id":\d+,"user_name":',flight):
        item=decoder.raw_decode(flight,match.start())[0]
        if item['id'] in posts:assert posts[item['id']]==item
        posts[item['id']]=item
    folder=ROOT/'data/raw/public_archives';folder.mkdir(exist_ok=True)
    digest=hashlib.sha256(response.content).hexdigest();stem=folder/f'EIB_official_archive_{digest[:16]}'
    for suffix,content in [('.html',response.content),('.posts.json',json.dumps(list(posts.values()),ensure_ascii=False).encode('utf-8'))]:
        path=Path(str(stem)+suffix)
        if path.exists():assert path.read_bytes()==content
        else:path.write_bytes(content);path.chmod(0o444)
    meta=Path(str(stem)+'.metadata.json')
    if not meta.exists():
        meta.write_text(json.dumps(dict(source_url=URL,sha256=digest,posts=len(posts),
            fetched_at_utc=datetime.now(timezone.utc).isoformat()),indent=2),encoding='utf-8');meta.chmod(0o444)
    rows=[]
    roman={'i':1,'ii':2,'iii':3,'iv':4}
    for item in posts.values():
        title=item['title'];label=clean(title)
        if 'hop nhat' not in label:continue
        match=re.search(r'202[0-4]',label)
        if not match:continue
        year=int(match[0]);document=(item.get('featured_image_1') or {}).get('path','')
        if not document.lower().endswith('.pdf'):continue
        q=re.search(r'quy\s*(iv|iii|ii|i|[1-4])\b',label)
        if q:quarter=roman[q[1]] if q[1] in roman else int(q[1]);variant='QUARTER'
        elif any(s in label for s in ['6 thang','ban nien']):quarter=2;variant='HALFYEAR'
        elif 'nam ' in label:quarter=4;variant='ANNUAL'
        else:raise ValueError('Ambiguous title: '+title)
        rows.append(dict(source_id=f'EIB_{year}Q{quarter}_OFFICIAL_{variant}',bank='EIB',period=f'{year}Q{quarter}',
            report_scope='consolidated',report_title=title,publication_date=(item.get('published_start') or '')[:10],
            source_url=document,source_host_class='official_bank',official_landing_url=URL,
            publication_date_evidence=f'CMS published_start={item.get("published_start")}; candidate, not independently verified original release; {stem.relative_to(ROOT).as_posix()}.posts.json',
            assurance_variant=variant,archive_html_sha256=digest))
    assert len(rows)==30 and len({r['source_id'] for r in rows})==len(rows)
    chosen={}
    for row in sorted(rows,key=lambda r:{'ANNUAL':0,'HALFYEAR':1,'QUARTER':2}[r['assurance_variant']]):
        chosen.setdefault(row['period'],row)
    assert len(chosen)==20
    for filename,records in [('EIB_official_archive_inventory_v1.csv',rows),('EIB_selected_reports_v1.csv',[chosen[k] for k in sorted(chosen)])]:
        with (ROOT/'data'/filename).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(records)
    print(json.dumps(dict(official_candidates=len(rows),selected_quarters=len(chosen))))


if __name__=='__main__':main()
