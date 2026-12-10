"""Verify all retained literature bytes and extracted-page counts; not reading completion."""
from pathlib import Path
import csv, hashlib, json
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
with (ROOT/'docs/literature_source_manifest_v2.csv').open(encoding='utf-8-sig',newline='') as f:
    sources=list(csv.DictReader(f))
assert len(sources)==5
for row in sources:
    pdf=ROOT/row['local_pdf']
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()==row['sha256']
    pages=json.loads((ROOT/'outputs/literature_text'/f"{row['source_id']}_pages.json").read_text(encoding='utf-8'))
    assert len(pages)==int(row['pdf_pages'])==len(PdfReader(pdf).pages)
result=dict(pdfs_verified=len(sources),hash_and_page_counts_pass=True,full_reading_claim=False,
    font_mapping_issue='Le_2023_FTU_publisher; use visual page review or separately verified OCR')
(ROOT/'qa/results/literature_archive_v2.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
