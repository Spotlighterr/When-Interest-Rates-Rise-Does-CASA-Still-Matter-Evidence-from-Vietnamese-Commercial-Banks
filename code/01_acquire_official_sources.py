"""Download explicitly inventoried public sources; never overwrite raw bytes.

Run from any directory: python -B code/01_acquire_official_sources.py
Requires requests and pypdf. No credentials, cookies or vendor sessions used.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import io
import json
import argparse
import time
import requests
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inventory', default='data/source_inventory_v1.csv')
    parser.add_argument('--source-id', action='append', default=[])
    parser.add_argument('--read-timeout',type=float,default=20)
    parser.add_argument('--max-seconds',type=float,default=120)
    args = parser.parse_args()
    for directory in ['data/raw/reports', 'data/raw/metadata', 'data/processed',
                      'outputs/source_text', 'logs', 'docs']:
        (ROOT / directory).mkdir(parents=True, exist_ok=True)
    with (ROOT / args.inventory).open(encoding='utf-8-sig', newline='') as stream:
        sources = list(csv.DictReader(stream))
    if args.source_id:
        available = {source['source_id'] for source in sources}
        if not set(args.source_id).issubset(available):
            raise ValueError('Requested source ID absent from inventory')
        sources = [source for source in sources if source['source_id'] in args.source_id]
    results = []
    for source in sources:
        sid = source['source_id']
        target = ROOT / 'data/raw/reports' / (sid + '.pdf')
        meta_file = ROOT / 'data/raw/metadata' / (sid + '.json')
        try:
            if target.exists():
                if not meta_file.exists():
                    raise ValueError('Raw file exists without acquisition metadata; manual reconciliation required')
                content = target.read_bytes()
                meta = json.loads(meta_file.read_text(encoding='utf-8'))
                if hashlib.sha256(content).hexdigest() != meta['sha256']:
                    raise ValueError('Immutable raw file hash mismatch')
            else:
                started=time.monotonic()
                with requests.get(source['source_url'],timeout=(15,args.read_timeout),stream=True) as response:
                    response.raise_for_status()
                    chunks=[];received=0
                    for chunk in response.iter_content(chunk_size=65536):
                        if time.monotonic()-started>args.max_seconds:
                            raise TimeoutError('Public-source download exceeded elapsed-time budget')
                        received+=len(chunk)
                        if received>128*1024*1024:
                            raise ValueError('PDF exceeds 128 MiB acquisition limit; inspect source before retry')
                        chunks.append(chunk)
                    content=b''.join(chunks)
                if not content.startswith(b'%PDF-'):
                    raise ValueError('Expected PDF; HTML/error responses are not saved as reports')
                reader = PdfReader(io.BytesIO(content))
                meta = dict(source, fetched_at_utc=datetime.now(timezone.utc).isoformat(),
                            resolved_url=response.url, http_status=response.status_code,
                            bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                            pdf_pages=len(reader.pages), publication_date_status='PENDING_SOURCE_VERIFICATION')
                with target.open('xb') as stream:
                    stream.write(content)
                with meta_file.open('x', encoding='utf-8') as stream:
                    json.dump(meta, stream, ensure_ascii=False, indent=2)
                target.chmod(0o444)
                meta_file.chmod(0o444)
            reader = PdfReader(io.BytesIO(content))
            pages = []
            for index, page in enumerate(reader.pages, 1):
                pages.append({'source_id': sid, 'pdf_page': index,
                              'text': page.extract_text() or ''})
            output = ROOT / 'outputs/source_text' / (sid + '_pages.json')
            output.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
            results.append({'source_id': sid, 'status': 'PDF_DOWNLOADED_NOTE_PENDING',
                            'pages': len(pages), 'sha256': meta['sha256']})
        except Exception as error:
            results.append({'source_id': sid, 'status': 'ACQUISITION_FAILED',
                            'error_type': type(error).__name__, 'message': str(error)})
        print(json.dumps(results[-1], ensure_ascii=False), flush=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    (ROOT / 'logs' / ('source_acquisition_' + stamp + '.json')).write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    return int(any(item['status'] == 'ACQUISITION_FAILED' for item in results))


if __name__ == '__main__':
    raise SystemExit(main())
