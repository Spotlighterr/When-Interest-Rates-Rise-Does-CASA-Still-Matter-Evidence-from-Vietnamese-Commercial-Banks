"""Apply source-supported Claude feedback to a new version; never change estimates."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, csv, hashlib, json, re
import pandas as pd
from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=21)
    version=parser.parse_args().version
    source=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v20.docx'
    target=source.with_name(f'Group2_Phase2_v{version}.docx')
    if target.exists():raise FileExistsError(target)
    source_sha=sha(source)
    d=Document(source);p=list(d.paragraphs);changes=[]
    def setp(i,text,reason='Claude editorial feedback'):
        old=p[i].text;p[i].text=text;changes.append(dict(paragraph=i,old=old,new=text,reason=reason))
    def after(par,text):
        node=OxmlElement('w:p');par._p.addnext(node);new=Paragraph(node,par._parent)
        new.style='Normal';new.add_run(text);return new
    def remove(i):
        changes.append(dict(paragraph=i,old=p[i].text,new='',reason='Remove repetitive prose'))
        p[i]._element.getparent().remove(p[i]._element)
    setp(6,'Prepared: 9 December 2026','Current editorial revision date') if p[6].text.startswith('Prepared:') else None
    setp(14,p[14].text.replace('The analysis consequently examines differential bank-level associations across the episode rather than attributing every change to monetary policy.','The analysis therefore reports differential associations across banks, not isolated policy effects.'))
    setp(17,'The cost evidence combines a broad TTM funding-cost proxy with quarterly reported deposit-interest expense. The quarterly specifications control expense amounts for deposit volumes and examine expense relative to assets. The quantity outcome is the reported non-term customer-deposit balance. These operational measures provide broad coverage, while differences in expense scope and non-term savings definitions limit comparability across banks.')
    setp(18,'The balanced panel contains 320 observations from 20 banks. Per ten-percentage-point higher initial CASA, the main interactions are +0.088 percentage points for the TTM funding-cost proxy and +0.025 log points for reported non-term deposits, with wild-bootstrap p-values of 0.318 and 0.424. Quarterly expense specifications give different signs depending on the normalization. Higher-CASA banks have lower funding-cost levels, but the evidence for smaller subsequent increases or stronger balance retention is inconclusive.')
    setp(19,'The cost pretrend test rejects equal exposure-related pre-event dynamics (p=0.0078). Together with the unresolved accounting scopes, this limits interpretation to associations. The paper develops the hypotheses, describes the data and model, reports results and robustness checks, and compares the Vietnamese evidence with the deposit-franchise literature.')
    remove(20)
    after(p[16],'A targeted literature check on 9 December 2026 used a public web search index and publisher/NBER records with the terms "Vietnam CASA deposit funding costs 2022 tightening bank quarterly demand deposits study", "Vietnam CASA determinants 2436132 2024" and "Deposit Franchise Runs". It recovered the existing Vietnamese CASA literature and the foundation paper. This bounded check supports the narrower comparison pursued here, rather than an exhaustive claim that no related Vietnamese study exists.')
    setp(33,p[33].text.replace(' The number of archived reports or extracted cells is not counted as an equivalent number of validated regression observations.',''))
    setp(34,p[34].text.replace('VietABank is excluded','VietABank (VAB) is excluded'))
    setp(36,p[36].text.replace('Accordingly, the main text calls NB121 the provider-reported non-term customer-deposit balance. It does not silently relabel it as a fully harmonized broad CASA numerator.','NB121 is therefore called the reported non-term customer-deposit balance, not a harmonized savings-inclusive CASA numerator.'))
    setp(38,'The main cost outcome is FiinPro indicator RT0287, termed the TTM funding-cost proxy throughout the paper. It is a provider-calculated trailing-twelve-month funding-cost measure, expressed in percentage points. Its broad liability coverage extends beyond customer deposits, and its numerator and denominator have not been independently reconstructed. It is therefore used to compare reported funding costs across banks rather than to measure a customer-only realized deposit rate.')
    setp(39,'Adjacent observations of the TTM funding-cost proxy share four quarters of underlying information. This smooths repricing and can delay the measured response after market rates turn. Regime coefficients describe this smoothed adjustment rather than an immediate policy-rate pass-through. The quarterly expense extension removes that four-quarter overlap, although its expense scope and its response to liability composition remain separate concerns. Bank clustering addresses within-bank dependence, not these measurement differences.')
    setp(40,'Quarter-only expense flows are accepted when reported directly or derived by subtracting the immediately preceding cumulative period within the same fiscal year and reporting scope. Annual totals remain distinct from fourth-quarter flows. The source extracts retain the cumulative inputs, calculations and counterparty-scope qualifications for each reconstruction.')
    setp(41,'Each extract records the bank, period, report scope, title, source location, note, printed/PDF page, unit and transformation. Raw and normalized values are separate. Consolidated and separate reports are kept distinct; corrections and quarantines remain visible in the source register. Appendix B describes the audit files and cell-level coverage.')
    setp(42,'Secondary specifications add lagged log assets and gross customer loans divided by customer deposits, or the provider equity-to-assets ratio. The loan-to-customer-deposit ratio is an accounting control, not every regulatory definition of LDR. Less certain source scopes and missing controls reduce some complete-case samples, so these models are treated as sensitivity checks.')
    setp(43,'The exports were obtained in December 2026 and may incorporate later revisions to historical statements. Exposure refers to the 2020 observation period, not the information available to investors in 2020. Original workbook coordinates, hashes and correction records are retained in the replication package.')
    setp(44,'The 8 December export supplies positive quarterly deposit-interest expense (NB151) for all 320 main observations and five customer-deposit components. The sum of four quarterly expenses agrees with the annual amount within VND 2 million in 72 of 80 bank-years. Eight cases are flagged for sensitivity checks rather than adjusted to force agreement. Only STB has documentary support for a matching all-deposit accounting rate; comparable rate fields for the other nineteen banks remain missing.')
    setp(49,'The first indicator covers the tightening-and-adjustment window, 2022Q3-2023Q2; the second covers the later comparison window, 2023Q3-2024Q4. The reference period is 2021Q1-2022Q2. These are the original operational windows, not dates of uninterrupted policy tightening. The SBV began cutting some policy rates in March 2023 and lowered the refinancing rate from April through June (State Bank of Viet Nam, 2023, Appendix 1, p. 62). The first window thus combines late-2022 tightening with subsequent deposit-cost adjustment and early easing. This timing qualification applies to quarterly expenses as well as the overlapping TTM proxy. The coefficients compare bank trajectories across these windows rather than identify a policy-rate shock.')
    setp(51,'The baseline omits additional controls to retain the balanced sample and avoid dependence on less fully reconciled stock variables. Controlled models add lagged size and the loan-to-customer-deposit ratio, with equity-to-assets considered separately. Lagging a variable limits contemporaneous accounting links but does not make it independent of earlier shocks. Each specification reports its complete-case sample.')
    setp(52,'Standard errors are clustered by bank. With only 20 clusters, the principal interactions are also evaluated using a null-imposed wild-cluster bootstrap with Webb weights and 9,999 draws. Both conventional and bootstrap inference are reported. The 320 repeated observations describe bank trajectories, while baseline exposure varies across only twenty institutions.')
    setp(53,'The event study interacts fixed exposure with individual quarters, using 2022Q2 as the reference. A bank-clustered joint test covers the five pre-event interactions from 2021Q1 through 2022Q1. The estimates visualize differential trajectories; a failed rejection would not establish parallel trends. The significant cost pretrend is retained as evidence against a causal interpretation.')
    setp(54,'Robustness checks use 2021 exposure, year-on-year changes, pre-event placebo interactions and leave-one-bank-out estimates. These assess baseline-year sensitivity, seasonality and influential banks. The 2021 exposure is closer to the event and may already reflect adjustment. The checks evaluate stability within the observed design; they do not introduce exogenous exposure variation.')
    setp(55,'Excluding ACB, HDB and EIB leaves 17 banks and 272 observations. This checks sensitivity to documented differences between the reported non-term line and the preferred savings-inclusive concept. It does not certify identical definitions for the remaining banks. Full-sample and restricted estimates are reported together, including changes in precision after the sample shrinks.')
    setp(56,'SCB-related stress, corporate-bond disruption, corporate depositor concentrations and banks\' funding strategies may affect high- and low-CASA banks differently. Quarter effects absorb common shocks but not heterogeneous exposure to them. No comparable corporate-deposit-share control is available in the submitted panel. The coefficients therefore describe associations, not the effect of a policy shock or of a managerial intervention that raises CASA.')
    setp(57,'H1 predicts a negative cost interaction and H2 a positive log-balance interaction. Confidence intervals, rather than point signs alone, determine how strongly the data speak to either prediction. Lower cost levels and smaller cost increases are distinct outcomes. The available measures permit tests of the proxy-outcome predictions, while the customer-deposit mechanism and structural franchise model remain untested.')
    setp(72,p[72].text.replace('It also remains compatible with a modest negative association and should not be presented as proof that a funding advantage disappears.','The confidence interval includes modest negative values, so a funding advantage cannot be ruled out.'))
    setp(78,'Reported non-term balances do not have a uniform savings-inclusive definition across banks. Aggregate balances also do not reveal whether customers transferred funds to the same bank\'s term accounts or withdrew to another institution. H2 concerns the amount recorded in the reported category; individual loyalty, account switching and bank runs are not observed.')
    after(p[80],'Because baseline exposure is itself a CASA ratio, the share regression may partly reflect mean reversion: banks with high initial CASA have more room to fall. Measuring exposure in 2020 separates it from the outcome window but does not eliminate that possibility. The share results are treated as descriptive.')
    setp(83,p[83].text.replace("A supplementary review of Sacombank's consolidated statements constructs ten matched-scope half-year observations for 2020-2024.","Sacombank's consolidated statements provide ten matched-scope half-year observations for 2020-2024 (Sacombank, 2020a, 2020b, 2021a, 2021b, 2022a, 2022b, 2023a, 2023b, 2024a, 2024b)."))
    setp(115,'Drechsler et al. (2026) find that the deposit franchise can offset asset losses while depositors stay, yet its loss can expose a bank to runs when rates are high. Their U.S. evidence also shows increasing insured and uninsured deposit betas over the steep hiking cycle: Table I, Panel B reports means of 0.216 and 0.332 in December 2021, rising to 0.332 and 0.571 by February 2024. The Vietnamese result is narrower. A high initial CASA share accompanies lower funding-cost levels, but does not reliably predict a smaller subsequent cost increase or stronger reported balance retention. The first pattern accords with cheap deposits having funding value; the second does not establish the resilience that the Vietnamese hypotheses predicted. Differences in outcomes and setting matter: this study observes broad accounting indicators rather than insured/uninsured betas, deposit-franchise values or run exposure. The 2022 Vietnamese policy episode also coincided with SCB and corporate-bond stress. These differences prevent a direct rejection of the foundation model. They instead show why a low initial funding cost alone is insufficient evidence of protection through a tightening cycle.')
    setp(116,"Expense scope is central to this distinction. Sacombank's reviewed 2022 six-month note includes customer deposits and deposits from other credit institutions (Sacombank, 2022a). Dividing that expense by customer deposits alone would mismatch the numerator and denominator. Other banks' shorter labels leave the counterparty coverage unresolved. Correctly subtracting cumulative figures can yield a quarterly expense flow without establishing a comparable customer-only deposit rate.")
    setp(117,'Composition and within-category repricing remain unidentified. Both realized category rates and compatible average balances are required for the identity in Section 4. Reported CASA changes describe the deposit mix, but do not quantify its contribution to cost movements. Advertised rates and regulatory ceilings cannot supply the missing realized rates. Likewise, persistence in the broad TTM funding-cost proxy cannot separate repricing from changes in the covered liability mix.')
    setp(118,'The sample represents twenty observable commercial banks rather than the entire banking system. Agribank is excluded by researcher instruction, and VietABank (VAB) fails the baseline-coverage rule after suspect zero-CASA entries are quarantined. Disclosure availability and definition screens may therefore select the sample. Corporate depositor concentration, SCB-related stress and bond-market exposure remain potential explanations for heterogeneous changes, alongside the differential cost trends visible before the episode.')
    setp(119,'For bank assessment, the results favor examining cost changes and deposit balances alongside the headline CASA ratio. Within this sample, a high initial ratio accompanies cheaper funding levels but provides uncertain evidence of subsequent resilience. More consistent disclosure of expense counterparties, cumulative-period coverage and deposit categories would permit a closer test of the proposed mechanism. The present estimates do not quantify the causal benefit of raising CASA.')
    setp(120,'The quarterly results reinforce the importance of the denominator. Expense relative to assets depends on the funding-to-asset ratio and liability mix, whereas conditional log expense holds a measured deposit base fixed. Their differing signs are compatible with several accounting changes. The 289 provider-reported zero savings-component cells are retained as reported, not interpreted as proof that non-term savings are absent.')
    setp(123,p[123].text+' The composition-versus-repricing decomposition requested at the proposal stage is not estimated because comparable realized category rates and average balances were not found in the inspected sources. It remains the main unmet design requirement. The results should be read as associations with reported funding indicators.')
    setp(125,'Vũ Đức Huy supplied the licensed FiinPro exports, set sample preferences including the inclusion of ABBank and exclusion of Agribank, selected total customer non-term deposits as the preferred CASA concept, and confirmed the individual submission arrangement with the instructor. He retains responsibility for the research decisions and submitted interpretation.')
    setp(126,'AI-use disclosure: OpenAI Codex and Antigravity CLI assisted with source searches, data extraction and preparation, R programming and execution, and drafting and editing. Claude reviewed a draft. The author remains responsible for the submitted content.')
    remove(127)
    # Same-author/year reference suffixes, preserving source titles and URLs.
    for i in range(140,150):
        year=2020+(i-140)//2;suffix='a' if i%2==0 else 'b'
        setp(i,p[i].text.replace(f'({year}).',f'({year}{suffix}).'),'Disambiguate same-author/year reports')
    after(p[149],'State Bank of Viet Nam. (2023). Annual report 2023 (Appendix 1: Interest rates announced by the SBV, p. 62). https://sbv.gov.vn/documents/d/sbv_portal/590044?download=true')
    setp(154,'The source register links the three baseline provider fields to original workbook cells, units and hashes. Duplicate non-term tables count once. Eleven suspect zero-CASA entries are quarantined before sample selection, and missing observations remain missing. Raw PDFs and extracts are preserved; normalized inputs and supersession records identify the values used in estimation.')
    setp(155,'The supplementary public-source collection contains 133 quarter-only expense amounts with separate scope labels. This partial collection is distinct from the full licensed NB151 panel. Correction records identify the MSB period/scope substitutions and the ACB transcription correction; superseded sources are not pooled into the active input.')
    setp(156,'The algebraic identity in Section 4 is not an empirical decomposition. Customer-only quarterly expense and realized non-term/other-deposit rates with compatible average balances remain unresolved across the sample. The supplementary single-bank evidence is limited to matching all-deposit scope.')
    setp(157,'The active quarterly input is fiinpro_new_quarterly_analysis_panel_20261208_v2.csv; preliminary v1 aliases are superseded. NB124 and NB125 mean margin and special-purpose deposits; NB123 is total savings and is not added wholesale to CASA. Quarter/FY discrepancies remain flagged. STB has two distinct illustrations: ten matched half-year rates in Table S1 and sixteen main-window quarterly all-deposit accounting approximations in the supplementary CSV. Both use customer plus interbank deposits; neither supplies realized customer-category rates.')
    audit=after(p[160],'The baseline cell audit contains 1,600 cells: 20 banks * 20 quarters (2020-2024) * four original provider fields. The new raw-cell intake contains 6,600 cells: 20 banks * 30 period columns (2019-2024, four quarters plus a full-year column per year) * eleven fields. It includes baseline/helper periods and annual comparators, not 6,600 independent model observations. The quarterly estimation sample is 20 banks * 16 quarters = 320 observations. Workbook file hashes, sheet names, cell addresses, units and headers remain available for each intake row.')
    # Supplement the descriptive table with actual frozen quarterly observations.
    panel=pd.read_csv(ROOT/'data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv')
    s=panel[panel.eligible_main & panel.year.between(2021,2024)].copy();assert len(s)==320
    stats=[]
    for field,label,unit,scale in [
      ('nb151_deposit_expense_mn','Quarterly reported deposit-interest expense','VND trillion',1e6),
      ('deposit_expense_assets_burden_pct','Annualized expense / average assets','%',1),
      ('avg_customer_deposits_mn','Average customer deposits','VND trillion',1e6),
      ('avg_all_deposits_mn','Average customer + interbank deposits','VND trillion',1e6)]:
        x=s[field]/scale;assert x.notna().all()
        row=dict(field=field,label=label,unit=unit,N=int(x.count()),mean=x.mean(),sd=x.std(ddof=1),minimum=x.min(),maximum=x.max())
        stats.append(row)
        cells=d.tables[0].add_row().cells
        vals=[f'{label} ({unit})',str(row['N'])]+[f'{row[k]:.2f}' for k in ['mean','sd','minimum','maximum']]
        for c,value in zip(cells,vals):c.text=value
    out=ROOT/f'outputs/drafts/2026-12-09_claude_revision_v{version-20}';out.mkdir(exist_ok=False,parents=True)
    statfile=out/'quarterly_descriptive_statistics.csv'
    with statfile.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(stats[0]));w.writeheader();w.writerows(stats)
    setp(46,'Notes: Panel outcomes and quarterly expense measures use 320 observations; baseline CASA moments use 20 distinct bank exposures. SD denotes sample standard deviation. Expense is a quarter-only flow. Average deposits are means of beginning- and end-quarter stocks. Expense/assets equals 400 times quarterly expense divided by average total assets. VND million is divided by 1,000,000 to express VND trillion. These expense measures do not establish a customer-only deposit rate.')
    after(p[68],f"Quarterly reported deposit-interest expense averages VND {stats[0]['mean']:.2f} trillion, with a range of VND {stats[0]['minimum']:.2f}-{stats[0]['maximum']:.2f} trillion. Annualized expense relative to average assets averages {stats[1]['mean']:.2f}%. The mean endpoint-average customer deposit base is VND {stats[2]['mean']:.2f} trillion; adding interbank deposits raises it to VND {stats[3]['mean']:.2f} trillion. Table 1 reports the corresponding dispersion and sample counts. These denominators distinguish the quarterly specifications from the broad TTM funding-cost proxy.")
    # Readable labels without removing the code-level dictionary in the package.
    for row,label in zip(d.tables[5].rows[1:],['TTM funding-cost proxy','Log reported non-term deposits']):row.cells[0].text=label
    labels=['TTM funding-cost proxy','Reported non-term deposits','Reported CASA share','2020 baseline CASA exposure','Quarterly deposit-interest expense','Balance-sheet controls']
    for row,label in zip(d.tables[7].rows[1:],labels):row.cells[0].text=label
    d.tables[7].rows[0].cells[0].text='Measure'
    for t in [d.tables[1],d.tables[3]]:
        t.rows[0].cells[1].text='Episode beta (SE)';t.rows[0].cells[3].text='Later beta (SE)'
    # Canonical terms for the operational comparison windows and sequential tables.
    replacements={
      'Table S1':'Table 3','Table S2':'Table 4','Table 3':'Table 5','Table 4':'Table 6',
      'easing/comparison':'later comparison','easing':'later comparison','Easing':'Later comparison',
      'COF TTM':'TTM funding-cost proxy','provider TTM':'TTM funding-cost proxy',
      'provider\'s TTM cost proxy':'TTM funding-cost proxy','baseline TTM comparator':'baseline TTM funding-cost proxy',
    }
    pat=re.compile(r'(?<![A-Za-z])(?:'+'|'.join(re.escape(k) for k in sorted(replacements,key=len,reverse=True))+r')(?![A-Za-z])')
    for part in d.part.package.parts:
        el=getattr(part,'_element',None)
        if el is None:continue
        for node in el.iter(qn('w:t')):
            original=node.text or ''
            original=original.replace('early easing','initial policy-rate reductions')
            node.text=pat.sub(lambda m:replacements[m.group()],original)
            node.text=node.text.replace('TTM funding-cost proxy funding-cost proxy','TTM funding-cost proxy')
        for tag in ['w:b','w:bCs']:
            for node in el.iter(qn(tag)):node.set(qn('w:val'),'0')
    # Apply readable table headings after the generic terminology substitutions.
    d.tables[4].rows[0].cells[1].text='TTM cost beta (SE)'
    for table in d.tables:
        for row in table.rows:
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            for cell in row.cells:
                for par in cell.paragraphs:
                    par.paragraph_format.line_spacing=1.0
                    for run in par.runs:run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=False
    for style in d.styles:
        if hasattr(style,'font'):style.font.bold=False
    for par in d.paragraphs:
        if par.text.startswith('Table A2.'):
            par.paragraph_format.page_break_before=True
        for run in par.runs:run.font.name='Times New Roman';run.font.size=Pt(12);run.bold=False
    d.save(target);assert sha(source)==source_sha
    check=Document(target);paras=check.paragraphs
    start=next(i for i,x in enumerate(paras) if x.text=='1. Introduction')
    end=next(i for i,x in enumerate(paras) if x.text=='Individual contribution and AI-use disclosure')
    narrative=sum(len(x.text.split()) for x in paras[start:end] if x.style.name=='Normal' and not x.text.startswith(('Notes:','Table ','Figure ')))
    assert 6000<=narrative<=8000,narrative
    assert len(check.tables)==8 and len(check.inline_shapes)==4
    meta=json.loads(source.with_name('article_build_v20.json').read_text(encoding='utf-8'))
    meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),document=target.relative_to(ROOT).as_posix(),sha256=sha(target),
                editorial_source=source.relative_to(ROOT).as_posix(),narrative_words_excluding_abstract_references_appendix=narrative,
                references=22,pdf_export_and_visual_check_pending=True,claude_feedback_applied=True)
    meta.pop('review_record',None)
    integration=json.loads((ROOT/meta['quarterly_integration']).read_text(encoding='utf-8-sig'))
    integration['excel_tables'].append(dict(sheet='Quarterly_descriptive',path=statfile.relative_to(ROOT).as_posix()))
    integration['package_files'] += [statfile.relative_to(ROOT).as_posix(),'code/89_apply_claude_review_20261209.py',
       'data/raw/literature/SBV_Annual_Report_2023_interest_rates_20261209.pdf',
       'data/raw/literature/SBV_Annual_Report_2023_interest_rates_20261209.json']
    integration['package_readme']+=' Editorial revision9Dec2026: the unchanged 2022Q3-2023Q2 indicator is labelled the tightening-and-adjustment window, since SBV policy cuts began in March2023; 2023Q3-2024Q4 is the later comparison window. Table1 adds descriptive statistics recomputed from the unchanged active panel. Scientific code and estimates are unchanged.'
    integrationpath=ROOT/f'docs/quarterly_fiinpro_integration_20261209_v{version-18}.json'
    integrationpath.write_text(json.dumps(integration,indent=2,ensure_ascii=False),encoding='utf-8')
    meta['quarterly_integration']=integrationpath.relative_to(ROOT).as_posix()
    target.with_name(f'article_build_v{version}.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    (out/'paragraph_change_log.json').write_text(json.dumps(changes,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(dict(document=meta['document'],narrative_words=narrative,tables=8,figures=4,
                         scientific_estimates_changed=False,quarterly_descriptive_rows=len(stats)),indent=2))
if __name__=='__main__':main()
