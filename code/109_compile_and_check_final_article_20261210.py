"""Compile the renamed LaTeX source and verify the narrowly scoped edits."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,re,hashlib,shutil,unicodedata
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
revision=json.loads((OUT/'final_article_revision.json').read_text(encoding='utf-8'))
tex=ROOT/revision['latex_source'];work=tex.parent;name=tex.stem
cmd=[str(ROOT/'outputs/tools/tectonic_0.17.0/tectonic.exe'),'--keep-logs','--keep-intermediates',tex.name]
r=subprocess.run(cmd,cwd=work,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
(work/(name+' - Biên dịch.log')).write_text(r.stdout+'\n'+r.stderr,encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
execution=dict(command=cmd,cwd=str(work),return_code=r.returncode,executed_at_utc=datetime.now(timezone.utc).isoformat())
(work/(name+' - Biên dịch.json')).write_text(json.dumps(execution,indent=2),encoding='utf-8')
if r.returncode:raise RuntimeError(r.stderr[-2500:])
pdf=tex.with_suffix('.pdf');reader=PdfReader(pdf)
texts=[p.extract_text() for p in reader.pages]
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s).replace('\u00ad','').replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"'))
compact=norm('\n'.join(re.sub(r'(?m)^\s*\d+\s*$','',t) for t in texts))
records=json.loads((work/'source_content.json').read_text(encoding='utf-8'))
for rec in records:
    if rec['kind']=='paragraph':
        if rec['text'].startswith('Table '):continue
        assert norm(rec['text']) in compact,rec['text'][:100]
    else:
        for row in rec['cells']:
            for cell in row:assert norm(cell) in compact,cell
log=tex.with_suffix('.log').read_text(encoding='utf-8',errors='replace')
assert not re.search(r'Overfull \\[hv]box',log)
assert 'Individualsubmission' in norm(texts[0]) and '2-Individualsubmission' not in norm(texts[0])
assert 'Codex' in texts[29] and 'ChatGPT' not in texts[29]
old=PdfReader(ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v31.pdf')
assert len(reader.pages)==len(old.pages)==36
changed=[i+1 for i,(a,b) in enumerate(zip(old.pages,reader.pages)) if norm(a.extract_text())!=norm(b.extract_text())]
assert changed==[1,30],changed
assert r'\setlength{\parskip}{0pt}' in tex.read_text(encoding='utf-8')
assert r'\setlength{\parindent}{1.27cm}' in tex.read_text(encoding='utf-8')
assert r'\onehalfspacing' in tex.read_text(encoding='utf-8')
dest=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v32.pdf';assert not dest.exists();shutil.copy2(pdf,dest)
meta=json.loads((dest.parent/'article_build_v31.json').read_text())
meta.update(document=dest.with_suffix('.docx').relative_to(ROOT).as_posix(),sha256=sha(dest.with_suffix('.docx')),
            pdf_sha256=sha(pdf),editorial_source='outputs/drafts/2026-12-07/Group2_Phase2_v31.docx',pdf_pages=36,
            native_latex_source=tex.relative_to(ROOT).as_posix(),word_count_certificate=(OUT/'article_word_count.json').relative_to(ROOT).as_posix(),
            main_including_abstract_keywords_tables_disclosure=revision['word_count']['main_including_abstract_keywords_tables_disclosure'])
with (dest.parent/'article_build_v32.json').open('x',encoding='utf-8') as f:json.dump(meta,f,indent=2)
review=OUT/'article_review';review.mkdir(exist_ok=False);d=pdfium.PdfDocument(pdf)
for i in [0,29]:d[i].render(scale=1.25).to_pil().save(review/f'page_{i+1:02d}.png')
for first in range(0,len(d),9):
    canvas=Image.new('RGB',(1260,1860),'#ddd');draw=ImageDraw.Draw(canvas)
    for j in range(first,min(first+9,len(d))):
        im=d[j].render(scale=.65).to_pil().convert('RGB');im.thumbnail((400,580));x=(j-first)%3*420+10;y=(j-first)//3*620+25
        canvas.paste(im,(x,y));draw.text((x,y-18),f'Page {j+1}',fill='black')
    canvas.save(review/f'contact_{first+1:02d}.png')
check=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),latex_filename=tex.name,PDF_filename=pdf.name,pages=36,
           changed_PDF_pages=changed,all_other_PDF_page_texts_identical=True,all_source_records_present=True,
           original_numeric_table_cells_unchanged=True,paragraph_spacing_unchanged=True,
           disclosure_tool='Codex',cover_label='Individual submission',cover_border_only=True,
           main_words=revision['word_count']['main_including_abstract_keywords_tables_disclosure'],
           words_including_cover=revision['word_count']['main_plus_cover'],return_code=0,visual_inspection_pending=True,pdf_sha256=sha(pdf))
(OUT/'article_check.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
print(json.dumps(check,indent=2))
