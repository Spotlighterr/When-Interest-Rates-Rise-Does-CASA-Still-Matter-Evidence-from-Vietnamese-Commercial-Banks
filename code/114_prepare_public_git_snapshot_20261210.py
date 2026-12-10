"""Publish code and final artifacts without licensed inputs or private template decks."""
from pathlib import Path
import shutil,json,hashlib,csv,io,re,subprocess
ROOT=Path(__file__).resolve().parents[1]
TARGET=Path(r'C:\Users\Spotlighter\Downloads\CASA_Git_Publication_20261210')
assert (TARGET/'.git').is_file()
assert subprocess.check_output(['git','branch','--show-current'],cwd=TARGET,text=True).strip()=='main'
assert not (TARGET/'README.md').exists()
def cp(source,relative):
    dst=TARGET/relative;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dst)
for folder in ['code','qa']:
    for p in (ROOT/folder).rglob('*'):
        if p.is_file() and p.suffix.lower() in {'.py','.r','.ps1','.do','.csv','.json','.md'} and not any(x in p.parts for x in ['_archive','__pycache__']):cp(p,p.relative_to(ROOT))
for p in (ROOT/'docs').glob('*'):
    if p.is_file() and p.suffix.lower() in {'.md','.json','.csv'} and not any(x in p.name.lower() for x in ['claude','agy','joint_review','submission_editorial']):cp(p,p.relative_to(ROOT))
for p in (ROOT/'CONTEXT').rglob('*'):
    if p.is_file() and p.suffix.lower() in {'.md','.csv','.json','.txt'}:cp(p,p.relative_to(ROOT))
for name in ['AGENTS.md','00_START_HERE.md','CASA_Phase2.Rproj','renv.lock','requirements.txt']:
    if (ROOT/name).is_file():cp(ROOT/name,name)

out=ROOT/'outputs/handoff/20261210_v1'
manifest=json.loads((out/'named_delivery_manifest.json').read_text(encoding='utf8'))
delivery=Path(manifest['delivery_directory']);release=Path('deliverables/2026-12-10')
for p in delivery.iterdir():
    if not p.is_file() or p.suffix.lower() not in {'.pdf','.docx','.pptx','.tex'}:continue
    if 'Thuyết trình' in p.name and 'v2' not in p.name:continue
    cp(p,release/p.name)
for p in (delivery/'figures').rglob('*'):
    if p.is_file():cp(p,release/'figures'/p.relative_to(delivery/'figures'))
for name in ['article_word_count.json','consulting_handoff_check_v7.json','consulting_design_audit_v7.json','presentation_content.json']:
    cp(out/name,Path('verification')/name)
for name in ['model_coefficients.csv','wild_bootstrap_pvalues.csv','pretrend_tests.csv','event_study_coefficients.csv','group_quarter_trends.csv']:
    cp(ROOT/'outputs/submission/20261207T212648Z'/name,Path('results/baseline')/name)
for name in ['table_new_fiinpro_main_and_robustness.csv','table_new_fiinpro_wild_bootstrap_9999.csv','table_new_fiinpro_pretrend_tests.csv','table_new_fiinpro_event_study_coefficients.csv']:
    cp(ROOT/'outputs/submission/agy_new_fiinpro_20261208'/name,Path('results/quarterly_expense')/name)

