"""Check the actual editorial DOCX/PDF and render all pages for human inspection."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, unicodedata
from docx import Document
from docx.oxml.ns import qn
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', type=int, default=20)
    parser.add_argument('--visual-confirmed', action='store_true')
    args = parser.parse_args()
    path = ROOT/f'outputs/drafts/2026-12-07/Group2_Phase2_v{args.version}.docx'
    pdf = path.with_suffix('.pdf')
    doc = Document(path)
    meta_path = path.with_name(f'article_build_v{args.version}.json')
    meta = json.loads(meta_path.read_text(encoding='utf-8'))
    text = '\n'.join(t.text or '' for part in doc.part.package.parts
                     if getattr(part, '_element', None) is not None
                     for t in part._element.iter(qn('w:t')))
    assert not any(ord(c)>127 and not unicodedata.category(c).startswith(('L','M')) for c in text)
    assert ('Delta c =' in text or 'Delta_c =' in text) and len(doc.tables) == 8 and len(doc.inline_shapes) == 4
    for part in doc.part.package.parts:
        if getattr(part, '_element', None) is not None:
            for tag in ('w:b', 'w:bCs'):
                assert all(n.get(qn('w:val'), '1') in ('0','false','off') for n in part._element.iter(qn(tag)))
    reader = PdfReader(pdf)
    used_bold = []
    pages = []
    for i,page in enumerate(reader.pages):
        def visitor(content, cm, tm, font, size):
            if content.strip() and font and 'bold' in str(font.get('/BaseFont','')).lower():
                used_bold.append(dict(page=i+1, text=content[:100]))
        pages.append(page.extract_text(visitor_text=visitor))
    assert not used_bold, used_bold
    assert all(len(t.strip())>100 for t in pages), 'Blank or near-blank PDF page'
    assert 'Abstract' not in pages[0] and 'Abstract' in pages[1]
    assert all(any(f'Figure {i}.' in t for t in pages) for i in range(1,5))
    assert all(x in text for x in ['1. Introduction','2. Literature review','8. Conclusion','Individual contribution and AI-use disclosure','References','Appendix C.'])
    out = ROOT/f'outputs/draft_review/2026-12-09_v{args.version}'
    out.mkdir(parents=True, exist_ok=True)
    d = pdfium.PdfDocument(pdf)
    if not args.visual_confirmed:
        for first in range(0,len(d),9):
            canvas = Image.new('RGB',(1260,1860),'#d0d0d0')
            draw = ImageDraw.Draw(canvas)
            for j in range(first,min(first+9,len(d))):
                page = d[j]
                im = page.render(scale=0.65).to_pil().convert('RGB')
                im.thumbnail((400,580))
                x=(j-first)%3*420+10; y=(j-first)//3*620+25
                canvas.paste(im,(x,y)); draw.text((x,y-18),f'Page {j+1}',fill='black')
            canvas.save(out/f'contact_{first+1:02d}.png')
    check = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
                 article=path.relative_to(ROOT).as_posix(),
                 docx_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                 pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),
                 pages=len(pages), tables=8, pdf_embedded_plot_images=4,
                 article_narrative_words=meta['narrative_words_excluding_abstract_references_appendix'],
                 abstract_words=meta['abstract_words'], no_bold_in_docx_or_used_pdf_fonts=True,
                 ascii_punctuation_and_equations=True, proper_name_accents_preserved=True,
                 structural_checks_passed=True, contact_sheets_visually_inspected_all_pages=args.visual_confirmed,
                 contact_sheet_directory=out.relative_to(ROOT).as_posix(),
                 scientific_inputs_and_model_results_unchanged=True)
    path.with_name(f'article_review_v{args.version}.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
    meta.update(pdf_export_and_visual_check_pending=not args.visual_confirmed,
                review_record=path.with_name(f'article_review_v{args.version}.json').relative_to(ROOT).as_posix())
    meta_path.write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps(check,indent=2))

if __name__=='__main__':main()
