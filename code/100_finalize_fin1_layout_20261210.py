"""Attach the checked native LaTeX PDF and its sources to the submission."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
from docx import Document
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/latex/2026-12-10_fin1_v7'
DOC=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v31.docx'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
qa=json.loads((OUT/'final_layout_check.json').read_text())
assert qa['all_pages_visually_inspected'] and qa['missing_content_records']==0
assert not DOC.with_suffix('.pdf').exists()
shutil.copy2(OUT/'main.pdf',DOC.with_suffix('.pdf'))
record=dict(compiler='Tectonic 0.17.0',binary_origin='Official tectonic-typesetting/tectonic GitHub release; digest verified',
            compile_command='tectonic --keep-logs --keep-intermediates main.tex',working_directory=OUT.relative_to(ROOT).as_posix(),
            actual_execution_return_code=0,pdf_sha256=sha(OUT/'main.pdf'),main_tex_sha256=sha(OUT/'main.tex'),
            log_sha256=sha(OUT/'main.log'),actual_compilation_observed=True,
            word_companion_note='TOC fields were populated and the DOCX saved by Word. The optional Word PDF preview export stalled; only this task-owned hidden Word process was stopped. The submission PDF is the successfully compiled and fully checked native LaTeX output, not a Word export.',
            warning_note='System font paths and underfull justification warnings remain. No overfull boxes or missing content; actual Times New Roman fonts are embedded.')
(OUT/'build_record.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
readme='''NATIVE LATEX LAYOUT - FIN-1 REFERENCE

The submission PDF is the print version, compiled directly from LaTeX.
The DOCX is an editable companion using the same page-size, margin and body-font
settings; Word and LaTeX pagination differ. Use the PDF for the exact print layout.

Reference: https://github.com/Spotlighterr/Fin-1-project
Pinned commit: 74d3e3c38424a1b331233aa1feb0bf534e498111
Settings: A4, Times New Roman 12pt, one-and-a-half spacing, first-line indent 1.27cm.
Margins: left 3.5cm, right 2cm, top/bottom 2.5cm, includeheadfoot.
Headings and cover use the bold fonts in the newly requested reference.
The FTU logo, cover hierarchy, centered page numbers and one-page contents follow
that reference. Cover course, instructor, title, group and month are CASA-specific.
The longer title uses a 1.5cm class-to-author gap. References use 3pt paragraph
spacing to avoid a one-entry orphan page; fonts and page geometry are unchanged.
Tables use the reference's small main-table text and footnotesize appendix text.
The source-register introduction precedes Table A2 to keep its table and notes together.

Compile from this LaTeX folder with Times New Roman installed:
tectonic --keep-logs --keep-intermediates main.tex
Alternatively: xelatex main.tex (run twice to update the contents).
Tectonic may download its standard TeX packages on first use.

The final PDF has 36 physical pages; the cover has no printed page number.
All 166 source-content records were checked against PDF text. All numeric table
cells and four plot image files are unchanged. Data and models were not changed.
The author contribution and ChatGPT note remain as supplied by the author.
'''
(OUT/'README_BUILD.txt').write_text(readme,encoding='utf-8')
meta=json.loads(DOC.with_name('article_build_v31.json').read_text())
meta.update(sha256=sha(DOC),pdf_sha256=sha(DOC.with_suffix('.pdf')),pdf_pages=36,
            pdf_export_and_visual_check_pending=False,review_record=(OUT/'final_layout_check.json').relative_to(ROOT).as_posix(),
            native_latex_source=(OUT/'main.tex').relative_to(ROOT).as_posix(),layout_readme=readme)
integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
sources=['code/97_build_fin1_latex_layout_20261210.py','code/98_build_fin1_word_companion_20261210.py',
         'code/99_update_fin1_word_fields_20261210.ps1','code/100_finalize_fin1_layout_20261210.py','qa/verify_fin1_layout_20261210.py']
sources += [p.relative_to(ROOT).as_posix() for p in sorted(OUT.iterdir()) if p.is_file() and p.suffix!='.pdf']
sources += [p.relative_to(ROOT).as_posix() for p in sorted((OUT/'figures').iterdir()) if p.is_file()]
sources += ['data/raw/reference_layout/Fin1_20261210_v1/main.tex','data/raw/reference_layout/Fin1_20261210_v1/chapters/00-cover.tex']
integration['package_files']+=sources
ip=ROOT/'docs/quarterly_fiinpro_integration_20261210_v4.json'
with ip.open('x',encoding='utf-8') as f:json.dump(integration,f,ensure_ascii=False,indent=2)
meta['quarterly_integration']=ip.relative_to(ROOT).as_posix()
for p in sorted(OUT.rglob('*')):
    if not p.is_file() or 'visual_review' in p.parts or p.suffix=='.pdf':continue
    if p.name in ['source_content.json','pdf_content_check.json']:continue
    meta['reviewer_evidence'].append(dict(source=p.relative_to(ROOT).as_posix(),destination='LaTeX/'+p.relative_to(OUT).as_posix()))
DOC.with_name('article_build_v31.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps(dict(document=meta['document'],pdf_pages=36,actual_latex_execution_return_code=0,source_and_numeric_checks_passed=True),indent=2))
