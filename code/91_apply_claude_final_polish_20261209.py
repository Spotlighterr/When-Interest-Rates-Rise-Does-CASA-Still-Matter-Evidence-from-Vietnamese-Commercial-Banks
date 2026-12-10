"""Apply the final six editorial points; preserve original data and estimates."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re
from docx import Document
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    src=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v26.docx'
    dst=src.with_name('Group2_Phase2_v27.docx')
    if dst.exists():raise FileExistsError(dst)
    before=sha(src);d=Document(src);changes=[]
    def replace_once(old,new):
        matches=[p for p in d.paragraphs if old in p.text]
        assert len(matches)==1,(old,len(matches))
        p=matches[0];original=p.text;p.text=original.replace(old,new)
        changes.append(dict(old=original,new=p.text))
    grammar=0
    for p in d.paragraphs:
        n=len(re.findall(r'\ba episode-window\b',p.text))
        if n:
            original=p.text;p.text=re.sub(r'\ba episode-window\b','an episode-window',original)
            grammar+=n;changes.append(dict(old=original,new=p.text))
    assert grammar==3,grammar
    replace_once('beta_T(E_i * Episode_t) + beta_E(E_i * Later_t)',
                 'beta_1(E_i * Episode_t) + beta_2(E_i * Later_t)')
    replace_once('The equation is estimated separately for the TTM funding-cost proxy',
                 'Here beta_1 and beta_2 measure the exposure-related differences in changes during the episode and later windows relative to the reference window. The equation is estimated separately for the TTM funding-cost proxy')
    replace_once('effective 23 September 2022','in late September 2022')
    replace_once('Figure 1 shows the group trajectories. Across the main panel','Across the main panel')
    replace_once('For descriptive plots, banks are divided once at the median baseline CASA',
                 'Figure 1 shows the group trajectories. Banks are divided once at the median baseline CASA')
    replace_once('Figure 3 displays the descriptive cost-quantity comparison. An additional cross-bank scatter compares changes in the cost proxy with reported non-term balance growth between 2021Q4 and 2023Q2.',
                 'Figure 3 compares changes in the cost proxy with reported non-term balance growth between 2021Q4 and 2023Q2.')
    replace_once('Table 6 and Figure 2 present the pre-event diagnostics. Pre-event diagnostics are especially restrictive for the cost outcome.',
                 'Table 6 and Figure 2 present the pre-event diagnostics, which are especially restrictive for the cost outcome.')
    replace_once('(all clustered p-values below 0.01)',
                 '(R conventional bank-clustered p-values: 0.000646, 0.004632 and 0.009457, respectively)')
    tail='The burden event-study interactions are -0.2788 in 2023Q2, -0.3562 in 2023Q3 and +0.1599 in 2024Q4. Their movement across the window boundary and eventual sign change further qualify any interpretation based on a single regime coefficient.'
    replace_once(' '+tail,'')
    caption=next(p for p in d.paragraphs if p.text.startswith('Figure 4.'))
    caption.text+=' '+tail
    for p in d.paragraphs:
        for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=False
    d.save(dst);assert sha(src)==before
    c=Document(dst);ps=c.paragraphs
    start=next(i for i,p in enumerate(ps) if p.text=='1. Introduction')
    end=next(i for i,p in enumerate(ps) if p.text=='Individual contribution and AI-use disclosure')
    cap=re.compile(r'^(?:Notes:|Table (?:\d+|A\d+)\.|Figure \d+\.)')
    words=sum(len(p.text.split()) for p in ps[start:end] if p.style.name=='Normal' and not cap.match(p.text))
    assert 6000<=words<=8000
    text='\n'.join(p.text for p in ps)
    assert 'a episode-window' not in text and 'beta_T(' not in text and 'beta_E(' not in text
    meta=json.loads(src.with_name('article_build_v26.json').read_text(encoding='utf-8'))
    meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=dst.relative_to(ROOT).as_posix(),sha256=sha(dst),
                editorial_source=src.relative_to(ROOT).as_posix(),narrative_words_excluding_abstract_references_appendix=words,
                pdf_export_and_visual_check_pending=True,three_a_to_an_fixes=True,pre_event_pvalues_rechecked_in_actual_R=True)
    meta.pop('review_record',None)
    integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
    integration['package_files'] += ['code/91_apply_claude_final_polish_20261209.py','code/R/12_verify_pre_event_inference_20261209.R',
        'outputs/drafts/2026-12-09_final_language_v1/baseline_pre_event_R_check.csv',
        'outputs/drafts/2026-12-09_final_language_v1/R_pre_event_check_sessionInfo.txt']
    ip=ROOT/'docs/quarterly_fiinpro_integration_20261209_v9.json';assert not ip.exists()
    ip.write_text(json.dumps(integration,ensure_ascii=False,indent=2),encoding='utf-8')
    meta['quarterly_integration']=ip.relative_to(ROOT).as_posix()
    dst.with_name('article_build_v27.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    dst.with_name('final_polish_changes_v27.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(document=meta['document'],narrative_words=words,grammar_fixes=grammar,model_estimates_changed=False),indent=2))
if __name__=='__main__':main()
