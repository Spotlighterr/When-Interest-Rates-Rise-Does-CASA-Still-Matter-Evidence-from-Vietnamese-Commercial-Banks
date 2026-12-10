"""Editable Word companion using the Fin-1 page and typography settings."""
from pathlib import Path
from datetime import datetime,timezone
import json,re,hashlib
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v30.docx'
dst=src.with_name('Group2_Phase2_v31.docx')
assert not dst.exists()
doc=Document(src);original=Document(src)
abstract=next(p for p in doc.paragraphs if p.text=='Abstract')
for p in list(doc.paragraphs):
    if p._p is abstract._p:break
    p._p.getparent().remove(p._p)

for section in doc.sections:
    section.page_width=Cm(21);section.page_height=Cm(29.7)
    section.left_margin=Cm(3.5);section.right_margin=Cm(2)
    section.top_margin=Cm(2.5);section.bottom_margin=Cm(2.5)
    section.header_distance=Cm(1.2);section.footer_distance=Cm(1.25)
    section.different_first_page_header_footer=True
    for p in section.first_page_footer.paragraphs:p.clear()
normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(12)
normal.paragraph_format.line_spacing=1.5
normal.paragraph_format.first_line_indent=Cm(1.27)
normal.paragraph_format.space_before=Pt(0);normal.paragraph_format.space_after=Pt(0)
for name,size,before,after in [('Heading 1',14,0,14),('Heading 2',13,10,3),('Heading 3',13,6,2)]:
    s=doc.styles[name];s.font.name='Times New Roman';s.font.size=Pt(size);s.font.bold=True;s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.first_line_indent=Cm(0);s.paragraph_format.space_before=Pt(before);s.paragraph_format.space_after=Pt(after)
    s.paragraph_format.page_break_before=name=='Heading 1'
    s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER if name=='Heading 1' else WD_ALIGN_PARAGRAPH.LEFT
    s.font.italic=name=='Heading 3'

inrefs=False
for p in doc.paragraphs:
    text=p.text
    if text=='References':inrefs=True
    elif text.startswith('Appendix A.'):inrefs=False
    f=p.paragraph_format;f.space_before=Pt(0);f.space_after=Pt(0);f.first_line_indent=Cm(1.27);f.line_spacing=1.5
    heading=p.style.name.startswith('Heading')
    if heading:
        f.first_line_indent=Cm(0)
        if p.style.name=='Heading 1':f.page_break_before=True;f.space_after=Pt(14);p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        else:f.space_before=Pt(10);f.space_after=Pt(3)
    if text.startswith(('Table ','Figure ','Notes:','Keywords:')) or not text:
        f.first_line_indent=Cm(0)
    if text.startswith(('Table ','Figure ','Notes:')):f.line_spacing=1.0
    if inrefs and not heading:
        f.left_indent=Cm(1);f.first_line_indent=Cm(-1);f.line_spacing=1.0;f.space_after=Pt(5)
    for run in p.runs:
        run.font.name='Times New Roman';run.font.size=Pt(11 if inrefs and not heading else (14 if p.style.name=='Heading 1' else 13 if heading else 12))
        run.font.color.rgb=RGBColor(0,0,0);run.bold=heading;run.italic=text.startswith('Figure ')
    if re.match(r'^Table (?:\d+|A\d+)\.',text):
        label,title=text.split('. ',1);p.clear()
        a=p.add_run(label+'\n');a.bold=True
        a=p.add_run(title);a.italic=True
        for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(12)
    for node in list(p._p.xpath('.//w:br[@w:type="page"]')):node.getparent().remove(node)
    if p._p.xpath('.//a:blip'):
        p.alignment=WD_ALIGN_PARAGRAPH.CENTER;f.first_line_indent=Cm(0);f.keep_with_next=True
for shape in doc.inline_shapes:
    if shape.width>Cm(15.5):ratio=Cm(15.5)/shape.width;shape.height=int(shape.height*ratio);shape.width=Cm(15.5)
