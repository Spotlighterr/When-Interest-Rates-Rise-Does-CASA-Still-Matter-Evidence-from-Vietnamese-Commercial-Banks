"""Validate English notes, source preservation, guide coverage, and Office render."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,zipfile,unicodedata,argparse
from pptx import Presentation
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s).replace('\u00ad','').replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"'))
def sheets_pdf(path,dest):
    dest.mkdir(exist_ok=True);d=pdfium.PdfDocument(path)
    for first in range(0,len(d),9):
        canvas=Image.new('RGB',(1260,1860),'#ddd');draw=ImageDraw.Draw(canvas)
        for j in range(first,min(first+9,len(d))):
            im=d[j].render(scale=.65).to_pil().convert('RGB');im.thumbnail((400,580));x=(j-first)%3*420+10;y=(j-first)//3*620+25
            canvas.paste(im,(x,y));draw.text((x,y-18),f'Page {j+1}',fill='black')
        canvas.save(dest/f'contact_{first+1:02d}.png')
    return len(d)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=3);args=parser.parse_args()
    version=args.version;render=OUT/f'presentation_render_v{version}'
    prs=Presentation(OUT/f'presentation_v{version}.pptx');content=json.loads((OUT/'presentation_content.json').read_text(encoding='utf-8'))
    assert len(prs.slides)==len(content)==16 and sum(s['seconds'] for s in content)==900
    for s,item in zip(prs.slides,content):
        n=s.notes_slide.notes_text_frame.text
        assert n==item['notes'] and all(ord(c)<128 for c in n)
        assert len(n.split())>=65
        for shape in s.shapes:
            if shape.name.startswith('CASA_'):
                assert shape.left>=0 and shape.top>=0 and shape.left+shape.width<=prs.slide_width+1000 and shape.top+shape.height<=prs.slide_height+1000
    build=json.loads((OUT/f'presentation_build_v{version}.json').read_text())
    with zipfile.ZipFile(OUT/f'presentation_v{version}.pptx') as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.startswith('ppt/media/'):assert hashlib.sha256(z.read(n)).hexdigest() not in build['removed_logo_image_hashes']
            assert '/embeddings/' not in n and '/tags/' not in n
        from lxml import etree
        visible=[]
        for n in z.namelist():
            if n.startswith('ppt/') and n.endswith('.xml'):
                tree=etree.fromstring(z.read(n));visible+=tree.xpath('//*[local-name()="t"]/text()')
        assert not any('knowhow' in t.lower().replace(' ','') for t in visible)
        assert not any(name in '\n'.join(visible) for name in ['Nguyễn Trọng Hùng','Nguyễn Phú Hoàng','Phan Nhật Minh','Career Hub'])
    template=json.loads((OUT/'template_manifest.json').read_text())
    assert sha(Path(template['source']))==template['sha256']
    export=json.loads((render/'export_record.json').read_text(encoding='utf-8-sig'))
    assert export['source_unchanged'] and export['slides']==16 and export['opened_read_only']
    slides_pdf=PdfReader(render/'presentation.pdf');assert len(slides_pdf.pages)==16
    pdf_text=norm('\n'.join(p.extract_text() for p in slides_pdf.pages))
    for token in ['0.318','0.424','0.0881','0.0250','0.0078','0.0275','320','9,999','2022Q3-2023Q2']:
        assert norm(token) in pdf_text,token
    canvas=Image.new('RGB',(1600,225*4+35*4),'#ddd');draw=ImageDraw.Draw(canvas)
    for i in range(16):
        im=Image.open(render/f'slide_{i+1:02d}.png').convert('RGB');im.thumbnail((390,220))
        x=i%4*400+5;y=i//4*260+25;canvas.paste(im,(x,y));draw.text((x,y-18),f'Slide {i+1}',fill='black')
    canvas.save(OUT/f'presentation_contact_v{version}.png')
    guide_path=OUT/'study_tex/main.pdf';guide=PdfReader(guide_path)
    gt=norm('\n'.join(re.sub(r'(?m)^\s*\d+\s*$','',p.extract_text()) for p in guide.pages))
    missing=[]
    for line in (OUT/'study_guide_full_vi.md').read_text(encoding='utf-8').splitlines():
        line=line.strip()
        if not line:continue
        pieces=[c.strip() for c in line.strip('|').split('|')] if line.startswith('|') else [re.sub(r'^#{1,3}\s+','',line)]
        for piece in pieces:
            if norm(piece) not in gt:missing.append(piece)
    (OUT/'study_content_check.json').write_text(json.dumps(dict(missing=missing),ensure_ascii=False,indent=2),encoding='utf-8')
    assert not missing,missing[:3]
    log=(OUT/'study_tex/main.log').read_text(encoding='utf-8',errors='replace')
    assert not re.search(r'Overfull \\[hv]box',log)
    pages=sheets_pdf(guide_path,OUT/'study_review')
    result=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),slides=16,english_notes_on_every_slide=True,rehearsal_seconds=900,
                no_KnowHow_logo_images_or_visible_text=True,no_original_student_content=True,source_template_unchanged=True,
                actual_PowerPoint_open_and_PDF_export=True,guide_pages=pages,all_study_text_present=True,scientific_model_rerun=False,
                slides_visual_inspection_pending=True,guide_visual_inspection_pending=True)
    if (render/'text_overflow_check.json').exists():
        overflow=json.loads((render/'text_overflow_check.json').read_text(encoding='utf-8-sig'))
        assert not overflow,overflow
        result['native_PowerPoint_text_bounds_passed']=True
    (OUT/f'handoff_check_v{version}.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
