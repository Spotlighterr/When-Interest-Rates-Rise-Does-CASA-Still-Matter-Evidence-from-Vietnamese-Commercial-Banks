"""Render source-note review sheets; crops are evidence views, not new data."""
from pathlib import Path
import csv
import json
import importlib.util

import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('locate', ROOT / 'code/54_locate_statement_values.py')
locate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(locate)
NOTE_PAGES = [19,55,20,54,20,55,20,54,20,54,20,54,20,52,20,52,20,52,20,56]


def main():
    sources = [r for r in locate.read(ROOT / 'data/public_22_selected_reports_v1.csv')
               if r['bank'] == 'ABB' and int(r['period'][:4]) >= 2020]
    sources.sort(key=lambda r:r['period'])
    assert len(sources) == len(NOTE_PAGES) == 20
    out = ROOT / 'outputs/source_review/ABB'
    out.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
    panels = []
    manifest = []
    for source, n in zip(sources, NOTE_PAGES):
        sid = source['source_id']
        target = ROOT / f'outputs/source_pages/{sid}_page_{n}.png'
        if not target.exists():
            pdf = pdfium.PdfDocument(ROOT / f'data/raw/reports/{sid}.pdf')
            page = pdf[n-1]
            bitmap = page.render(scale=1.8)
            original = bitmap.to_pil()
            original.save(target)
            original.close(); bitmap.close(); page.close(); pdf.close()
        original = Image.open(target).convert('RGB')
        cache = ROOT / f'outputs/ocr_page_cache/{sid}/page_{n:03d}_layout_v1.json'
        record = json.loads(cache.read_text(encoding='utf-8'))
        headings = [min(w['y'] for w in l['words']) for l in record['lines']
                    if locate.score(l['text'], ['tien gui cua khach hang']) >= .70 and len(l['text']) < 65]
        start = min(headings) if headings else 180
        rows = [r for r in locate.table_rows(record) if r['y'] > start+60]
        totals = [r for r in rows if (not r['label'].strip() or locate.classify(r['label']) == 'table_total_pending_context')
                  and r['values'][0] > 40_000_000 and r['y'] > start+230]
        end = totals[0]['y']+35 if totals else .80*record['image_height']
        factor = original.height/record['image_height']
        crop = original.crop((int(original.width*.09),int((start-16)*factor),
                              int(original.width*.93),int(end*factor)))
        crop.thumbnail((810,1120))
        footer = original.crop((0,int(original.height*.92),original.width,original.height))
        footer.thumbnail((810,85))
        panel = Image.new('RGB',(850,crop.height+footer.height+65),'white')
        draw = ImageDraw.Draw(panel)
        draw.text((14,5),f"ABB {source['period']} | PDF {n}",fill='black',font=font)
        panel.paste(crop,(15,45))
        panel.paste(footer,(15,45+crop.height))
        panels.append(panel)
        manifest.append(dict(bank='ABB',period=source['period'],source_id=sid,pdf_page=n,
                             full_source_image=target.relative_to(ROOT).as_posix(),
                             review_sheet=f'outputs/source_review/ABB/ABB_{source["period"][:4]}_deposits.png',
                             status='AWAITING_VISUAL_REVIEW'))
        original.close()
    for year in range(2020,2025):
        group = panels[(year-2020)*4:(year-2019)*4]
        height=max(p.height for p in group)
        sheet=Image.new('RGB',(1700,height*2),'#eeeeee')
        for i,panel in enumerate(group):
            sheet.paste(panel,((i%2)*850,(i//2)*height))
        sheet.save(out/f'ABB_{year}_deposits.png')
    with (ROOT / 'data/processed/ABB_note_review_queue_v1.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(manifest[0]));writer.writeheader();writer.writerows(manifest)
    print('Prepared 20 retained note pages and five review sheets; values remain unverified')


if __name__=='__main__':main()
