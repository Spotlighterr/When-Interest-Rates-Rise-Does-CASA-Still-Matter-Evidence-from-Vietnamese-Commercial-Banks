"""Local OCR discovery plus retained original-page renders for HDB evidence."""
from pathlib import Path
import argparse, asyncio, csv, importlib.util, json
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('ocr',ROOT/'code/03_ocr_scanned_report.py')
ocr=importlib.util.module_from_spec(spec);spec.loader.exec_module(ocr)


async def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-id')
    parser.add_argument('--inventory',default='data/HDB_selected_reports_v1.csv')
    parser.add_argument('--pages',nargs='+',type=int)
    parser.add_argument('--render-only',action='store_true')
    args=parser.parse_args()
    with (ROOT/args.inventory).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if args.source_id:rows=[r for r in rows if r['source_id']==args.source_id]
    if not rows:raise ValueError('Source not inventoried')
    for row in rows:
        sid=row['source_id']
        if not args.render_only:await ocr.main(sid,args.pages,'review_window' if args.pages else None)
        if args.pages:
            pdf=pdfium.PdfDocument(ROOT/f'data/raw/reports/{sid}.pdf')
            for n in args.pages:
                target=ROOT/f'outputs/source_pages/{sid}_page_{n}.png'
                if target.exists():continue
                page=pdf[n-1];bitmap=page.render(scale=1.8);im=bitmap.to_pil();im.save(target)
                im.close();bitmap.close();page.close()
            pdf.close()


if __name__=='__main__':asyncio.run(main())
