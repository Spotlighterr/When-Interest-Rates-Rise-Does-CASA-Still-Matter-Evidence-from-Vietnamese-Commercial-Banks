"""Local Windows OCR for source discovery; OCR numbers require image review.

No documents are sent to an external OCR provider. Raw PDFs are never modified.
Only en-US OCR is installed on this machine, so Vietnamese labels can be noisy.
"""
from pathlib import Path
import argparse
import asyncio
import json
import pypdfium2 as pdfium
import winocr

ROOT = Path(__file__).resolve().parents[1]


async def main(source_id, selected_pages=None, output_label=None):
    pdf = pdfium.PdfDocument(ROOT / 'data/raw/reports' / (source_id + '.pdf'))
    if output_label and not output_label.replace('_','').isalnum():
        raise ValueError('Output label must be alphanumeric/underscore')
    suffix = f'_ocr_{output_label}_pages.json' if output_label else '_ocr_selected_pages.json' if selected_pages else '_ocr_pages.json'
    target = ROOT / 'outputs/source_text' / (source_id + suffix)
    pages = []
    indices = [n-1 for n in selected_pages] if selected_pages else list(range(len(pdf)))
    if len(set(indices)) != len(indices) or any(n<0 or n>=len(pdf) for n in indices):
        raise ValueError('Invalid selected PDF pages')
    if target.exists():
        existing=json.loads(target.read_text(encoding='utf-8'))
        if [p['pdf_page'] for p in existing] != [i+1 for i in indices]:
            pdf.close()
            raise FileExistsError('Preserve prior OCR pages; choose a distinct --output-label')
        pdf.close()
        print(f'Reusing retained OCR pages: {target}',flush=True)
        return
    for index in indices:
        page = pdf[index]
        bitmap = page.render(scale=2)
        image = bitmap.to_pil()
        result = await winocr.recognize_pil(image, lang='en-US')
        pages.append(dict(source_id=source_id, pdf_page=index + 1,
                          engine='Windows.Media.Ocr', language='en-US',
                          verification_status='OCR_UNVERIFIED_REQUIRES_PAGE_IMAGE_REVIEW',
                          text=result.text))
        image.close()
        bitmap.close()
        page.close()
        if (index + 1) % 10 == 0:
            print(f'{source_id}: {index + 1}/{len(pdf)} pages', flush=True)
    pdf.close()
    target.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Saved {len(pages)} OCR pages: {target}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source_id')
    parser.add_argument('--pages',type=int,nargs='+')
    parser.add_argument('--output-label')
    arguments = parser.parse_args()
    asyncio.run(main(arguments.source_id,arguments.pages,arguments.output_label))
