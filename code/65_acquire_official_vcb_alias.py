"""Verify a public issuer-hosted report against the retained disclosure mirror."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import quote
import hashlib
import json
import requests

ROOT=Path(__file__).resolve().parents[1]


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    path='/content/Investors/Investors/Báo cáo tài chính/Năm 2022/Báo cáo quý/20221028_VCB_BCTC Q3.2022 hop nhat.pdf'
    url='https://portal.vietcombank.com.vn'+quote(path,safe='/')
    result=dict(source_url=url,bank='VCB',period='2022Q3',checked_at_utc=datetime.now(timezone.utc).isoformat())
    try:
        response=requests.get(url,timeout=(10,35))
        result.update(http_status=response.status_code,resolved_url=response.url,bytes=len(response.content))
        response.raise_for_status()
        if not response.content.startswith(b'%PDF-'):
            raise ValueError('Response is not a PDF; do not archive it as a financial report')
        sha=hashlib.sha256(response.content).hexdigest()
        sid='VCB_2022Q3_OFFICIAL_20261207_'+sha[:12]
        target=ROOT/f'data/raw/reports/{sid}.pdf'
        if not target.exists():
            with target.open('xb') as f:f.write(response.content)
            target.chmod(0o444)
        assert hashlib.sha256(target.read_bytes()).hexdigest()==sha
        meta=dict(source_id=sid,bank='VCB',period='2022Q3',report_scope='consolidated',
            report_title='Vietcombank consolidated financial statements Q3 2022',
            source_url=url,source_host_class='official_issuer',publication_date='',
            publication_date_status='UNVERIFIED_DO_NOT_SUBSTITUTE_REPORT_SIGNATURE_DATE',
            sha256=sha,bytes=len(response.content),fetched_at_utc=datetime.now(timezone.utc).isoformat(),resolved_url=response.url)
        mp=ROOT/f'data/raw/metadata/{sid}.json'
        if not mp.exists():
            with mp.open('x',encoding='utf-8') as f:json.dump(meta,f,ensure_ascii=False,indent=2)
            mp.chmod(0o444)
        original=json.loads((ROOT/'data/raw/metadata/VCB_2022Q3_MIRROR_ac575918ee87.json').read_text(encoding='utf-8'))
        result.update(status='PDF_ACQUIRED',source_id=sid,sha256=sha,identical_to_retained_mirror=sha==original['sha256'])
    except Exception as error:
        result.update(status='UNAVAILABLE_AT_CHECK',error=f'{type(error).__name__}: {error}')
    (ROOT/f'logs/official_vcb_alias_{stamp}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=True,indent=2))


if __name__=='__main__':main()
