"""Apply the final caption change and expose actual R inference evidence."""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json
from docx import Document
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    evidence=ROOT/'outputs/submission/inference_evidence_20261210_v2'
    execution=json.loads((evidence/'execution_manifest.json').read_text())
    assert execution['return_code']==0
    rows=list(csv.DictReader((evidence/'VERIFY_THREE_PVALUES.csv').open(encoding='utf-8-sig')))
    assert len(rows)==3
    settings=json.loads((evidence/'inference_settings.json').read_text())
    lines=['VERIFICATION OF THE THREE PRE-EVENT P-VALUES','',
           'Actual R execution: '+execution['executed_at_utc'],
           'Return code: 0. fixest version: '+settings['fixest_version'],
           'Saved covariance: Clustered (bank), 20 banks, two-sided t(19).',
           'Stored small-sample settings: K.adj=TRUE, K.fixef=nonnested, K.exact=FALSE,',
           'G.adj=TRUE, G.df=min, t.df=min. Stored df.K=31.',
           'These are conventional bank-clustered p-values, not wild-bootstrap p-values.',
           'No coefficient or covariance was re-estimated or replaced.','',
           'Quarter | estimate | standard error | t-statistic | exact p-value']
    for r in rows:
        assert abs(float(r['R_p_value'])-float(r['published_CSV_p_value']))<1e-12
        lines.append(f"{r['year']}Q{r['quarter']} | {r['estimate']} | {r['std_error']} | {r['t_value']} | {r['R_p_value']}")
    lines += ['', 'The exact values round to the article values: 0.000646, 0.004632, 0.009457.',
              'Computation: 2 * pt(abs(estimate / std_error), df=19, lower.tail=FALSE).',
              'VERIFY_THREE_PVALUES.csv compares saved-model, original CSV and t(19) values.',
              'Inference_Evidence/ contains actual stdout, stderr, session, settings, hashes,',
              'and exact paths proving that the older v4 review ZIP already contained these CSVs.',
              'The stderr locale warnings do not change the successful return code or numeric match.','',
              'From the submission package root, with R and its dependencies installed:',
              'Rscript code/R/13_export_inference_evidence_20261210.R outputs/pvalue_check_new',
              'The script falls back to results/cof_ttm_pct_event_study.rds and',
              'results/event_study_coefficients.csv when the original working paths are absent.',
              'Original saved-model SHA256: '+execution['model_sha256'],
              'Original coefficient CSV SHA256: '+execution['original_CSV_sha256'],'',
              'Reference checks: reference_URL_accessibility.csv records 23 distinct URLs.',
              'HTTP 403 means automated access was blocked, not that the reference is invalid.',
              'DOI_registry_metadata.csv records six successful Crossref records and two failed requests.',
              'The two remaining Wiley references were also located on publisher pages via web search:',
              'https://onlinelibrary.wiley.com/doi/10.1002/ijfe.1850',
              'https://onlinelibrary.wiley.com/doi/10.1111/jofi.13013',
              'No citation was replaced merely because a server blocked automated requests.']
    readme=evidence/'READ_ME_PVALUES.txt'
    with readme.open('x',encoding='utf-8') as f:f.write('\n'.join(lines)+'\n')
    src=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v27.docx'
    dst=src.with_name('Group2_Phase2_v28.docx')
    assert not dst.exists()
    before=sha(src);doc=Document(src)
    tail='The burden event-study interactions are -0.2788 in 2023Q2, -0.3562 in 2023Q3 and +0.1599 in 2024Q4. Their movement across the window boundary and eventual sign change further qualify any interpretation based on a single regime coefficient.'
    caption=next(p for p in doc.paragraphs if p.text.startswith('Figure 4.'))
    assert caption.text.endswith(' '+tail)
    caption.text=caption.text[:-len(' '+tail)]
    node=OxmlElement('w:p');caption._p.addnext(node)
    para=Paragraph(node,caption._parent);para.style=doc.styles['Normal']
    run=para.add_run(tail);run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=False
    # Preserve every model-table cell, figure, disclosure and reference.
    old=Document(src)
    assert [[c.text for row in t.rows for c in row.cells] for t in doc.tables]==[[c.text for row in t.rows for c in row.cells] for t in old.tables]
    assert len(doc.inline_shapes)==len(old.inline_shapes)==4
    doc.save(dst);assert sha(src)==before
    meta=json.loads(src.with_name('article_build_v27.json').read_text())
    meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=dst.relative_to(ROOT).as_posix(),
                sha256=sha(dst),editorial_source=src.relative_to(ROOT).as_posix(),
                pdf_export_and_visual_check_pending=True,figure4_interpretation_in_appendix_prose=True)
    meta.pop('review_record',None)
    integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
    added=['code/R/13_export_inference_evidence_20261210.R','code/92_verify_inference_evidence_20261210.py',
           'code/93_finalize_review_evidence_20261210.py']
    added += [p.relative_to(ROOT).as_posix() for p in sorted(evidence.iterdir()) if p.is_file()]
    integration['package_files'] += added
    ip=ROOT/'docs/quarterly_fiinpro_integration_20261210_v1.json'
    with ip.open('x',encoding='utf-8') as f:json.dump(integration,f,indent=2,ensure_ascii=False)
    meta['quarterly_integration']=ip.relative_to(ROOT).as_posix()
    meta['reviewer_evidence']=[dict(source=p.relative_to(ROOT).as_posix(),destination=(''+p.name if p.name in ['READ_ME_PVALUES.txt','VERIFY_THREE_PVALUES.csv'] else 'Inference_Evidence/'+p.name)) for p in sorted(evidence.iterdir()) if p.is_file()]
    with dst.with_name('article_build_v28.json').open('x',encoding='utf-8') as f:json.dump(meta,f,indent=2)
    print(json.dumps(dict(document=meta['document'],tables_unchanged=True,figures=4,actual_R_return_code=0),indent=2))

if __name__=='__main__':main()
