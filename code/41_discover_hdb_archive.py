"""Inventory official HDBank reports using its public website's own decoding routine.

No authentication/cookies. The AES constant is shipped to every visitor in public
JavaScript; this reproduces presentation decoding, not an authenticated endpoint.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json, re, subprocess, unicodedata
import requests
from lxml import html

ROOT=Path(__file__).resolve().parents[1]
URL='https://hdbank.com.vn/api/investors/thong-tin-nha-dau-tu/bao-cao-tai-chinh'
LANDING='https://hdbank.com.vn/vi/investor/thong-tin-nha-dau-tu/bao-cao-tai-chinh'
JS_URL='https://hdbank.com.vn/_next/static/chunks/pages/_app-8f1dd5f2a8d8a8ad.js'


def clean(text):
    return ''.join(c for c in unicodedata.normalize('NFD',text) if unicodedata.category(c)!='Mn').lower()


def main():
    response=requests.get(URL,headers={'local':'vi','device_type':'0'},timeout=25)
    response.raise_for_status()
    public_js=requests.get(JS_URL,timeout=25);public_js.raise_for_status()
    match=re.search(r'enc\.Utf8\.parse\("([^"]+)"\),n=r\(\)\.AES\.decrypt',public_js.text)
    if not match:raise ValueError('Public decoding routine changed; inspect website before proceeding')
    routine="""const c=require('crypto');let t='';process.stdin.on('data',x=>t+=x);
    process.stdin.on('end',()=>{let d=c.createDecipheriv('aes-192-ecb',Buffer.from(process.argv[1]),null);
    process.stdout.write(Buffer.concat([d.update(Buffer.from(t.trim(),'base64')),d.final()]));});"""
    decoded=subprocess.run(['node','-e',routine,match[1]],input=response.content,capture_output=True,check=True).stdout
    payload=json.loads(decoded)
    folder=ROOT/'data/raw/public_archives';folder.mkdir(exist_ok=True)
    digest=hashlib.sha256(response.content).hexdigest()
    stem=folder/f'HDB_public_financial_archive_{digest[:16]}'
    for suffix,content in [('.response.txt',response.content),('.decoded.json',decoded),('.public_decoder.js',public_js.content)]:
        path=Path(str(stem)+suffix)
        if path.exists():assert path.read_bytes()==content
        else:path.write_bytes(content);path.chmod(0o444)
    meta=Path(str(stem)+'.metadata.json')
    if not meta.exists():
        meta.write_text(json.dumps(dict(source_url=URL,landing_url=LANDING,decoder_url=JS_URL,
          fetched_at_utc=datetime.now(timezone.utc).isoformat(),response_sha256=digest,
          decoded_sha256=hashlib.sha256(decoded).hexdigest(),authentication_used=False),indent=2),encoding='utf-8')
        meta.chmod(0o444)
    rows=[]
    for menu in payload['menuList']:
        if menu['name'] not in [str(y) for y in range(2020,2025)]:continue
        year=int(menu['name']);tree=html.fromstring('<div>'+menu['content']+'</div>')
        for anchor in tree.xpath('//a[@href]'):
            title=' '.join(anchor.text_content().split());label=clean(title)
            if 'hop nhat' not in label:continue
            url=anchor.attrib['href']
            if not url.lower().split('?')[0].endswith('.pdf'):continue
            q=re.search(r'quy\s*([1-4])',label)
            if 'chua kiem toan' in label:quarter=4;variant='ANNUAL_UNAUDITED'
            elif 'kiem toan' in label:quarter=4;variant='AUDITED'
            elif any(t in label for t in ['soat xet','ban nien','6 thang']):quarter=2;variant='REVIEWED'
            elif q:quarter=int(q[1]);variant='QUARTER'
            else:raise ValueError('Ambiguous report title: '+title)
            paragraph=anchor
            while paragraph.getparent() is not None and paragraph.tag!='p':paragraph=paragraph.getparent()
            next_p=paragraph.getnext()
            date_text=' '.join(next_p.text_content().split()) if next_p is not None else ''
            date=re.search(r'(\d{2})/(\d{2})/(\d{4})',date_text)
            publication=f'{date[3]}-{date[2]}-{date[1]}' if date else ''
            rows.append(dict(source_id=f'HDB_{year}Q{quarter}_OFFICIAL_{variant}',bank='HDB',period=f'{year}Q{quarter}',
              report_scope='consolidated',report_title=title,publication_date=publication,source_url=url,
              source_host_class='official_bank',official_landing_url=LANDING,
              publication_date_evidence=f'Official archive adjacent text: {date_text}; {stem.relative_to(ROOT).as_posix()}.decoded.json',
              assurance_variant=variant,archive_json_sha256=hashlib.sha256(decoded).hexdigest()))
    assert len({r['source_id'] for r in rows})==len(rows),'Resolve duplicate report variants explicitly'
    priority={'AUDITED':0,'REVIEWED':1,'QUARTER':2,'ANNUAL_UNAUDITED':3}
    chosen={}
    for row in sorted(rows,key=lambda r:priority[r['assurance_variant']]):chosen.setdefault(row['period'],row)
    assert len(chosen)==20,(len(chosen),sorted(chosen))
    for name,records in [('HDB_official_archive_inventory_v1.csv',rows),('HDB_selected_reports_v1.csv',[chosen[k] for k in sorted(chosen)])]:
        with (ROOT/'data'/name).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(records)
    print(json.dumps(dict(official_candidates=len(rows),selected_quarters=len(chosen),archive=str(stem.relative_to(ROOT)))))


if __name__=='__main__':main()
