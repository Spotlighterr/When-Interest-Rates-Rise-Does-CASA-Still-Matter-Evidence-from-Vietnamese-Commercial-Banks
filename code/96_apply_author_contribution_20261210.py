"""Apply the author's supplied contribution and disclosure wording."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
from docx import Document
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v29.docx'
dst=src.with_name('Group2_Phase2_v30.docx')
assert not dst.exists()
before=sha(src);doc=Document(src)
i=next(i for i,p in enumerate(doc.paragraphs) if p.text=='Individual contribution and AI-use disclosure')
assert doc.paragraphs[i+1].text.startswith('Vũ Đức Huy')
assert doc.paragraphs[i+2].text.startswith('AI-use disclosure:')
replacements=[
    'Vũ Đức Huy collected and verified source materials jointly with ChatGPT, conducted the quantitative analysis, and reviewed and approved the final manuscript.',
    'AI-use disclosure: ChatGPT assisted with source verification and manuscript preparation. The author is responsible for the final content.'
]
for p,text in zip(doc.paragraphs[i+1:i+3],replacements):
    p.text=text
    for run in p.runs:
        run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=False
doc.save(dst);assert sha(src)==before
old=Document(src);new=Document(dst)
assert len(old.paragraphs)==len(new.paragraphs)
assert sum(a.text!=b.text for a,b in zip(old.paragraphs,new.paragraphs))==2
assert [[c.text for row in t.rows for c in row.cells] for t in old.tables]==[[c.text for row in t.rows for c in row.cells] for t in new.tables]
assert len(new.inline_shapes)==4
meta=json.loads(src.with_name('article_build_v29.json').read_text())
meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=dst.relative_to(ROOT).as_posix(),
            sha256=sha(dst),editorial_source=src.relative_to(ROOT).as_posix(),
            pdf_export_and_visual_check_pending=True,author_supplied_contribution_wording=True)
meta.pop('review_record',None)
integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
integration['package_files'].append('code/96_apply_author_contribution_20261210.py')
ip=ROOT/'docs/quarterly_fiinpro_integration_20261210_v3.json'
with ip.open('x',encoding='utf-8') as f:json.dump(integration,f,ensure_ascii=False,indent=2)
meta['quarterly_integration']=ip.relative_to(ROOT).as_posix()
with dst.with_name('article_build_v30.json').open('x',encoding='utf-8') as f:json.dump(meta,f,indent=2)
print(json.dumps(dict(document=meta['document'],contribution=replacements[0],disclosure=replacements[1],changed_paragraphs=2,tables_unchanged=True),ensure_ascii=False,indent=2))