(TARGET/'.gitignore').write_text('''__pycache__/
*.pyc
.venv/
.env
.env.*
*.lic
.R-library/
.Rproj.user/
.Rhistory
.RData
fiinpro/
data/raw/vendor/
data/processed/vendor/
data/processed/fiinpro_new_*
outputs/
logs/
*.zip
~$*
''',encoding='utf8')
(TARGET/'.gitattributes').write_text('* -text\n',encoding='utf8',newline='')
name=json.loads((out/'final_article_revision.json').read_text(encoding='utf8'))['filename_title']
base='deliverables/2026-12-10/'+name
readme=f'''# When Interest Rates Rise, Does CASA Still Matter?

Evidence from Vietnamese Commercial Banks. Individual FTU TCHE442 submission by Vũ Đức Huy.

## Current submission - 10 December 2026

- [Report PDF](<{base}.pdf>) and [editable Word](<{base}.docx>).
- [Presentation v2](<{base} - Thuyết trình v2.pptx>) and [slide PDF](<{base} - Thuyết trình v2.pdf>).
- [Vietnamese study guide](<{base} - Học bài.pdf>).

The report has 36 pages. The main article has 7,897 whitespace-separated words,
including abstract, main tables and disclosure; 7,952 including the cover.
TOC, references and appendices are excluded from that limit. See `verification/article_word_count.json`.

The presentation has 16 slides for approximately 15 minutes. Twelve slides use
the original top-bar master. English speaker prompts are in PowerPoint Notes;
enable Presenter View. Native PowerPoint rendering and text-bound checks passed.

## Findings and boundaries

The estimation panel covers 20 commercial banks and 320 quarters during 2021-2024,
with pre-event 2020 CASA exposure. Higher-CASA banks have lower descriptive cost
levels; the main estimates do not establish smaller cost increases or stronger
non-term balance retention. Differential pretrends and concurrent shocks prevent
causal interpretation. Category-level realized rates are unavailable for the
composition-versus-repricing decomposition. Corporate-deposit controls are not
included; candidate catalog fields still require coverage and definition checks.

## Files and reproduction

`code/` contains acquisition, cleaning, R analysis and document/slide-building
programs. `qa/` contains checks. `results/` contains aggregate model outputs used
in the report, including the reported wild-cluster bootstrap results.
The named LaTeX source, cover and figures accompany the report.

This public snapshot excludes licensed FiinPro exports, observation-level vendor
panels, the private replication ZIP, original internal design decks and temporary
files. A complete analysis rerun requires legitimately obtained inputs matching
the scripts' schemas and local directory structure. Their exclusion is intentional;
this repository does not claim a clean-machine rerun using public files alone.
The original presentation templates are local inputs; the editable derivative is
included. R ran locally; no Stata execution is claimed.

This snapshot is published on `main`. Earlier local history, including large source
archives, remains preserved separately in the original working repository.
'''
(TARGET/'README.md').write_text(readme,encoding='utf8')
(TARGET/'README_VI.md').write_text(f'''# Bộ nộp CASA - Vũ Đức Huy

Bản hiện hành ngày 10/12/2026 nằm trong [deliverables/2026-12-10](deliverables/2026-12-10).
Dùng file Thuyết trình v2: 16 slide / khoảng 15 phút, 12 trang dùng thanh tiêu đề
phía trên, có Notes tiếng Anh. PDF báo cáo có 36 trang; tài liệu học tiếng Việt 22 trang.

Code nằm trong `code`, kiểm tra trong `qa`, kết quả tổng hợp trong `results`.
Dữ liệu FiinPro có giấy phép, panel từng ngân hàng/quý, ZIP tái lập đầy đủ và
các mẫu nội bộ gốc được giữ ở máy, không đưa vào bản công khai.
Muốn chạy lại toàn bộ phân tích cần đầu vào được cấp quyền hợp lệ. Bản Git này
không được mô tả là có thể tái lập toàn bộ chỉ với các file công khai.

Đã có kết quả R thực tế cho 20 ngân hàng / 320 quan sát. Bài nêu rõ giới hạn
pretrend, phạm vi chi phí lãi, phân rã chưa xác định và kiểm soát tiền gửi doanh nghiệp.
Chưa thực hiện nộp LMS hoặc gửi email. Xem README tiếng Anh và thư mục verification
để đối chiếu kết quả, số từ và kiểm tra slide.
''',encoding='utf8')

secret_patterns=[re.compile(r'gh[pousr]_[A-Za-z0-9]{30,}'),re.compile(r'github_pat_[A-Za-z0-9_]{30,}'),re.compile(r'AKIA[0-9A-Z]{16}'),re.compile(r'sk-(?:proj-)?[A-Za-z0-9_-]{32,}')]
records=[]
for p in TARGET.rglob('*'):
    if not p.is_file() or p.name=='.git':continue
    rel=p.relative_to(TARGET).as_posix();b=p.read_bytes()
    assert len(b)<50_000_000,(rel,len(b))
    if p.suffix.lower() in {'.py','.r','.ps1','.json','.md','.txt','.csv','.tex'}:
        t=b.decode('utf-8-sig',errors='replace')
        assert not any(rx.search(t) for rx in secret_patterns),'Potential credential pattern: '+rel
    assert not any(x in rel for x in ['_template_original.pptx','delivery_backup','fiinpro_new_quarterly_analysis_panel'])
    records.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=['path','bytes','sha256'],lineterminator='\n');w.writeheader();w.writerows(sorted(records,key=lambda x:x['path']))
(TARGET/'MANIFEST_SHA256.csv').write_text(buf.getvalue(),encoding='utf-8-sig',newline='')
print(json.dumps({'files':len(records)+1,'megabytes':round(sum(x['bytes'] for x in records)/1e6,2),'worktree':str(TARGET),'current_presentation_sha256':hashlib.sha256(Path(manifest['current_presentation']).read_bytes()).hexdigest()},ensure_ascii=False))
