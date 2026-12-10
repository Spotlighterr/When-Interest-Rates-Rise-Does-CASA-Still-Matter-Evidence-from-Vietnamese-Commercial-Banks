"""Shorten the AI-use note; preserve all other manuscript content."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json
from docx import Document
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v28.docx'
dst=src.with_name('Group2_Phase2_v29.docx')
assert not dst.exists()
before=sha(src);doc=Document(src)
matches=[p for p in doc.paragraphs if p.text.startswith('AI-use disclosure:')]
assert len(matches)==1
p=matches[0];old=p.text
new=('AI-use disclosure: OpenAI Codex, Antigravity CLI and Claude were used for research support and manuscript editing. '
     'The author is responsible for the final content.')
p.text=new
for run in p.runs:
    run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=False
doc.save(dst);assert sha(src)==before
original=Document(src);updated=Document(dst)
changes=[(a.text,b.text) for a,b in zip(original.paragraphs,updated.paragraphs) if a.text!=b.text]
assert len(original.paragraphs)==len(updated.paragraphs) and changes==[(old,new)]
assert [[c.text for row in t.rows for c in row.cells] for t in original.tables]==[[c.text for row in t.rows for c in row.cells] for t in updated.tables]
assert len(updated.inline_shapes)==4
meta=json.loads(src.with_name('article_build_v28.json').read_text())
meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=dst.relative_to(ROOT).as_posix(),
            sha256=sha(dst),editorial_source=src.relative_to(ROOT).as_posix(),
            pdf_export_and_visual_check_pending=True,AI_disclosure_shortened=True)
meta.pop('review_record',None)
integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
integration['package_files'].append('code/95_shorten_disclosure_20261210.py')
ip=ROOT/'docs/quarterly_fiinpro_integration_20261210_v2.json'
with ip.open('x',encoding='utf-8') as f:json.dump(integration,f,ensure_ascii=False,indent=2)
meta['quarterly_integration']=ip.relative_to(ROOT).as_posix()
with dst.with_name('article_build_v29.json').open('x',encoding='utf-8') as f:json.dump(meta,f,indent=2)
print(json.dumps(dict(document=meta['document'],changed_paragraphs=1,disclosure=new,tables_unchanged=True),indent=2))
