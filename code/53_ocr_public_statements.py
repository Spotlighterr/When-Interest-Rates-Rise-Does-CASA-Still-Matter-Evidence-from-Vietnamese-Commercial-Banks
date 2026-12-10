"""Resumable local Windows OCR for scanned public statements.

OCR text is unverified. Cache each PDF page immediately; never alter raw PDFs.
Existing full OCR is reused only when tied to the same source PDF hash.
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime, timezone
import argparse
import asyncio
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


async def ocr_async(job):
    import pypdfium2 as pdfium
    import winocr
    sid, limit = job['source_id'], job['limit']
    pdf = pdfium.PdfDocument(ROOT / f'data/raw/reports/{sid}.pdf')
    cache = ROOT / f'outputs/ocr_page_cache/{sid}'
    cache.mkdir(parents=True, exist_ok=True)
    sha = job['report_sha256']
    records = []
    for index in range(min(len(pdf), limit)):
        target = cache / f'page_{index+1:03d}_layout_v1.json'
        if target.exists():
            record = json.loads(target.read_text(encoding='utf-8'))
            assert record['report_sha256'] == sha and record['pdf_page'] == index+1
        else:
            page = pdf[index]
            bitmap = page.render(scale=2)
            image = bitmap.to_pil()
            result = await winocr.recognize_pil(image, lang='en-US')
            lines = []
            for line in result.lines:
                words = []
                for word in line.words:
                    box = word.bounding_rect
                    words.append(dict(text=word.text, x=box.x, y=box.y,
                                      width=box.width, height=box.height))
                lines.append(dict(text=line.text, words=words))
            record = dict(source_id=sid, report_sha256=sha, pdf_page=index+1,
                          text=result.text, lines=lines, image_width=image.width,
                          image_height=image.height, engine='Windows.Media.Ocr', language='en-US',
                          verification_status='OCR_UNVERIFIED_REQUIRES_REVIEW',
                          extraction_date_utc=datetime.now(timezone.utc).isoformat())
            with target.open('x', encoding='utf-8') as stream:
                json.dump(record, stream, ensure_ascii=False)
            image.close()
            bitmap.close()
            page.close()
        records.append(record)
    pdf.close()
    target = ROOT / f'outputs/source_text/{sid}_ocr_batch_v1_pages.json'
    target.write_text(json.dumps(records, ensure_ascii=False), encoding='utf-8')
    return dict(source_id=sid, bank=job['bank'], period=job['period'], pages=len(records),
                document_pages=job['pdf_pages'], status='OCR_UNVERIFIED_REQUIRES_REVIEW')


def worker(job):
    return asyncio.run(ocr_async(job))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--max-pages', type=int, default=65)
    parser.add_argument('--bank', action='append', default=[])
    parser.add_argument('--include-native', action='store_true')
    parser.add_argument('--native-only', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.workers <= 4 or args.max_pages < 1:
        raise ValueError('Invalid OCR concurrency/page limit')
    sources = read(ROOT / 'data/processed/public_native_source_coverage_v1.csv')
    jobs = []
    reused = []
    for source in sources:
        if int(source['period'][:4]) < 2020 or (args.bank and source['bank'] not in args.bank):
            continue
        sid = source['source_id']
        is_native = int(source['pages_with_100_letters']) >= .7 * int(source['pdf_pages'])
        if args.native_only and not is_native:
            continue
        previous = ROOT / f'outputs/source_text/{sid}_ocr_pages.json'
        if previous.exists():
            records = json.loads(previous.read_text(encoding='utf-8'))
            if len(records) == int(source['pdf_pages']) and all(r['pdf_page'] == i+1 for i, r in enumerate(records)):
                reused.append(dict(source_id=sid, status='REUSED_EXISTING_FULL_OCR'))
                continue
        if not args.include_native and not args.native_only and is_native:
            reused.append(dict(source_id=sid, status='NATIVE_TEXT_REVIEW_PENDING'))
            continue
        source['limit'] = args.max_pages
        jobs.append(source)
    priority = {'ABB': 0, 'CTG': 1, 'MSB': 2, 'SSB': 3, 'STB': 4, 'VIB': 5, 'VCB': 6}
    jobs.sort(key=lambda r: (int(r['period'][:4]) != 2020,
                             r['period'] not in ('2022Q2', '2022Q3'),
                             priority.get(r['bank'], 7), r['bank'], r['period']))
    print(f'{len(jobs)} OCR documents; {len(reused)} prior/native text documents retained', flush=True)
    results = []
    errors = []
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        tasks = {executor.submit(worker, job): job['source_id'] for job in jobs}
        for task in as_completed(tasks):
            try:
                result = task.result()
                results.append(result)
                print(json.dumps(result), flush=True)
            except Exception as error:
                errors.append(dict(source_id=tasks[task], error=f'{type(error).__name__}: {error}'))
                print(json.dumps(errors[-1]), flush=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    (ROOT / f'logs/public_batch_ocr_{stamp}.json').write_text(json.dumps(dict(
        completed=results, retained=reused, errors=errors, max_pages=args.max_pages,
        numeric_observations_verified=0), indent=2), encoding='utf-8')
    return int(bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
