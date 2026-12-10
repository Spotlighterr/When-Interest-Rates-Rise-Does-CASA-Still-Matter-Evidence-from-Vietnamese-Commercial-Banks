"""Prepare local OCR discovery windows; values require original-page review."""
from pathlib import Path
import asyncio, importlib.util, json

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('local_ocr',ROOT/'code/03_ocr_scanned_report.py')
ocr=importlib.util.module_from_spec(spec);spec.loader.exec_module(ocr)


async def main():
    for p in sorted((ROOT/'data/raw/metadata').glob('ACB*.json')):
        meta=json.loads(p.read_text(encoding='utf-8'))
        if meta['pdf_pages']<20:continue  # No detailed notes in abbreviated annual summary.
        n=meta['pdf_pages']
        pages=list(range(1,n+1)) if n<40 else [1,2,3,5,6,7,8,9,10,11]+list(range(43,min(75,n)+1))
        await ocr.main(meta['source_id'],pages,'review_window')


if __name__=='__main__':
    asyncio.run(main())
