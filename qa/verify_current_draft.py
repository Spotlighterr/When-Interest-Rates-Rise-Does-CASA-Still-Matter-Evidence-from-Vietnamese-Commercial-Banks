"""Current draft structural/PDF checks; record the explicit visual-review boundary."""
from pathlib import Path
import csv,hashlib,json
from docx import Document
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
stem=ROOT/'outputs/drafts/2026-12-04/Group2_Phase2_DRAFT_v9'
docx=stem.with_suffix('.docx');pdf=stem.with_suffix('.pdf')
meta=json.loads(stem.with_suffix('.pdf_export.json').read_text(encoding='utf-8-sig'))
assert hashlib.sha256(docx.read_bytes()).hexdigest().upper()==meta['input_sha256']
assert hashlib.sha256(pdf.read_bytes()).hexdigest().upper()==meta['output_sha256']
doc=Document(docx);pages=PdfReader(pdf).pages
assert len(doc.tables)==2 and len(doc.tables[0].rows)==7 and len(doc.tables[1].rows)==81
assert len(pages)==16
for page in pages:
    assert abs(float(page.mediabox.width)-595.3)<1 and abs(float(page.mediabox.height)-841.9)<1
paragraphs=[*doc.paragraphs,*[p for t in doc.tables for r in t.rows for c in r.cells for p in c.paragraphs]]
for p in paragraphs:
    for run in p.runs:
        if run.text:assert run.font.name=='Times New Roman' and run.font.size.pt==12
text=' '.join(p.extract_text() or '' for p in pages)
assert '04 December 2026' in text and '2412340057' in text and 'NOT A COMPLETED SUBMISSION' in text
for coefficient in ['0.001049','-0.000921','-0.001593','0.005569']:assert coefficient in text
result=dict(docx=docx.relative_to(ROOT).as_posix(),pdf=pdf.relative_to(ROOT).as_posix(),
    source_and_pdf_hashes_match=True,PDF_pages=16,A4_all_pages=True,explicit_TNR12_text_runs=True,
    exploratory_rows=6,pilot_rows=80,all_pages_rendered=True,
    visually_inspected_pages=[1,9,10,16],full_final_proofread_completed=False,submission_ready=False)
(ROOT/'qa/results/current_draft_v9_review.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
