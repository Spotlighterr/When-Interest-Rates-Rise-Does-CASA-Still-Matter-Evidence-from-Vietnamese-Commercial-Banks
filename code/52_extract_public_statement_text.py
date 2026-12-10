"""Extract native PDF text locally; never promote machine text to verified data.

Each document retains its PDF hash and page numbers. PDFium runs in separate
processes because its native library must not be called concurrently in threads.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
import argparse
import csv
import hashlib
import json
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
TERMS = ['tien gui cua khach hang', 'khong ky han', 'tra lai tien gui',
         'chi phi lai tien gui', 'tong tai san', 'cho vay khach hang',
         'interest expense', 'customer deposits', 'demand deposits']


def fold(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.lower())
                   if unicodedata.category(c) != 'Mn').replace('đ', 'd')


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def extract(source):
    import pypdfium2 as pdfium
    sid = source['source_id']
    path = ROOT / f'data/raw/reports/{sid}.pdf'
    meta = json.loads((ROOT / f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
    target = ROOT / f'outputs/source_text/{sid}_native_v1.json'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == meta['sha256']
    if target.exists():
        result = json.loads(target.read_text(encoding='utf-8'))
        assert result['report_sha256'] == meta['sha256']
    else:
        pdf = pdfium.PdfDocument(path)
        pages = []
        for index in range(len(pdf)):
            page = pdf[index]
            textpage = page.get_textpage()
            text = textpage.get_text_bounded()
            normalized = fold(' '.join(text.split()))
            hits = [term for term in TERMS if term in normalized]
            pages.append(dict(pdf_page=index + 1, text=text, search_hits=hits))
            textpage.close()
            page.close()
        pdf.close()
        result = dict(source_id=sid, report_sha256=meta['sha256'],
                      extraction_date_utc=datetime.now(timezone.utc).isoformat(),
                      extraction_method='pypdfium2 native text; not OCR',
                      verification_status='MACHINE_TEXT_UNVERIFIED', pages=pages)
        with target.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, ensure_ascii=False)
    pages = result['pages']
    chars = sum(len(p['text']) for p in pages)
    hits = [str(p['pdf_page']) for p in pages if p['search_hits']]
    readable = sum(sum(c.isalpha() for c in p['text']) >= 100 for p in pages)
    return dict(bank=source['bank'], period=source['period'], source_id=sid,
                report_scope_candidate=source['report_scope'], pdf_pages=len(pages),
                native_text_characters=chars, pages_with_100_letters=readable,
                candidate_note_pages=';'.join(hits),
                native_status='NATIVE_TEXT_AVAILABLE_REVIEW_PENDING' if hits else 'OCR_OR_ENCODING_REVIEW_NEEDED',
                report_sha256=meta['sha256'], text_file=target.relative_to(ROOT).as_posix(),
                source_url=source['source_url'], numeric_observations_verified=0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.workers <= 4:
        raise ValueError('Use 1 to 4 worker processes')
    sources = read_csv(ROOT / 'data/public_22_selected_reports_v1.csv')
    sources += read_csv(ROOT / 'data/AGRB_selected_reports_v1.csv')
    # Process new banks before already reviewed pilot banks.
    sources.sort(key=lambda r: (r['bank'] in ('ACB', 'EIB', 'HDB', 'MBB', 'TCB', 'VPB'), r['bank'], r['period']))
    results = []
    errors = []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        tasks = {executor.submit(extract, source): source['source_id'] for source in sources}
        for task in as_completed(tasks):
            try:
                result = task.result()
                results.append(result)
                print(f"{len(results)}/{len(sources)} {result['source_id']}: {result['pages_with_100_letters']}/{result['pdf_pages']} native-text pages", flush=True)
            except Exception as error:
                errors.append(dict(source_id=tasks[task], error=f'{type(error).__name__}: {error}'))
                print(json.dumps(errors[-1]), flush=True)
    results.sort(key=lambda r: (r['bank'], r['period']))
    with (ROOT / 'data/processed/public_native_source_coverage_v1.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    (ROOT / f'logs/public_native_extraction_{stamp}.json').write_text(json.dumps(dict(
        documents=len(results), errors=errors,
        pdf_pages=sum(r['pdf_pages'] for r in results),
        native_pages=sum(r['pages_with_100_letters'] for r in results),
        documents_with_search_hits=sum(bool(r['candidate_note_pages']) for r in results),
        numeric_observations_verified=0), indent=2), encoding='utf-8')
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
