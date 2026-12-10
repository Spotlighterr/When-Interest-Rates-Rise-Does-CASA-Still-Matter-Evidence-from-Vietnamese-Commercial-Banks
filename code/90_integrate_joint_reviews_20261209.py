"""Targeted final editorial pass after both Claude and AGY reviews; no re-estimation."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,re
from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=25)
    version=parser.parse_args().version
    agy=ROOT/'docs/agy_v8_review_pending_claude_20261209.md'
    assert agy.is_file(),'Wait for both reviews before revising the manuscript'
    source=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v24.docx'
    target=source.with_name(f'Group2_Phase2_v{version}.docx')
    if target.exists():raise FileExistsError(target)
    d=Document(source);p=list(d.paragraphs);changes=[]
    def setp(i,new):
        assert p[i].text!=new,i
        changes.append(dict(paragraph=i,old=p[i].text,new=new));p[i].text=new
    def after(par,text):
        el=OxmlElement('w:p');par._p.addnext(el);q=Paragraph(el,par._parent)
        q.style='Normal';q.add_run(text);return q
    for i,old,new in [
        (30,'the broader TTM funding-cost proxy funding-cost measure','the broader TTM funding-cost proxy'),
        (59,'The documented COF methodology','The documented FiinPro methodology'),
        (86,'the quarterly TTM funding-cost proxy outcome','the TTM funding-cost proxy'),
        (91,'the provider COF measure','the TTM funding-cost proxy'),
        (114,'TTM funding-cost proxy measure','TTM funding-cost proxy')]:
        assert old in p[i].text,(i,old);setp(i,p[i].text.replace(old,new))
    setp(17,'A targeted literature check on 9 December 2026 used the web search tool available in the Codex session, with publisher records from Wiley and Taylor & Francis and the NBER paper record. Search terms included "Vietnam CASA deposit funding costs 2022 tightening bank quarterly demand deposits study", "Vietnam CASA determinants 2436132 2024" and "Deposit Franchise Runs". This was a bounded public-web check, not a systematic search of Google Scholar or Scopus. It recovered the existing Vietnamese CASA literature and the foundation paper; the gap claim concerns the narrower bank-quarter comparison pursued here.')
    setp(49,'The episode indicator covers 2022Q3-2023Q2, termed the tightening-and-adjustment window; the later indicator covers 2023Q3-2024Q4. The reference window is 2021Q1-2022Q2. The SBV raised the refinancing rate from 4% to 5% effective 23 September 2022 and from 5% to 6% effective 25 October 2022 (Kim Loan, 2022; Huong Giang, 2022). It began cutting some policy rates in March 2023 and lowered the refinancing rate from April through June (State Bank of Viet Nam, 2023, Appendix 1, p. 62). The episode window therefore combines late-2022 tightening with subsequent deposit-cost adjustment and initial rate reductions. This timing qualification applies to quarterly expenses as well as the overlapping TTM proxy. The windows are operational comparisons, not dates of uninterrupted policy tightening or identified policy-rate shocks.')
    setp(75,'Interpretation also depends on timing and measurement. A trailing-twelve-month measure incorporates earlier quarters and can remain elevated after contemporaneous market rates fall. The higher raw cost average in the later window therefore does not identify the effect of policy-rate reductions. The regression compares changes in the broad TTM funding-cost proxy across banks with different initial CASA, rather than estimating pass-through into the realized rate on each customer-deposit category.')
    setp(78,'The later-window interaction is -0.0227 (clustered p=0.594; wild p=0.607). Neither window provides clear evidence of stronger differential balance retention, and the intervals leave effects of either sign possible. Quarter fixed effects absorb common balance growth, so these estimates concern the additional association with baseline CASA.')
    setp(74,'The null-imposed wild-cluster bootstrap gives p=0.318 for the episode interaction and p=0.511 for the later-window interaction (+0.1070 percentage points, clustered p=0.300). Both estimates are imprecise. Lower funding-cost levels among high-CASA banks can coexist with uncertain exposure-related changes across the windows.')
    setp(97,'The sensitivity analysis varies controls, exposure measurement, outcome transformations and sample composition. Table 5 summarizes the principal estimates. The discussion focuses on whether signs and substantive conclusions survive these changes, rather than treating each specification as an independent test of the preferred mechanism.')
    setp(105,'For log non-term balances, the joint pre-event p-value is 0.160 and the placebo p-value is 0.707. These tests do not detect comparable differential dynamics in the quantity outcome, although their precision is limited. The failed cost diagnostics remain a separate obstacle to causal interpretation.')
    # Exact phrase substitutions avoid changing substrings within ordinary words.
    replacements={
      'The later comparison interaction':'The later-window interaction',
      'during later comparison':'in the later window',
      'During later comparison':'In the later window',
      'tightening and later comparison interactions':'episode-window and later-window interactions',
      'the pre-tightening, tightening and later comparison regimes':'the reference, episode and later windows',
      'During tightening':'In the episode window',
      'during tightening':'in the episode window',
      'tightening interactions':'episode-window interactions',
      'tightening interaction':'episode-window interaction',
      'tightening p-value':'episode-window p-value',
      'tightening coefficients':'episode-window coefficients',
      'Tightening coefficients':'Episode-window coefficients',
      'tightening cost coefficient':'episode-window cost coefficient',
      'tightening coefficient':'episode-window coefficient',
      'exposure-by-tightening coefficient':'exposure-by-episode coefficient',
      'Tight_t':'Episode_t','Ease_t':'Later_t',
      'tightening and easing':'episode and later',
    }
    for par in d.paragraphs:
        old=par.text;new=old
        for a,b in replacements.items():new=new.replace(a,b)
        if new!=old:
            assert not par._p.xpath('.//w:drawing')
            par.text=new
    # Cross-references live next to the passages that interpret each exhibit.
    for index,prefix in [(68,'Figure 1 shows the group trajectories. '),
                         (73,'Table 2 reports the principal estimates. '),
                         (91,'Table 4 reports the quarterly expense specifications. '),
                         (104,'Table 6 and Figure 2 present the pre-event diagnostics. '),
                         (83,'Figure 3 displays the descriptive cost-quantity comparison. ')]:
        assert p[index].style.name=='Normal',(index,p[index].style.name)
        p[index].text=prefix+p[index].text
    after(p[86],'The supplementary files separately report sixteen main-window quarterly STB all-deposit accounting approximations. They use the same customer-plus-interbank scope, but differ in frequency from the ten half-year observations in Table 3. The half-year illustration is discussed here; the quarterly series remains a single-bank supplement.')
    p[68].text=p[68].text.replace('4.2475%','4.25%')
    p[104].text += ' Relative to 2022Q2, the cost interactions in 2021Q1-Q3 are -0.1550, -0.1148 and -0.0955 percentage points per ten-percentage-point CASA difference (all clustered p-values below 0.01). Thus, the exposure-cost relationship already differed before the late-2022 increases; the event-window change cannot be isolated from those earlier dynamics.'
    p[93].text += ' The burden event-study interactions are -0.2788 in 2023Q2, -0.3562 in 2023Q3 and +0.1599 in 2024Q4. Their movement across the window boundary and eventual sign change further qualify any interpretation based on a single regime coefficient.'
    p[120].text += ' If high-CASA banks also faced larger corporate balance drawdowns, their measured retention coefficient could combine franchise strength with an adverse client-composition shock; replacing cheap balances could also push measured costs upward. Without comparable corporate shares, the direction and size of the net bias cannot be established.'
    d.tables[7].rows[5].cells[1].text='FiinPro NB151, exported 8 December 2026, for the main quarterly extension; separate manual extracts retained for source checks'
    d.tables[7].rows[5].cells[2].text='Counterparty scope unresolved for nineteen banks; quarter/FY flags retained; no pooled customer-only rate'
    assert 'increasing insured and uninsured deposit betas' in p[117].text
    setp(117,p[117].text.replace('Their U.S. evidence also shows increasing insured and uninsured deposit betas over the steep hiking cycle: Table I, Panel B reports means of 0.216 and 0.332 in December 2021, rising to 0.332 and 0.571 by February 2024.','Table I, Panel B of the author-hosted journal proof reports insured and uninsured deposit betas of 0.216 and 0.332 in December 2021, and 0.332 and 0.571 in February 2024.'))
    disclosure=next(q for q in d.paragraphs if q.text.startswith('AI-use disclosure:'))
    disclosure.text=('AI-use disclosure: OpenAI Codex assisted with source searches, literature synthesis, data preparation, R programming and execution, and drafting and editing; it also checked 6,600 original workbook cells. Antigravity CLI (Gemini 4 Neon, Medium) assisted with statement-image checks, extraction and supplementary R execution. Claude reviewed drafts for writing, structure and interpretation. Reported bank data form the empirical sample; synthetic software-test fixtures are excluded. The author is responsible for deciding which suggestions to adopt and for the submitted content.')
    # Define the exact operational dates in both regression-table notes.
    for par in d.paragraphs:
        if par.text.startswith('Notes: Exposure is measured per 10 percentage points') or par.text.startswith('Notes: All specifications have 20 bank clusters.'):
            par.text += ' Episode = 2022Q3-2023Q2; Later = 2023Q3-2024Q4; reference = 2021Q1-2022Q2.'
    caption=next(q for q in d.paragraphs if q.text.startswith('Table 5.'))
    caption.text=caption.text.replace('Tightening-interaction','Episode-interaction')
    # Add two official policy-news citations and sort the entire reference list.
    allp=list(d.paragraphs);rs=next(i for i,q in enumerate(allp) if q.text=='References')
    re_=next(i for i,q in enumerate(allp) if q.text.startswith('Appendix A.'))
    refp=[q for q in allp[rs+1:re_] if q.text.strip()]
    refs=[q.text for q in refp]+[
      'Huong Giang. (2022, October 25). Central bank raises interest rates by 1%. Government News. https://en.baochinhphu.vn/central-bank-raises-interest-rates-by-1-111221025093654358.htm',
      'Kim Loan. (2022, September 23). SBV raises interest rates by 1% to curb inflation. Government News. https://en.baochinhphu.vn/sbv-raises-interest-rates-by-1-to-curb-inflation-11122092317005219.htm']
    refs=sorted(refs,key=str.casefold)
    allp[rs].paragraph_format.page_break_before=True
    for q,text in zip(refp,refs):q.text=text
    last=refp[-1]
    for text in refs[len(refp):]:last=after(last,text)
    for part in d.part.package.parts:
        el=getattr(part,'_element',None)
        if el is not None:
            for tag in ['w:b','w:bCs']:
                for n in el.iter(qn(tag)):n.set(qn('w:val'),'0')
    for st in d.styles:
        if hasattr(st,'font'):st.font.bold=False
    for q in d.paragraphs:
        for r in q.runs:r.font.name='Times New Roman';r.font.size=Pt(12);r.bold=False
    d.save(target)
    c=Document(target);cp=c.paragraphs
    start=next(i for i,q in enumerate(cp) if q.text=='1. Introduction');end=next(i for i,q in enumerate(cp) if q.text=='Individual contribution and AI-use disclosure')
    caption=re.compile(r'^(?:Notes:|Table (?:\d+|A\d+)\.|Figure \d+\.)')
    words=sum(len(q.text.split()) for q in cp[start:end] if q.style.name=='Normal' and not caption.match(q.text))
    assert 6000<=words<=8000
    abstract_index=next(i for i,q in enumerate(cp) if q.text=='Abstract')
    meta=json.loads(source.with_name('article_build_v24.json').read_text(encoding='utf-8'))
    meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=target.relative_to(ROOT).as_posix(),sha256=sha(target),
                editorial_source=source.relative_to(ROOT).as_posix(),narrative_words_excluding_abstract_references_appendix=words,
                abstract_words=len(cp[abstract_index+1].text.split()),references=len(refs),pdf_export_and_visual_check_pending=True,
                joint_reviews=['docs/agy_v8_review_pending_claude_20261209.md','Claude second review attachment 300383f8-0d08-479e-a0b3-a3e05b139a44'])
    meta.pop('review_record',None)
    integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
    extra=['code/90_integrate_joint_reviews_20261209.py','data/raw/literature/DSSW_2026_author_proof.pdf',
           'data/raw/literature/DSSW_2026_author_proof.json','data/raw/literature/VGP_SBV_hike_20220923_20261209.html',
           'data/raw/literature/VGP_SBV_hike_20221025_20261209.html','data/raw/literature/VGP_SBV_hikes_source_record_20261209.json']
    integration['package_files']+=extra
    ip=ROOT/f'docs/quarterly_fiinpro_integration_20261209_v{version-18}.json';assert not ip.exists()
    ip.write_text(json.dumps(integration,ensure_ascii=False,indent=2),encoding='utf-8')
    meta['quarterly_integration']=ip.relative_to(ROOT).as_posix()
    target.with_name(f'article_build_v{version}.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    target.with_name(f'joint_review_changes_v{version}.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(document=meta['document'],narrative_words=words,abstract_words=meta['abstract_words'],references=len(refs),model_estimates_changed=False),indent=2))
if __name__=='__main__':main()
