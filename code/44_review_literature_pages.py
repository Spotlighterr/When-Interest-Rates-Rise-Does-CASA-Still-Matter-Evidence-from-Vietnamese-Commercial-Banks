"""Retain original-page renders and local OCR for a verified literature copy."""
from pathlib import Path
import argparse, asyncio, csv, hashlib, json
import pypdfium2 as pdfium
import winocr

ROOT=Path(__file__).resolve().parents[1]


async def main():
    parser=argparse.ArgumentParser();parser.add_argument('source_id');parser.add_argument('--pages',type=int,nargs='+',required=True)
    args=parser.parse_args()
    with (ROOT/'docs/literature_source_manifest_v2.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=[r for r in csv.DictReader(f) if r['source_id']==args.source_id]
    if len(rows)!=1:raise ValueError('Source absent/ambiguous')
    source=ROOT/rows[0]['local_pdf']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==rows[0]['sha256']
    target=ROOT/'outputs/literature_text'/f'{args.source_id}_ocr_review_v1.json'
    if target.exists():raise FileExistsError('Preserve previous OCR output')
    pdf=pdfium.PdfDocument(source);pages=[]
    for n in args.pages:
        page=pdf[n-1];bitmap=page.render(scale=1.8);im=bitmap.to_pil()
        image=ROOT/f'outputs/literature_pages/{args.source_id}_p{n}.png'
        if not image.exists():im.save(image)
        result=await winocr.recognize_pil(im,lang='en-US')
        pages.append(dict(pdf_page=n,text=result.text,engine='Windows.Media.Ocr en-US',
            status='OCR discovery; numeric claims require original-page image review'))
        im.close();bitmap.close();page.close()
    pdf.close();target.write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Retained {len(pages)} OCR discovery pages: {target}')


if __name__=='__main__':asyncio.run(main())
