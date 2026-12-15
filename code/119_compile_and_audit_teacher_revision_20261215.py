from pathlib import Path
from datetime import datetime,timezone
import subprocess,json,re,unicodedata,hashlib,shutil,argparse,types
from pypdf import PdfReader
from docx import Document
import pypdfium2 as pdfium
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--version',type=int,default=4);ap.add_argument('--audit-only',action='store_true');args=ap.parse_args()
OUT=ROOT/f'outputs/revision/20261215_report_v{args.version}'
NAME='When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks'
source=OUT/(NAME+'.tex');alias=OUT/'VuDucHuy_Phase2.tex'
cmd=[str(ROOT/'outputs/tools/tectonic_0.17.0/tectonic.exe'),'--keep-logs','--keep-intermediates',alias.name]
if not args.audit_only:
    assert not alias.exists();shutil.copy2(source,alias)
    r=subprocess.run(cmd,cwd=OUT,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=240)
    (OUT/'compile_stdout.txt').write_text(r.stdout,encoding='utf8');(OUT/'compile_stderr.txt').write_text(r.stderr,encoding='utf8')
    record={'command':cmd,'return_code':r.returncode,'executed_at_utc':datetime.now(timezone.utc).isoformat()}
    (OUT/'compile_execution.json').write_text(json.dumps(record,indent=2),encoding='utf8')
else:
    assert alias.read_bytes()==source.read_bytes()
    r=types.SimpleNamespace(returncode=json.loads((OUT/'compile_execution.json').read_text())['return_code'],stdout=(OUT/'compile_stdout.txt').read_text(encoding='utf8'),stderr=(OUT/'compile_stderr.txt').read_text(encoding='utf8'))
assert r.returncode==0,r.stderr[-3000:]
log=alias.with_suffix('.log').read_text(encoding='utf8',errors='replace')
assert not re.search(r'Overfull \\[hv]box',log),re.findall(r'.*Overfull.*',log)
assert not re.search(r'(?m)^(?:!|error:)',r.stderr),r.stderr[-2000:]
pdf=OUT/(NAME+'.pdf')
if not pdf.exists():shutil.copy2(alias.with_suffix('.pdf'),pdf)
assert pdf.read_bytes()==alias.with_suffix('.pdf').read_bytes()
norm=lambda t:re.sub(r'\s+','',unicodedata.normalize('NFKC',t).replace('\u00ad','').replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"'))
reader=PdfReader(pdf);texts=[p.extract_text() for p in reader.pages];whole=norm('\n'.join(re.sub(r'(?m)^\s*\d+\s*$','',t) for t in texts))
records=json.loads((OUT/'source_content.json').read_text(encoding='utf8'));missing=[]
for rec in records:
    if rec['kind']=='paragraph':
        if rec['text'].startswith('Table '):continue
        if norm(rec['text']) not in whole:missing.append(rec['text'][:140])
    else:
        for row in rec['cells']:
            for c in row:
                if norm(c) not in whole:missing.append(c)
assert not missing,missing
doc=Document(OUT/(NAME+'.docx'));main=[];active=False
for p in doc.paragraphs:
    if p.text=='Abstract':active=True
    if p.text=='References':break
    if active:main.append(p.text)
maint='\n'.join(main)
for banned in ['Codex session','researcher\'s instruction','researcher instruction','preliminary v1','Seven incorrectly scaled','Stata 17 executed','requested at the proposal stage','R conventional','Group2','private-bank subsample','share four quarters']:
    assert banned not in '\n'.join(p.text for p in doc.paragraphs),banned
assert 'VuDucHuy_Phase2_Main_Panel.csv' in '\n'.join(p.text for p in doc.paragraphs)
first_mentions=[re.search(r'Figure '+str(i)+r'\b',maint).start() for i in [1,2,3]];assert first_mentions==sorted(first_mentions)
meta=json.loads((OUT/'report_build.json').read_text());assert 6000<=meta['main_words_including_abstract_tables_disclosure']<8000
assert meta['main_words_including_abstract_tables_disclosure']+55<8000
ai=next(p.text for p in doc.paragraphs if p.text.startswith('AI-use disclosure:'));assert norm(ai) in whole
pages={i:[n+1 for n,t in enumerate(texts) if f'Figure {i}.' in t] for i in [1,2,3,4]}
preview=OUT/'visual_review';preview.mkdir(exist_ok=False);d=pdfium.PdfDocument(pdf)
for start in range(0,len(d),9):
    canvas=Image.new('RGB',(1260,1860),'#ddd');draw=ImageDraw.Draw(canvas)
    for j in range(start,min(start+9,len(d))):
        im=d[j].render(scale=.72).to_pil().convert('RGB');im.thumbnail((400,580));x=(j-start)%3*420+10;y=(j-start)//3*620+25;canvas.paste(im,(x,y));draw.text((x,y-18),f'Page {j+1}',fill='black')
    canvas.save(preview/f'contact_{start+1:02d}.png')
for key in ['Table 2','Table 5','Table 6','Individual contribution']:
    candidates=[i for i,t in enumerate(texts) if key in t and i>1]
    if candidates:d[candidates[0]].render(scale=1.3).to_pil().save(preview/(key.replace(' ','_')+'.png'))
check={'PDF_pages':len(reader.pages),'all_source_paragraphs_and_cells_present':True,'main_word_count':meta['main_words_including_abstract_tables_disclosure'],'main_plus_cover_words':meta['main_words_including_abstract_tables_disclosure']+55,'disclosure_unchanged':True,'first_figure_mentions_in_order':True,'figure_caption_pages':pages,'no_overfull_boxes':True,'prohibited_workflow_text_absent':True,'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'docx_sha256':hashlib.sha256((OUT/(NAME+'.docx')).read_bytes()).hexdigest(),'visual_review_pending':True}
(OUT/'report_audit.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(check,ensure_ascii=False,indent=2))
