"""Only update the cover, source names and author-approved disclosure."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,shutil
from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
TITLE='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
NAME=TITLE.replace('? ', ' - ')
SRC=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v31.docx'
DST=SRC.with_name('Group2_Phase2_v32.docx')
assert not DST.exists()
doc=Document(SRC);original=Document(SRC)
author=next(p for p in doc.paragraphs if p.text.startswith('Vũ Đức Huy collected and verified'))
disclosure=next(p for p in doc.paragraphs if p.text.startswith('AI-use disclosure:'))
old_author=author.text;old_disclosure=disclosure.text
new_author='Vũ Đức Huy collected the research materials, verified the sources with Codex, conducted the quantitative analysis, interpreted the findings, and reviewed and approved the final manuscript.'
new_disclosure=('AI-use disclosure: Codex assisted with reference verification, source-consistency checks, analytical-code support, and manuscript drafting and editing. '
                'The author selected the research scope, collected and checked the materials, conducted the quantitative analysis, reviewed the numerical outputs, and approved the final manuscript. '
                'The author takes responsibility for all reported results and interpretations.')
author.text=new_author;disclosure.text=new_disclosure
for p in [author,disclosure]:
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(12);r.bold=False
group=next(p for p in doc.paragraphs if p.text.startswith('Group:'))
group.clear();r=group.add_run('Submission:  ');r.bold=True;group.add_run('Individual submission')
for r in group.runs:r.font.name='Times New Roman';r.font.size=Pt(12)
for sec in doc.sections:
    borders=OxmlElement('w:pgBorders');borders.set(qn('w:offsetFrom'),'page');borders.set(qn('w:display'),'firstPage')
    for side in ['top','left','bottom','right']:
        e=OxmlElement('w:'+side)
        for attr,value in [('val','single'),('sz','6'),('space','28'),('color','000000')]:e.set(qn('w:'+attr),value)
        borders.append(e)
    sec._sectPr.insert_element_before(borders,'w:lnNumType','w:pgNumType','w:cols','w:formProt','w:vAlign')
doc.core_properties.title=TITLE;doc.core_properties.author='Vũ Đức Huy'
doc.save(DST)
assert [[c.text for row in t.rows for c in row.cells] for t in original.tables]==[[c.text for row in t.rows for c in row.cells] for t in doc.tables]
changed=[(a.text,b.text) for a,b in zip(original.paragraphs,doc.paragraphs) if a.text!=b.text]
assert len(changed)==3,changed

# Count the readable DOCX text, rather than relying on whitespace missing from PDF extraction.
parts={};part='front'
for child in doc.element.body:
    if child.tag.endswith('}p'):
        t=Paragraph(child,doc).text
        if t=='Contents':part='contents'
        elif t=='Abstract':part='abstract_and_keywords'
        elif t=='1. Introduction':part='main'
        elif t=='Individual contribution and AI-use disclosure':part='disclosure'
        elif t=='References':part='references'
        elif t.startswith('Appendix A.'):part='appendix'
        parts.setdefault(part,[]).append(t)
    elif child.tag.endswith('}tbl'):
        parts.setdefault(part+'_tables',[]).extend(c.text for row in Table(child,doc).rows for c in row.cells)
counts={k:len(' '.join(v).split()) for k,v in parts.items()}
main_count=sum(counts.get(k,0) for k in ['main','main_tables','abstract_and_keywords','disclosure'])
with_cover=main_count+counts.get('front',0)
assert main_count<8000 and with_cover<8000,(main_count,with_cover)
count_record=dict(method='Whitespace-separated tokens in DOCX paragraphs and table cells; generated TOC separated; no reliance on merged PDF text.',
                  section_counts=counts,main_including_abstract_keywords_tables_disclosure=main_count,
                  main_plus_cover=with_cover,full_document_including_TOC_references_appendices=sum(counts.values()),
                  under_8000_for_main_article=True,references_appendices_and_TOC_are_not_in_main_limit=True,
                  main_body_changes_other_than_disclosure=0)
(OUT/'article_word_count.json').write_text(json.dumps(count_record,indent=2),encoding='utf-8')

oldtex=ROOT/'outputs/latex/2026-12-10_fin1_v7'
target=OUT/'report_tex_v1';target.mkdir(exist_ok=False);shutil.copytree(oldtex/'figures',target/'figures')
tex=(oldtex/'main.tex').read_text(encoding='utf-8')
assert old_author in tex and old_disclosure in tex
tex=tex.replace(old_author,new_author).replace(old_disclosure,new_disclosure)
tex=tex.replace(r'\input{cover}',r'\input{'+NAME+' - Bìa.tex}')
tex=tex.replace('pdftitle   = {CASA - Phase 2 Research Paper}','pdftitle   = {'+TITLE+'}')
tex=tex.replace(r'\begin{document}',r'\usepackage{eso-pic}'+'\n'+r'\begin{document}',1)
border=r'\AddToShipoutPictureBG*{\AtPageLowerLeft{\begingroup\setlength{\unitlength}{1mm}\begin{picture}(0,0)\put(10,10){\linethickness{0.75pt}\framebox(190,277){}}\end{picture}\endgroup}}'
tex=tex.replace(r'\hypersetup{pageanchor=false}',border+'\n'+r'\hypersetup{pageanchor=false}',1)
cover=(oldtex/'cover.tex').read_text(encoding='utf-8')
assert r'\textbf{Group:}        & 2 - Individual submission' in cover
cover=cover.replace(r'\textbf{Group:}        & 2 - Individual submission',r'\textbf{Submission:}   & Individual submission')
(target/(NAME+'.tex')).write_text(tex,encoding='utf-8')
(target/(NAME+' - Bìa.tex')).write_text(cover,encoding='utf-8')
(target/(NAME+' - Số từ.json')).write_text(json.dumps(count_record,indent=2),encoding='utf-8')
records=json.loads((oldtex/'source_content.json').read_text(encoding='utf-8'))
for rec in records:
    if rec.get('text')==old_author:rec['text']=new_author
    if rec.get('text')==old_disclosure:rec['text']=new_disclosure
(target/'source_content.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),approved_title=TITLE,filename_title=NAME,
              word_source=DST.relative_to(ROOT).as_posix(),latex_source=(target/(NAME+'.tex')).relative_to(ROOT).as_posix(),
              cover_source=(target/(NAME+' - Bìa.tex')).relative_to(ROOT).as_posix(),word_count=count_record,
              paragraph_spacing=dict(line_spacing=1.5,extra_paragraph_skip_pt=0,first_line_indent_cm=1.27,unchanged_from_reference=True),
              cover_border=dict(inset_mm=10,width_pt=.75,cover_only=True),individual_submission_without_group_number=True,
              changes=changed,table_cells_unchanged=True,numerical_outputs_unchanged=True)
(OUT/'final_article_revision.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(latex_filename=NAME+'.tex',disclosure_words=len(new_disclosure.split()),main_word_count=main_count,including_cover=with_cover,full_document_count=sum(counts.values()),changed_paragraphs=3),indent=2))
