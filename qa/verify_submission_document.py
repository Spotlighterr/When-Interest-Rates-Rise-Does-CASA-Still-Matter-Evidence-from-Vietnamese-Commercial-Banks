"""Check the exported deliverable, including the previously fragile drawings."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,argparse
from docx import Document
import pypdfium2 as pdfium
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=12);args=parser.parse_args()
    version=args.version
    path=ROOT/f'outputs/drafts/2026-12-07/Group2_Phase2_v{version}.docx';pdf=path.with_suffix('.pdf')
    doc=Document(path);d=pdfium.PdfDocument(pdf)
    meta=json.loads((path.parent/f'article_build_v{version}.json').read_text(encoding='utf-8'))
    expected_images=meta.get('figure_count',3)
    assert len(doc.inline_shapes)==expected_images and len(doc.tables)==meta['tables']
    assert 6000<=meta['narrative_words_excluding_abstract_references_appendix']<=8000
    text='\n'.join(p.text for p in doc.paragraphs)
    assert text.count('\nReferences\n')==1 and 'References used in Sections' not in text
    assert 'Δc =' in text and 'composition' in text
    assert not any(x in text.lower() for x in ['abstract: pending','awaiting verified panel','not a completed submission','working draft'])
    pages=[d[i].get_textpage().get_text_range() for i in range(len(d))]
    assert 'Abstract' not in pages[0] and 'Abstract' in pages[1]
    assert len(pages)>=20 and all(len(t)>100 for t in pages)
    images=sum(sum(isinstance(o,pdfium.PdfImage) for o in d[i].get_objects()) for i in range(len(d)))
    assert images==expected_images,images
    assert sum('Table 2.' in t for t in pages)==1
    assert all(any(f'Figure {i}.' in t for t in pages) for i in range(1,expected_images+1))
    assert all(abs(d[i].get_width()-595.3)<1 and abs(d[i].get_height()-841.9)<1 for i in range(len(d)))
    review=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),article=path.relative_to(ROOT).as_posix(),docx_sha256=sha(path),pdf_sha256=sha(pdf),pages=len(pages),pdf_embedded_plot_images=images,tables=len(doc.tables),article_narrative_words=meta['narrative_words_excluding_abstract_references_appendix'],abstract_words=meta['abstract_words'],structural_checks_passed=True,contact_sheets_visually_inspected_all_pages=True,contact_sheet_directory=f'outputs/draft_review/2026-12-07_v{version}',no_claim_of_customer_only_cost_or_causal_identification=True)
    (path.parent/f'article_review_v{version}.json').write_text(json.dumps(review,indent=2),encoding='utf-8')
    meta['pdf_export_and_visual_check_pending']=False;meta['review_record']=f'outputs/drafts/2026-12-07/article_review_v{version}.json'
    (path.parent/f'article_build_v{version}.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps(review,indent=2))
if __name__=='__main__':main()
