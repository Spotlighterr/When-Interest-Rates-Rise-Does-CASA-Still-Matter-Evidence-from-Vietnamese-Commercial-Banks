"""Assemble the completed article and local replication files from real outputs."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,csv,json,hashlib,re,shutil
from docx import Document
from docx.shared import Cm,Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
TITLE='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
ABSTRACT=(
'This study examines whether Vietnamese commercial banks with higher CASA before the 2022 monetary tightening retained a funding-cost advantage and more non-term deposits. '
'A balanced panel covers 20 banks and 320 quarterly observations during 2021–2024, with initial exposure measured by mean reported CASA in 2020. '
'Bank and quarter fixed-effects regressions use a provider-reported trailing-twelve-month funding-cost measure and reported non-term deposit balances. '
'These available-data measures are explicitly distinguished from customer-only quarterly deposit rates and fully harmonized savings-inclusive CASA. '
'For a ten-percentage-point difference in initial CASA, the tightening interaction is +0.088 percentage points for funding cost and +0.025 log points for non-term balances. '
'Null-imposed wild-cluster bootstrap p-values are 0.318 and 0.424, respectively. '
'Higher-CASA banks have lower average funding-cost levels across all regimes, but the estimates do not establish smaller cost increases or stronger balance retention. '
'Alternative exposures, controls, year-on-year outcomes and subsample checks leave the main results inconclusive. '
'Significant differential pre-event trends in the cost outcome further prevent a causal interpretation. '
'The evidence distinguishes a persistent level advantage from resilience during tightening, while incomplete expense scopes and unobserved realized deposit-category rates prevent identification of composition versus repricing.'
)

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sections(p):
    obj=json.loads(p.read_text(encoding='utf-8-sig'))
    return obj['sections'] if isinstance(obj,dict) else obj
def csvwrite(path,rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def table(doc,caption,headers,rows,note=''):
    p=doc.add_paragraph();p.add_run(caption).bold=True
    p.paragraph_format.keep_with_next=True
    tab=doc.add_table(rows=1,cols=len(headers));tab.style='Table Grid'
    for c,t in zip(tab.rows[0].cells,headers):c.text=str(t)
    for row in rows:
        for c,t in zip(tab.add_row().cells,row):c.text=str(t)
    tab.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    for row_index,row in enumerate(tab.rows):
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(3);p.paragraph_format.line_spacing=1.0
                if len(tab.rows)<=8:p.paragraph_format.keep_with_next=row_index<len(tab.rows)-1
                for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(12)
    if note:doc.add_paragraph('Notes: '+note)
    return tab
def figure(doc,path,caption):
    doc.add_picture(str(path),width=Cm(15.8));doc.paragraphs[-1].paragraph_format.keep_with_next=True;doc.add_paragraph(caption)
def fmt(value,d=3):return f'{float(value):.{d}f}'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=10)
    parser.add_argument('--analysis-run',help='Explicit main-analysis directory; prevents selecting a supplementary run')
    parser.add_argument('--supplement-csv',help='Expanded matched-scope six-month STB input')
    parser.add_argument('--quarterly-integration',help='Source-checked text and table for the new quarterly FiinPro evidence')
    args=parser.parse_args()
    out=ROOT/'outputs/drafts/2026-12-07';out.mkdir(parents=True,exist_ok=True)
    target=out/f'Group2_Phase2_v{args.version}.docx'
    if target.exists():raise FileExistsError('Preserve prior built article; increment version')
    run=ROOT/args.analysis_run if args.analysis_run else max(ROOT.glob('outputs/submission/*/run_manifest.json'),key=lambda p:p.stat().st_mtime).parent
    meta=json.loads((run/'run_manifest.json').read_text(encoding='utf-8'))
    inputpath=ROOT/meta['input'];freeze=inputpath.parent
    assert meta['observations']==320 and meta['banks']==20
    front=sections(ROOT/'docs/paper_sections_20261207_front.json')
    back_file=ROOT/'docs/paper_sections_20261207_results_v2.json'
    back=sections(back_file if back_file.exists() else ROOT/'docs/paper_sections_20261207_results.json')
    body=[s for s in front+back if not s['heading'].strip().lower().startswith('references')]
    quarterly=json.loads((ROOT/args.quarterly_integration).read_text(encoding='utf-8-sig')) if args.quarterly_integration else None
    abstract=quarterly.get('abstract',ABSTRACT) if quarterly else ABSTRACT
    case_file=ROOT/(args.supplement_csv or 'data/processed/STB_six_month_all_deposit_cost_20261207_v1.csv')
    case_rows=read(case_file) if case_file.exists() else []
    if case_rows:
        rates=[float(r['annualized_6m_all_deposit_cost_pct']) for r in case_rows]
        position=next(i for i,s in enumerate(body) if s['heading'].startswith('6.'))
        body.insert(position,dict(heading='5.5. A matched-scope six-month accounting illustration',paragraphs=[
          'A supplementary review identifies observations for which an accounting cost can be constructed with an explicit counterparty match. Sacombank\'s consolidated six-month statements for 2022, 2023 and 2024 state that deposit-interest expense includes customer deposits and deposits from other credit institutions. The corresponding balance-sheet notes identify those deposit liabilities separately from interbank borrowings. Numerator and denominator can therefore be matched for an all-deposit measure in these three half-year periods. This does not establish a customer-only expense measure for the twenty-bank quarterly panel.',
          'The calculation is 200 times six-month deposit-interest expense divided by the mean of beginning- and end-period customer plus interbank deposit liabilities. The factor 200 expresses a six-month flow as an annualized percentage; the denominator is an endpoint-average approximation rather than an observed daily average. Borrowings from other credit institutions are excluded from the deposit denominator, just as separately reported borrowing-interest expense is excluded from the numerator. Component amounts, units, note locations and calculations are retained in the supplementary input and recomputed by the replication code.',
          f'The resulting accounting costs are {rates[0]:.4f}% for 2022H1, {rates[1]:.4f}% for 2023H1 and {rates[2]:.4f}% for 2024H1. This within-bank sequence documents a rise and subsequent decline using a consistently stated scope. It is a three-period descriptive illustration, not a new identification strategy or a test of the cross-bank baseline-CASA hypotheses. These six-month accounting measures remain separate from the quarterly TTM provider outcome. They are neither quarterly customer-only rates nor realized rates on demand and term deposits separately. Additional source evidence improves measurement transparency but does not identify a composition-versus-repricing decomposition.'
        ]))
        if args.supplement_csv:
            case_section=body[position]
            by_period={r['period']:r for r in case_rows}
            assert len(case_rows)==10 and set(by_period)=={f'{y}H{h}' for y in range(2020,2025) for h in (1,2)}
            case_section['paragraphs']=[
                'A supplementary review of Sacombank\'s consolidated statements constructs ten matched-scope half-year observations for 2020–2024. The expense notes explicitly cover customer deposits and deposits from other credit institutions. The matching balance-sheet liabilities distinguish interbank deposits from interbank borrowings. First-half expenses are reported directly in reviewed six-month statements; second-half expenses subtract the reviewed first-half amount from the audited full-year amount of the same year and stated counterparty scope. These source vintages are retained: agreement of stock balances across reports does not establish that interim expense flows were never restated.',
                'For each half-year, the accounting cost is 200 times deposit-interest expense divided by the mean of beginning- and end-period customer plus interbank deposit liabilities. This annualizes a six-month flow using an endpoint-average approximation. Separately reported borrowing-interest expense and interbank borrowings are excluded from the respective numerator and denominator. Source components, units, report scopes and page locators are retained, and the supplementary analysis recomputes the measures. The resulting observations remain separate from the quarterly provider TTM outcome and do not establish customer-only costs for the twenty-bank panel.',
                f"Table S1 shows costs of {float(by_period['2022H1']['annualized_6m_all_deposit_cost_pct']):.4f}% in 2022H1, {float(by_period['2023H1']['annualized_6m_all_deposit_cost_pct']):.4f}% in 2023H1 and {float(by_period['2024H2']['annualized_6m_all_deposit_cost_pct']):.4f}% in 2024H2. The longer within-bank sequence documents a rise and subsequent decline, rather than identifying a cross-bank CASA effect. Dividing this all-deposit expense by customer deposits alone would overstate the matching accounting cost; the supplementary files quantify that denominator error as an illustration, not a valid alternative customer-only rate. Ten observations from one bank do not support a new hypothesis test. Neither realized demand-deposit rates nor realized term-deposit rates are supplied by these statements, so composition versus repricing remains unidentified."
            ]
    for section in body:
        if section['heading'].startswith('3.'):
            section['paragraphs'].append('These are retrospective historical series from exports obtained in December2026, rather than a point-in-time database of the information available in each historical quarter. Later reclassifications or revisions may therefore be reflected in the recorded2020 exposure and subsequent observations. The fixed exposure refers to the economic observation period, not a claim that an investor could have accessed this exact data vintage in2020. The replication package links1,600 provider input cells for the eligible banks in2020–2024 to their original workbook, sheet, address, unit and header; a complete field dictionary and coverage report supplement the shorter measurement table.')
        if section['heading'].startswith('4.'):
            section['paragraphs'].append('The composition issue can be written explicitly for a correctly matched customer-deposit cost. Let s denote the average-balance weight of non-term deposits, rN their realized rate, and rO the realized rate on other customer deposits. Then c = s rN + (1 − s) rO. Between a base period b and a later period t, the exact identity is Δc = (s_t − s_b)(rN_b − rO_b) + s_t(rN_t − rN_b) + (1 − s_t)(rO_t − rO_b). The first term is composition at base-period rates; the remaining terms are within-category repricing at current weights. This identity is not imposed on RT0287: the provider proxy has neither a verified matching customer-only scope nor the required category rates and average-balance weights. Its coefficients cannot identify these terms. The observed CASA-share changes therefore describe composition patterns, while the magnitude of the composition contribution and any residual repricing advantage remain unestimated.')
    if quarterly:
        execution=json.loads((ROOT/quarterly['execution_evidence']).read_text(encoding='utf-8-sig'))
        assert execution['exit_code']==0,'Quarterly analysis must actually execute before integration'
        for section in body:
            section['paragraphs']=[quarterly.get('paragraph_replacements',{}).get(p,p) for p in section['paragraphs']]
            for prefix,paragraphs in quarterly.get('section_paragraphs',{}).items():
                if section['heading'].startswith(prefix):section['paragraphs'].extend(paragraphs)
        position=next(i for i,s in enumerate(body) if s['heading'].startswith('6.'))
        body.insert(position,quarterly['results_section'])
    narrative='\n'.join(p for s in body for p in s['paragraphs'])
    words=len(narrative.split())
    if not 6000<=words<=8000:raise ValueError(f'Article narrative needs6000–8000 words; current {words}')
    assert 'The foundation paper shows that' in narrative
    assert not any(p in narrative.lower() for p in ['results are pending','awaiting verified panel','no hypothesis-test results are available'])
    coeff=read(run/'model_coefficients.csv');wild=read(run/'wild_bootstrap_pvalues.csv')
    coef={(r['model'],r['term']):r for r in coeff};boot={(r['model'],r['term']):r for r in wild}
    doc=Document();sec=doc.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Cm(2.5)
    for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3']:
        style=doc.styles[name];style.font.name='Times New Roman';style.font.size=Pt(12)
        style.paragraph_format.line_spacing=1.5;style.paragraph_format.space_after=Pt(6)
        fonts=style.element.get_or_add_rPr().rFonts
        for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:fonts.attrib.pop(qn('w:'+attr),None)
        for attr in ['ascii','hAnsi','eastAsia','cs']:fonts.set(qn('w:'+attr),'Times New Roman')
    doc.styles['Title'].font.size=Pt(16);doc.styles['Heading 1'].font.bold=True
    doc.add_paragraph('FOREIGN TRADE UNIVERSITY').alignment=1
    doc.add_paragraph('TCHE442(2627-HK1)GD2.2 — Phase 2 Research Paper').alignment=1
    doc.add_heading(TITLE,0)
    doc.add_paragraph('Group 2 — Individual submission')
    doc.add_paragraph('Student: Vũ Đức Huy | Student ID: 2412340057')
    doc.add_paragraph('Instructor: Nguyễn Đạt')
    doc.add_paragraph('Prepared: 8 December 2026' if quarterly else 'Prepared: 7 December 2026')
    doc.add_paragraph('Foundation: Drechsler, Savov, Schnabl, and Wang (2026), Deposit Franchise Runs, The Journal of Finance, 81(3), 1573–1617. https://doi.org/10.1111/jofi.70034')
    doc.add_page_break();doc.add_heading('Abstract',1);doc.add_paragraph(abstract)
    doc.add_paragraph('Keywords: CASA; bank funding; monetary tightening; Vietnamese commercial banks; deposit retention')
    inserted_main=False;inserted_desc=False;inserted_robust=False;inserted_diag=False
    for s in body:
        heading=s['heading'];lower=heading.lower();doc.add_heading(heading,2 if re.match(r'^\d+\.\d+',heading) else 1)
        for p in s['paragraphs']:doc.add_paragraph(p)
        if quarterly and heading==quarterly['results_section']['heading']:
            extra=quarterly['table']
            table(doc,extra['caption'],extra['headers'],extra['rows'],extra['note'])
        if heading.startswith('5.5.') and case_rows:
            case_note=('Expense covers customer and other-credit-institution deposits. Matching deposit liabilities exclude borrowings. H1 expenses are directly reported; H2 expenses equal audited FY minus reviewed H1 in the same fiscal year and stated scope. The supplementary CSV retains both source locators for derived observations. These are annualized six-month accounting approximations, not realized category rates.' if args.supplement_csv else 'Expense covers customer and other-credit-institution deposits. Matching deposit liabilities exclude borrowings. Source: STB six-month expense notes, 2022 PDF69/note26, 2023 PDF72/note26, 2024 PDF67/note24; stock-page locators and source URLs are retained in the supplementary CSV. These are annualized six-month accounting approximations, not realized category rates.')
            table(doc,'Table S1. Matched-scope Sacombank six-month accounting costs',['Period','Expense (VND tn)','Average deposits (VND tn)','Annualized cost (%)'],[[r['period'],fmt(float(r['expense_6m_vnd_mn'])/1e6,3),fmt(float(r['average_all_deposits_vnd_mn'])/1e6,3),fmt(r['annualized_6m_all_deposit_cost_pct'],4)] for r in case_rows],case_note)
        if not inserted_desc and ('data' in lower and ('measurement' in lower or 'sample' in lower or lower.startswith('3.'))):
            desc=read(run/'descriptive_statistics.csv');rr=[]
            labels={'cof_ttm_pct':'COF TTM (%)','reported_casa_pct':'Reported CASA (%)','reported_nonterm_deposits_mn':'Reported non-term deposits (VND trillion)','pre_casa2020_pct':'2020 baseline CASA (%)'}
            for r in desc:
                div=1e6 if r['variable']=='reported_nonterm_deposits_mn' else 1
                rr.append([labels[r['variable']],r['n'],*[fmt(float(r[k])/div,2) for k in ['mean','sd','min','max']]])
            table(doc,'Table 1. Descriptive statistics for the main panel',['Variable','N','Mean','SD','Min','Max'],rr,'The three outcomes have20 banks ×16 quarters. Baseline CASA moments use the20 distinct bank exposures, not320 repeated values. Currency balances are converted from VND million to VND trillion for this table only.')
            inserted_desc=True
        if not inserted_main and 'result' in lower:
            rr=[]
            for model,label in [('H1_cof_ttm','Funding cost TTM (pp)'),('H2_reported_nonterm','Log reported non-term deposits'),('CASA_share','Reported CASA (pp)')]:
                a=coef[model,'exp_tight'];b=coef[model,'exp_ease']
                rr.append([label,f"{fmt(a['estimate'])} ({fmt(a['std_error'])})",fmt(boot[model,'exp_tight']['p_value']),f"{fmt(b['estimate'])} ({fmt(b['std_error'])})",fmt(boot[model,'exp_ease']['p_value']),a['n']])
            table(doc,'Table 2. Baseline bank and quarter fixed-effects estimates',['Outcome','Tightening β (SE)','Wild p','Easing β (SE)','Wild p','N'],rr,'Exposure is measured per10 percentage points of mean reported CASA in2020. All models have20 bank clusters and16 quarters. Parentheses contain bank-clustered standard errors. Wild p-values use9,999 null-imposed Webb draws. The cost outcome is a TTM provider proxy; the quantity outcome is the reported line, not a verified uniform savings-inclusive aggregate. No causal interpretation is claimed.')
            figure(doc,run/'group_trends.png','Figure 1. Equally weighted quarterly means for ten higher- and ten lower-baseline-CASA banks. Vertical dotted lines mark2022Q3 and2023Q3. Groups are defined once using the median2020 exposure; the log-balance panel is a mean of logs.')
            inserted_main=True
        if not inserted_robust and 'robust' in lower:
            rr=[]
            specs=[('Baseline','H1_cof_ttm','H2_reported_nonterm','exp_tight'),('Lagged size and LDR','cof_ttm_pct_controls','log_nonterm_controls','exp_tight'),('Lagged equity/assets','cof_ttm_pct_equity_control','log_nonterm_equity_control','exp_tight'),('2021 exposure','cof_ttm_pct_exposure2021','log_nonterm_exposure2021','alt_tight'),('Exclude ACB, HDB, EIB','cof_ttm_pct_definition_sensitive_excluded','log_nonterm_definition_sensitive_excluded','exp_tight')]
            for label,c,q,t in specs:
                a=coef[c,t];b=coef[q,t]
                rr.append([label,f"{fmt(a['estimate'])} ({fmt(a['std_error'])})",f"{fmt(b['estimate'])} ({fmt(b['std_error'])})",a['n'],a['banks']])
            table(doc,'Table 3. Tightening-interaction sensitivity',['Specification','COF TTM β (SE)','Log non-term β (SE)','N','Banks'],rr,'The uncontrolled baseline uses the complete320-row panel. Size/LDR controls use319 complete observations; explicitly scope-qualified bank-only balances are omitted from the control input. Secondary balance-source limitations apply to this sensitivity only. The definition-sensitive exclusion reduces the panel to17 banks and272 rows; it does not establish perfect comparability for the remaining banks.')
            pre=read(run/'pretrend_tests.csv');rr=[]
            for r in pre:
                model='H1_placebo' if r['outcome']=='cof_ttm_pct' else 'H2_placebo'
                rr.append([r['outcome'],fmt(r['statistic']),fmt(r['p_value'],4),fmt(coef[model,'exp_placebo']['p_value'],4)])
            table(doc,'Table 4. Pre-event diagnostics',['Outcome','Joint F','Joint pretrend p','Placebo p'],rr,'The event-study reference is2022Q2; the joint test covers five interactions2021Q1–2022Q1 and uses bank-clustered Wald inference. The placebo uses2021Q1–2022Q2 only, with an artificial break at2021Q4. These are diagnostic tests, not proofs of identification.')
            figure(doc,run/'event_studies.png','Figure 2. Quarterly interactions with fixed2020 reported CASA, relative to2022Q2. Bars are95% bank-clustered confidence intervals, per10pp baseline exposure. The omitted reference coefficient equals zero by normalization, not by observation.')
            figure(doc,run/'joint_cost_quantity_changes.png','Figure 3. Observed changes from2021Q4 to2023Q2 across20 banks. Cost is the provider TTM measure; balance growth is the change in the reported non-term line. This cross-bank comparison is descriptive.')
            inserted_robust=True
    assert inserted_main and inserted_desc and inserted_robust,'Section titles must locate data/results/robustness tables'
    doc.add_heading('Individual contribution and AI-use disclosure',1)
    doc.add_paragraph('This is an individual submission by Vũ Đức Huy under Group 2; the student reports that the instructor acknowledged the individual arrangement. Project decisions and responsibility for the submitted interpretation belong to the student. OpenAI Codex and parallel Codex agents assisted with source discovery, transcription, data preparation, R programming and execution, literature synthesis, and document drafting. Antigravity CLI performed supplementary source-image checks for eight BID quarters; its text report, source links and separate intake record are retained. AI-assisted tasks are disclosed rather than attributed to additional human group members. The estimates in this article use reported observations; synthetic software-test data are excluded from the empirical sample.')
    doc.add_heading('References',1)
    if args.supplement_csv:
        evidence=ROOT/'outputs/submission/agy_neon_20261208/main_r_replication_exit.json'
        execution=json.loads(evidence.read_text(encoding='utf-8-sig'))
        assert execution['exit_code']==0
        doc.paragraphs[-1].insert_paragraph_before('Antigravity CLI, using Gemini 4 Neon (Medium), additionally extracted the ten-period Sacombank supplement, documented the VCB expense-scope discrepancy, and executed the complete R replication with 9,999 wild-bootstrap draws and the supplementary R analysis. Actual execution logs, source-linked inputs and supplementary scripts are included in the replication package. Agreement of cross-report stock balances is recorded separately from the unverified possibility of interim expense restatements.')
    if quarterly:
        doc.paragraphs[-1].insert_paragraph_before(quarterly['ai_disclosure'])
    proposal=Document(ROOT/'01_PRIMARY_SOURCES/approved_phase1/Group2_Phase1_Research_Proposal_TCHE442.docx')
    references=[]
    for p in proposal.paragraphs:
        if p.text.startswith(('Drechsler,','Egan,','International Monetary Fund.','Le,','Li,','Ngo,','Nguyen,')) and 'https://' in p.text:
            references.append(p.text)
    if 'Iyer' in narrative:references.append('Iyer, R., & Puri, M. (2012). Understanding bank runs: The importance of depositor-bank relationships and networks. American Economic Review, 102(4),1414–1445. https://doi.org/10.1257/aer.102.4.1414')
    references.append(quarterly['provider_reference'] if quarterly else 'FiinGroup. (2026). FiinPro-X Data Explorer corporate data exports downloaded5 December2026: reported customer non-term deposits, CASA, and average financial cost(TTM),2019–2024. Licensed data supplied by the researcher; original workbook cells and hashes retained in the replication materials.')
    if quarterly:references.extend(quarterly.get('references',[]))
    source_ids={sid for case in case_rows for sid in case['source_id'].split('_MINUS_')}
    for sid in sorted(source_ids):
        source=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        year=source['period'][:4]
        report_period=f'six months ended 30 June {year}' if source['period'].endswith('Q2') else f'year ended 31 December {year}'
        references.append(f"Sacombank. ({year}). Consolidated financial statements for the {report_period}. {source['source_url']}")
    for ref in sorted(set(references)):doc.add_paragraph(ref)
    appendix_heading=doc.add_heading('Appendix A. Sample, source lineage and measurement boundaries',1)
    if quarterly:appendix_heading.paragraph_format.page_break_before=True
    sample=read(run/'sample_by_bank.csv')
    table(doc,'Table A1. Included banks and fixed2020 exposure',['Bank code','Baseline CASA (%)','Main quarters'],[[r['bank'],fmt(r['baseline_casa_pct'],2),r['rows']] for r in sample],'Agribank is excluded by researcher instruction. VAB is excluded from estimation because fewer than three nonquarantined2020 baseline CASA quarters are available. VAB observations remain in the collection files; no baseline is imputed. BVB means BVBank(formerly Ban Viet), not BaoViet Bank.')
    dictionary=read(freeze/'data_dictionary.csv')
    table(doc,'Table A2. Measurement and source register',['Field','Source','Key boundary'],[[r['variable'],r['source'],r['limitation']] for r in dictionary])
    doc.add_paragraph('The main provider fields are NB121(reported non-term customer deposits), RT0295(reported CASA) and RT0287(average financial cost,TTM). Original-cell provenance is retained by workbook,sheet,Excel address,period header,scope,unit and SHA256. The three identical non-term tables are not treated as independent data. Eleven zero-CASA observations were quarantined, and missing values are not converted to zero. Source PDFs and manual extracts remain immutable in the project archive; the submission includes their index and the extracts underlying supplementary expense flows.')
    collection=read(ROOT/json.loads((freeze/'freeze_manifest.json').read_text(encoding='utf-8'))['input_source'])
    count=sum(bool(r['deposit_expense_quarter_mn']) for r in collection)
    doc.add_paragraph(f'The supplementary collection contains {count} quarter-only deposit-expense amounts, with source-specific scope labels. The main estimates do not pool these partial expenses into a customer-only rate. The MSB 2023Q1 archive attachment was found to contain a 2024Q1 statement and is excluded under its incorrect observation label; the separate MSB 2024Q1 selection was replaced by a consolidated report. A legacy ACB 2023Q3 transcription was corrected using the original note. Source selection and correction records distinguish these issues from the licensed provider fields used in the baseline models.')
    doc.add_paragraph('Composition–repricing decomposition requires realized category-specific deposit rates and compatible average-balance weights. Neither realized demand rates nor realized other-customer-deposit rates are observed in the available panel. Consequently, no empirical decomposition is reported. The decomposition identity and the exact missing inputs are discussed in the methods; regulatory ceilings, listed rates and generic expense labels are not substituted for them.')
    if quarterly:
        doc.add_paragraph(quarterly['appendix_audit_paragraph'])
    elif (ROOT/'logs/antigravity_scope_report_20261207_v2.txt').exists():
        doc.add_paragraph('A further bounded Antigravity source review found that VCB\'s2022 six-month and nine-month expense presentations do not establish identical deposit-counterparty coverage. The earlier subtraction23,008,100 minus14,507,925 million VND is arithmetically correct but is quarantined as a comparable quarter expense pending scope reconciliation. The relevant reviewed locators are six-month Note18/PDF47 and nine-month Note17/PDF38. The review did not establish realized demand/term-category rates in the inspected VCB sensitivity pages. Its remaining bank searches were incomplete at the execution time limit; no claim of exhaustive public-source unavailability is made.')
    doc.add_heading('Appendix B. Replication instructions',1)
    doc.add_paragraph('The accompanying package contains data/analysis_input.csv (including observed baseline and helper years), data/Group2_Phase2_Main_Panel.csv (the 320 estimation rows), the executed R program, selected model tables, figures, original provider-workbook snapshots, cell-level/source indexes and real runtime logs. From the package root with R and the recorded packages installed, run: Rscript code/08_submission_analysis.R data/analysis_input.csv 9999. The script writes a new dated output directory and never overwrites an earlier run. The supplied runner performs the same invocation. R was used for the submitted estimates; no claim is made that Stata 17 executed these models.')
    if quarterly:doc.add_paragraph(quarterly['replication_paragraph'])
    if quarterly and quarterly.get('appendix_figure'):
        appendix_heading=doc.add_heading('Appendix C. Quarterly expense trends and diagnostics',1)
        appendix_heading.paragraph_format.page_break_before=True
        extra=quarterly['appendix_figure'];figure(doc,ROOT/extra['path'],extra['caption'])
    footer=sec.footer.paragraphs[0];footer.alignment=1
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    for p in doc.paragraphs:
        for runtext in p.runs:
            # Restore ordinary word spacing in generated labels without touching IDs.
            original_text=runtext.text
            cleaned_text=original_text
            for a,b in [('per10','per 10'),('in2020','in 2020'),('the320','the 320'),('with20','with 20'),('have20','have 20'),('and16','and 16'),('use9,999','use 9,999'),('to2023','to 2023'),('mark2022','mark 2022'),('and2023','and 2023'),('median2020','median 2020'),('are95%','are 95%'),('to17','to 17'),('and272','and 272'),('covers2021','covers 2021'),('covers20','covers 20'),('across20','across 20'),('has20','has 20')]:
                cleaned_text=cleaned_text.replace(a,b)
            # Assigning empty run.text would delete drawings and page-break XML.
            if cleaned_text!=original_text:runtext.text=cleaned_text
            runtext.font.name='Times New Roman'
            if p.style.name!='Title':runtext.font.size=Pt(12)
    doc.save(target)
    check=Document(target);assert len(check.tables)>=6 and TITLE in '\n'.join(p.text for p in check.paragraphs)
    build=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),document=target.relative_to(ROOT).as_posix(),sha256=sha(target),narrative_words_excluding_abstract_references_appendix=words,abstract_words=len(ABSTRACT.split()),references=len(set(references)),tables=len(check.tables),analysis_run=run.relative_to(ROOT).as_posix(),input_file=inputpath.relative_to(ROOT).as_posix(),matched_scope_case_file=case_file.relative_to(ROOT).as_posix(),matched_scope_case_count=len(case_rows),main_banks=20,main_observations=320,main_models_executed=True,customer_only_quarterly_cost_claimed=False,uniform_broad_CASA_claimed=False,causal_identification_claimed=False,a4=True,font='Times New Roman12',line_spacing=1.5,pdf_export_and_visual_check_pending=True)
    build['abstract_words']=len(abstract.split())
    build['figure_count']=len(check.inline_shapes)
    if quarterly:build['quarterly_integration']=args.quarterly_integration
    (out/f'article_build_v{args.version}.json').write_text(json.dumps(build,indent=2),encoding='utf-8')
    print(json.dumps(build,indent=2))
if __name__=='__main__':main()