for table in doc.tables:
    table.autofit=False
    for col in table.columns:col.width=Cm(15.5/len(table.columns))
    for ri,row in enumerate(table.rows):
        for c in row.cells:
            c.width=Cm(15.5/len(row.cells))
            for p in c.paragraphs:
                p.paragraph_format.first_line_indent=Cm(0);p.paragraph_format.line_spacing=1.0
                p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(0)
                for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(11);run.bold=ri==0;run.font.color.rgb=RGBColor(0,0,0)
    if not table.rows[0]._tr.xpath('./w:trPr/w:tblHeader'):
        pr=table.rows[0]._tr.get_or_add_trPr();pr.append(OxmlElement('w:tblHeader'))
    borders=OxmlElement('w:tblBorders')
    for side in ['top','bottom','left','right','insideH','insideV']:
        e=OxmlElement('w:'+side);e.set(qn('w:val'),'single' if side in ['top','bottom'] else 'nil');e.set(qn('w:sz'),'8');borders.append(e)
    old=table._tbl.tblPr.find(qn('w:tblBorders'))
    if old is not None:table._tbl.tblPr.remove(old)
    table._tbl.tblPr.append(borders)

def cover(text='',size=14,bold=False,after=0):
    p=abstract.insert_paragraph_before(text,style='Normal');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    f=p.paragraph_format;f.first_line_indent=Cm(0);f.line_spacing=1.0;f.space_before=Pt(0);f.space_after=Pt(after)
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(size);r.bold=bold;r.font.color.rgb=RGBColor(0,0,0)
    return p
cover('FOREIGN TRADE UNIVERSITY',14,True,2)
cover('FACULTY OF BANKING AND FINANCE',14,True,6)
cover('____________________  ***  ____________________',12,False,42)
p=cover(after=42);p.add_run().add_picture(str(ROOT/'data/raw/reference_layout/Fin1_20261210_v1/figures/ftu_logo.png'),width=Cm(5))
cover('PHASE 2 RESEARCH REPORT',14,True,22.7)
cover('When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks',14,True,4)
cover('Class: TCHE442(2627-HK1)GD2.2',14,False,42.5)
for label,value in [('Submitted to:','Nguyễn Đạt'),('Prepared by:','Vũ Đức Huy'),('Student ID:','2412340057'),('Group:','2 - Individual submission'),('Major:','K63 - Anh 01 - BIF.H')]:
    p=cover(size=12,after=8);r=p.add_run(label+'  ');r.bold=True;p.add_run(value)
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(12)
cover('Hanoi, December 2026',12,True,0).paragraph_format.space_before=Pt(35)
p=cover('Contents',14,True,14);p.paragraph_format.page_break_before=True
p=cover(size=12)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u');p._p.append(field)
doc.save(dst)
new=Document(dst)
assert [[c.text for row in t.rows for c in row.cells] for t in new.tables]==[[c.text for row in t.rows for c in row.cells] for t in original.tables]
start_old=next(i for i,p in enumerate(original.paragraphs) if p.text=='Abstract')
start_new=next(i for i,p in enumerate(new.paragraphs) if p.text=='Abstract')
normalize=lambda s:re.sub(r'\s+',' ',s).strip().replace('Table 1 ','Table 1. ')
for a,b in zip(original.paragraphs[start_old:],new.paragraphs[start_new:]):
    assert re.sub(r'\s+',' ',a.text).replace('. ',' ',1) == re.sub(r'\s+',' ',b.text).replace('. ',' ',1),(a.text,b.text)
meta=json.loads(src.with_name('article_build_v30.json').read_text())
meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=dst.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),
            editorial_source=src.relative_to(ROOT).as_posix(),pdf_export_and_visual_check_pending=True,no_bold=False,
            layout_reference='https://github.com/Spotlighterr/Fin-1-project',pdf_renderer='Tectonic 0.17.0; native LaTeX',
            word_companion=True,word_and_latex_pagination_may_differ=True,figure_count=4,logo_count=1)
meta.pop('review_record',None)
with dst.with_name('article_build_v31.json').open('x',encoding='utf-8') as f:json.dump(meta,f,indent=2)
print('Created editable Word v31; numerical tables and all body paragraphs preserved.')
