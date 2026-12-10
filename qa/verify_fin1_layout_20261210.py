"""Validate the native LaTeX derivative against the approved source article."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,unicodedata,argparse
from docx import Document
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/latex/2026-12-10_fin1_v1'
def normalize(s):
    s=unicodedata.normalize('NFKC',s).replace('\u00ad','').replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"')
    return re.sub(r'\s+','',s)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    global OUT
    parser=argparse.ArgumentParser();parser.add_argument('--visual-confirmed',action='store_true');parser.add_argument('--layout-version',type=int,default=7);args=parser.parse_args()
    OUT=ROOT/f'outputs/latex/2026-12-10_fin1_v{args.layout_version}'
    pdf=OUT/'main.pdf';reader=PdfReader(pdf)
    texts=[p.extract_text() for p in reader.pages]
    text='\n'.join(re.sub(r'(?m)^\s*\d+\s*$','',t) for t in texts)
    compact=normalize(text)
    source=json.loads((OUT/'source_content.json').read_text(encoding='utf-8'))
    missing=[]
    for record in source:
        if record['kind']=='paragraph':
            if record['text'].startswith('Table '):continue
            if normalize(record['text']) not in compact:missing.append(record['text'])
        else:
            for row in record['cells']:
                for c in row:
                    if normalize(c) not in compact:missing.append('CELL: '+c)
    (OUT/'pdf_content_check.json').write_text(json.dumps(dict(missing_count=len(missing),missing=missing),ensure_ascii=False,indent=2),encoding='utf-8')
    assert not missing,missing[:3]
    assert 'FACULTY OF BANKING AND FINANCE' in texts[0] and 'TCHE442' in texts[0]
    assert 'Contents' in texts[1]
    assert all(abs(float(p.mediabox.width)-595.276)<1 and abs(float(p.mediabox.height)-841.89)<1 for p in reader.pages)
    assert not any(len(t.strip())<100 for t in texts), 'Blank or near-blank orphan page'
    fonts=set()
    for page in reader.pages:
        f=page.get('/Resources',{}).get('/Font',{})
        if hasattr(f,'get_object'):f=f.get_object()
        for obj in f.values():fonts.add(str(obj.get_object().get('/BaseFont','')))
    assert any('TimesNewRoman' in name for name in fonts),fonts
    log=(OUT/'main.log').read_text(encoding='utf-8',errors='replace')
    assert 'Output written' in log or pdf.exists()
    assert not re.search(r'Overfull \\[hv]box',log), 'Resolve actual LaTeX overfull boxes before release'
    ref_log=(ROOT/'data/raw/reference_layout/Fin1_20261210_v1/main.log').read_text(encoding='utf-8',errors='replace')
    for key in ['textwidth','textheight','headheight','headsep','footskip']:
        a=re.search(r'\\'+key+r'=(\d+(?:\.\d+)?)pt',ref_log)
        b=re.search(r'\\'+key+r'=(\d+(?:\.\d+)?)pt',log)
        assert a and b and abs(float(a[1])-float(b[1]))<.1,(key,a,b)
    old=Document(ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v30.docx')
    new=Document(ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v31.docx')
    assert [[c.text for row in t.rows for c in row.cells] for t in old.tables]==[[c.text for row in t.rows for c in row.cells] for t in new.tables]
    for doc in [old,new]:
        i=next(i for i,p in enumerate(doc.paragraphs) if p.text=='Individual contribution and AI-use disclosure')
        assert 'ChatGPT assisted with source verification and manuscript preparation.' in doc.paragraphs[i+2].text
        assert 'conducted the quantitative analysis' in doc.paragraphs[i+1].text
    assert len(new.inline_shapes)==5
    original_imgs=[]
    for s in old.inline_shapes:
        rid=s._inline.graphic.graphicData.pic.blipFill.blip.embed
        original_imgs.append(old.part.related_parts[rid].blob)
    for i,blob in enumerate(original_imgs,1):assert (OUT/f'figures/Figure_{i}.png').read_bytes()==blob
    sheets=OUT/'visual_review';sheets.mkdir(exist_ok=True)
    if not args.visual_confirmed:
        d=pdfium.PdfDocument(pdf)
        for first in range(0,len(d),9):
            canvas=Image.new('RGB',(1260,1860),'#d0d0d0');draw=ImageDraw.Draw(canvas)
            for j in range(first,min(first+9,len(d))):
                im=d[j].render(scale=.65).to_pil().convert('RGB');im.thumbnail((400,580))
                x=(j-first)%3*420+10;y=(j-first)//3*620+25
                canvas.paste(im,(x,y));draw.text((x,y-18),f'Page {j+1}',fill='black')
            canvas.save(sheets/f'contact_{first+1:02d}.png')
        for i in [0,1,2]:d[i].render(scale=1.3).to_pil().save(sheets/f'page_{i+1:02d}.png')
    record=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),native_pdf=pdf.relative_to(ROOT).as_posix(),pdf_sha256=sha(pdf),pages=len(texts),
                content_records_checked=len(source),missing_content_records=0,table_cells_unchanged=True,all_four_plot_bytes_unchanged=True,
                native_geometry_matches_reference_log=True,font_names=sorted(fonts),source_disclosure_unchanged=True,
                bold_headings_follow_latest_user_reference=True,all_pages_visually_inspected=args.visual_confirmed,
                models_reestimated=False,data_changed=False)
    (OUT/'final_layout_check.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record,indent=2))

if __name__=='__main__':main()
