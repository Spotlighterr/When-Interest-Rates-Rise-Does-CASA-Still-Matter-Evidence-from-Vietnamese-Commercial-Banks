"""Build a clearly incomplete research draft from verified design and pilot audit.

Only verified pilot descriptions are included; no inferential findings generated.
Originals and prior draft versions are preserved.
"""
from pathlib import Path
from datetime import datetime,timezone,date
import csv,json,hashlib,argparse
from docx import Document
from docx.shared import Cm,Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
TITLE='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
SECTIONS=[
('1. Introduction',[
 'A large current-account and savings-account deposit base is often interpreted as a source of inexpensive funding. That interpretation leaves two questions unresolved: whether the cost advantage persists when market rates increase, and whether the underlying demand-deposit balances remain at the bank. A low average funding cost can arise mechanically from a large initial share of low-rate deposits. It need not demonstrate superior pricing power or depositor loyalty.',
 'This study examines these questions for Vietnamese commercial banks using a planned quarterly panel around the 2022 tightening episode. It relates a fixed, pre-event measure of narrow CASA to subsequent deposit costs and demand-deposit balances. The intended contribution is a transparent bank-quarter comparison that considers funding prices and quantities together, subject to the availability of comparable accounting data. The planned sample and coverage are not presented as collected observations.',
 'The distinction between deposit composition and within-category repricing is central. A fall in demand deposits could reflect conversion into term deposits within the same bank, transfers to other banks, or other transactions. Aggregate bank statements cannot identify individual depositor movements. The analysis therefore distinguishes demand-balance retention from total customer-deposit retention and avoids interpreting either as a direct measure of bank runs.'
]),
('2. Literature and the contribution of the foundation paper',[
 'Drechsler, Savov, Schnabl, and Wang (2026) explain how the value of below-market deposit funding can disappear when depositors leave, creating fragility even when assets are liquid. Their setting motivates examining the joint behavior of funding costs and deposit quantities. This study does not estimate their structural franchise values, uninsured-depositor run probabilities, or US bank vulnerability measures. Numerical claims from the foundation paper will be used only after the exact table and page have been checked.',
 'Drechsler, Savov, and Schnabl (2017) provide the closer connection to monetary-policy transmission: deposit-market power influences deposit spreads and deposit outflows when policy rates change. Their branch-level US evidence does not establish that a Vietnamese bank with a high reported CASA ratio has greater local market power. Here, pre-event CASA is an exposure measure whose interpretation must be assessed against depositor composition and other bank differences.',
 'Drechsler, Savov, and Schnabl (2021) show how the deposit franchise can connect relatively insensitive funding costs to banks’ asset-side interest-rate exposure. This supports examining funding-cost sensitivity while recognizing that deposit costs alone do not reveal the effect on total bank equity risk. Li, Loutskina, and Strahan (2023) connect deposit-market power and funding stability to longer-maturity credit. Their mechanism reinforces the relevance of funding stability, without making lending maturity an outcome in the present design.',
 'Egan, Hortaçsu, and Matvos (2017) distinguish insured and uninsured deposit demand in a model of bank competition and fragility. Iyer and Puri (2012) find that depositor relationships and networks matter during a bank run. These studies make depositor heterogeneity relevant to the quantity hypothesis. However, bank-level CASA is not a direct measure of relationship depth, deposit insurance coverage, or depositor networks; the present study cannot test those mechanisms directly.',
 'For Vietnam, Ngo, Ariyoshi, and Tran (2021) examine interest-rate pass-through with month-end data and report incomplete, delayed transmission from market rates to retail rates. Le et al. (2023) study customer deposits for 25 banks over 2009–2021 and report associations with bank and macroeconomic characteristics. Nguyen, Nguyen, and Tran (2024) examine CASA determinants for 27 banks over 2018–2023. These are relevant benchmarks, but their outcome, frequency or research design differs from the proposed joint bank-quarter comparison of fixed pre-event CASA, comparable deposit costs and demand balances.',
 'The contribution is consequently framed as a specific empirical application and accounting reconciliation, rather than a claim that no prior Vietnamese study exists. A dated public-source search log records the actual targeted searches without claiming an exhaustive database review. Publisher records and abstracts underpin the current review, supplemented by five archived legitimate author/publisher PDFs and a version-specific methods matrix. The foundation Table I and the FTU abstract/method pages have been visually checked; this does not amount to full-text appraisal of every empirical specification.'
]),
('3. Hypotheses',[
 'H1: Banks with higher pre-tightening CASA experience a smaller increase in comparable deposit funding cost during the tightening window. A negative coefficient on fixed pre-event CASA interacted with tightening is consistent with this prediction, conditional on the model and sample. Such an association alone does not establish a within-category repricing advantage: composition and repricing must be separated where the required realized rates are observed.',
 'H2: Banks with higher pre-tightening CASA experience a smaller decline, or stronger growth, in demand-deposit balances during tightening. The primary quantity outcome is the log of absolute demand deposits. A positive interaction coefficient is consistent with the directional prediction; a precisely estimated negative coefficient contradicts it. An imprecise estimate is inconclusive. CASA share is a secondary composition outcome, because its denominator can change independently of demand balances.'
]),
('4. Data and measurement',[
 'The target collection period is 2019Q1–2024Q4, with a proposed main estimation window of 2021Q1–2024Q4 and approximately 15–20 candidate banks. Inclusion will depend on documented coverage and comparable definitions. Twenty candidate banks are inventoried; none has yet been selected into a final estimation sample. The current feasibility pilot is described in Appendix A and must not be mistaken for the intended panel.',
 'The main panel uses consolidated financial statements consistently within each bank. Each raw value is preserved with bank, period, statement scope, report title, note, printed/PDF page, unit, URL, extraction date, source hash and transformation. Missing values remain missing. Publication dates that have not been evidenced remain unresolved. Bank statements obtained from mirrors are distinguished from files downloaded from bank hosts, and official-host equivalence is not assumed.',
 'Narrow CASA equals 100 times customer demand deposits divided by total customer deposits in the same statement scope. Margin and special-purpose deposits remain separate fields. A margin-inclusive ratio is retained as an alternative definition, rather than substituted for the narrow measure. Initial exposure is mean narrow CASA over 2020Q1–2020Q4, requiring at least three observed quarters. A 2021 exposure measure is reserved for sensitivity analysis.',
 'Quarter-only deposit expense is used where explicitly reported. Otherwise a YTD amount can be differenced only against the immediately preceding cumulative quarter within the same fiscal year and expense scope. The R pipeline also requires matching YTD period basis and stops on conflicting or negative reconstructed flows. Annual totals are retained separately and are not treated as Q4-only expense. Exact calendar joins prevent lagged balances and changes from bridging a missing quarter.',
 'Customer-only deposit cost is 400 times quarterly customer-deposit interest expense divided by the mean of current and previous quarter-end customer deposits, giving an annualized percentage proxy. A separate all-deposit measure requires verified expense covering customer and interbank deposits and a matching denominator that excludes interbank borrowings. The two outcomes are not pooled. A generic deposit-expense label is classified as unknown until its counterparty scope is established.',
 'The control set is deliberately parsimonious: lagged log assets and gross customer loans divided by customer deposits. The all-deposit specification additionally uses lagged interbank-deposit share. Corporate depositor composition and ownership are relevant potential confounders; additional interactions require documented pre-event measurements and sufficient sample coverage. No control is filled from an unsupported proxy.'
]),
('5. Empirical specification and diagnostic plan',[
 'For each eligible outcome, the main specification is Y_it = bank_FE_i + quarter_FE_t + beta_T (CASA2020_i × Tightening_t) + beta_E (CASA2020_i × Easing_t) + gamma X_i,t-1 + error_it. Tightening is defined operationally as 2022Q3–2023Q2 and easing as 2023Q3–2024Q4. The fixed exposure and common regime indicators are absorbed by the fixed effects; their interactions provide the comparison. These windows are working design choices, not claims that all other shocks are excluded.',
 'Standard errors are clustered by bank. For eligible main and sensitivity regressions the executable R pipeline also supports a null-imposed Webb wild-cluster bootstrap with 9,999 draws by default. Exact complete-case samples and retained bank counts are reported separately for each model. Operational minimum sample gates inherited from the analysis specification do not establish statistical power or causal identification.',
 'The diagnostic plan includes a 2022Q2-referenced event study with quarterly interactions of fixed 2020 exposure, a joint pre-event clustered Wald test, a pre-event placebo, year-on-year changes, balanced-panel comparisons, 2021 exposure, and a narrower tightening window. Event-study coefficients describe differential dynamics; failure to reject pre-trends does not prove parallel trends. The joint pre-event test currently uses clustered Wald inference, without a joint wild-bootstrap implementation.',
 'The decomposition requirement for H1 remains substantive. If consistent realized rates and balance weights are observed, average customer-deposit cost can be written as c_t = s_t rD_t + (1−s_t) rO_t, where the two rates cover demand and all remaining customer deposits. One exact two-period decomposition is Δc = (s_t−s_b)(rD_b−rO_b) + s_t(rD_t−rD_b) + (1−s_t)(rO_t−rO_b). The first term is composition at base rates; the remaining terms represent repricing at current weights.',
 'This identity requires consistent realized rates, deposit definitions and averaging periods. Quarter-end CASA weights cannot silently replace average-balance weights, and administered ceilings or advertised ranges cannot replace realized rates. The exact base-rate and Shapley accounting decompositions are implemented in code/R/05_cost_decomposition.R and tested using synthetic inputs only. The real-input preflight runs separately and records missing requirements. No empirical decomposition has been estimated. If these data cannot be obtained, the pricing/franchise mechanism remains unidentified and the report must say so.',
 'Bank and quarter fixed effects remove time-invariant bank differences and common quarterly shocks. They do not eliminate heterogeneous exposure to SCB-related stress, corporate-bond-market stress, depositor composition or regulatory constraints. With a small observational bank sample, the estimates will be described as conditional associations. Quantity-cost comparisons will remain descriptive unless a stronger identification design is supported.'
]),
('6. Empirical results — awaiting verified panel',[
 'No hypothesis-test results are available in this draft. The public-source pilot now includes all four baseline quarters of 2020 and complete 2020–2024 deposit-stock series for each of three banks. The remaining control, expense-scope and bank-count requirements are not satisfied, so the eleven inferential model/diagnostic branches are skipped on genuine data. The retained descriptive figures summarize reported balances and narrow CASA only. Software tests use clearly labelled synthetic fixtures; their coefficients and p-values are not research evidence.'
]),
('7. Conclusion — not yet an empirical conclusion',[
 'The research design distinguishes a compositional funding-cost advantage from within-category repricing and demand-balance retention. The current evidence establishes limited source feasibility, with unresolved cost scope and incomplete time coverage. It does not establish whether initial CASA protected Vietnamese banks during tightening. Final findings, practical implications and the abstract remain pending the verified panel and estimation.'
]),
('AI-use disclosure',[
 'OpenAI Codex assisted with public-source discovery, data transcription and audit code, R environment setup, reproducibility checks, literature-source verification and preparation of this draft. Synthetic data were used only for software testing and were kept separate from research observations. The researcher must review the final text, source definitions and empirical outputs before submission; this disclosure describes assistance, not a claim that final review has already occurred.'
])]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--version',type=int,default=7)
    parser.add_argument('--date',default='2026-12-04')
    parser.add_argument('--include-exploratory',action='store_true')
    args=parser.parse_args()
    date.fromisoformat(args.date)
    out=ROOT/'outputs/drafts'/args.date;out.mkdir(parents=True,exist_ok=True)
    target=out/f'Group2_Phase2_DRAFT_v{args.version}.docx'
    if target.exists():raise FileExistsError('Preserve prior draft; use a new version')
    doc=Document();s=doc.sections[0];s.page_width=Cm(21);s.page_height=Cm(29.7)
    s.top_margin=s.bottom_margin=s.left_margin=s.right_margin=Cm(2.5)
    for name in ['Normal','Title','Subtitle','Heading 1','Heading 2']:
        style=doc.styles[name];style.font.name='Times New Roman';style.font.size=Pt(12)
        style.paragraph_format.line_spacing=1.5
        fonts=style.element.get_or_add_rPr().rFonts
        for attr in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
            fonts.attrib.pop(qn('w:'+attr),None)
        for attr in ['ascii','hAnsi','eastAsia','cs']:fonts.set(qn('w:'+attr),'Times New Roman')
    doc.add_heading(TITLE,0)
    doc.add_paragraph('Vũ Đức Huy | Student ID 2412340057 | Group 2 | Individual project | TCHE442(2627-HK1)GD2.2')
    doc.add_paragraph('WORKING DRAFT — '+date.fromisoformat(args.date).strftime('%d %B %Y')+' — NOT A COMPLETED SUBMISSION')
    doc.add_paragraph('Abstract: pending verified empirical findings.')
    latest=max((ROOT/'outputs/R_analysis').glob('*/run_status.json'),key=lambda p:p.parent.name)
    run=json.loads(latest.read_text(encoding='utf-8'))
    input_path=ROOT/'data/processed/pilot_bank_quarter_input_v6.csv'
    input_md5=hashlib.md5(input_path.read_bytes()).hexdigest()
    assert run['input_md5']==input_md5 and not any(m['executed'] for m in run['models'].values())
    figure_meta=json.loads((ROOT/'outputs/public_pilot_figures_v2/figure_metadata.json').read_text(encoding='utf-8'))
    assert figure_meta['input_md5']==input_md5
    exploratory=None;exploratory_rows=[]
    if args.include_exploratory:
        exploratory_file=sorted((ROOT/'outputs/exploratory_public_pilot').glob('*/run_status.json'))[-1]
        exploratory=json.loads(exploratory_file.read_text(encoding='utf-8'))
        assert exploratory['input_md5']==input_md5 and not exploratory['final_hypothesis_tests']
        crosscheck=json.loads((ROOT/'qa/results/exploratory_public_fits_v1.json').read_text(encoding='utf-8'))
        assert crosscheck['check_passed'] and (ROOT/crosscheck['source_run']).resolve()==exploratory_file.parent.resolve()
        exploratory_rows=list(csv.DictReader((exploratory_file.parent/'point_estimates.csv').open(encoding='utf-8-sig')))
    descriptions=list(csv.DictReader((ROOT/'outputs/public_pilot_figures_v2/bank_Q2_Q3_2022_descriptive.csv').open(encoding='utf-8-sig')))
    audit=json.loads((ROOT/'outputs/public_pilot_validation_v6.json').read_text(encoding='utf-8'))
    for heading,paras in SECTIONS:
        if heading.startswith('6.'):
            heading='6. Verified pilot descriptions; inference pending'
            paras=[f"The genuine-data pilot contains {run['bank_quarters']} bank-quarters for {run['banks']} banks over 2020Q1-2024Q4. All four 2020 baseline quarters are observed. Lagged assets and loan-to-deposit controls are complete for the {run['models']['H2_demand']['complete_rows']} main-window observations in 2021-2024. The bank-count requirement is not met; all eleven inferential branches are skipped. No hypothesis-test coefficient or p-value is reported. Synthetic software-test outputs remain separate from research evidence."]
            for row in descriptions:
                paras.append(f"Between 2022Q2 and 2022Q3, {row['bank_code']} demand deposits changed by {float(row['demand_change_pct']):.2f}%, while narrow CASA changed from {float(row['q2_casa_pct']):.2f}% to {float(row['q3_casa_pct']):.2f}% ({float(row['casa_change_pp']):+.2f} percentage points). Mean baseline CASA in 2020 was {float(row['pre_casa_2020_pct']):.2f}%. These are reported-balance descriptions, not estimated effects of tightening.")
            paras.append('VPB illustrates why a ratio alone is insufficient: its CASA share increased slightly while the underlying demand-deposit balance fell. The four-bank comparison cannot isolate CASA from depositor composition, SCB-related stress or corporate-bond stress, and does not establish whether H2 holds in the intended bank sample.')
            paras.append('There are 64 reconstructed quarterly deposit-interest-expense magnitudes for 2021-2024, including sixteen Q4 values obtained from annual minus nine-month cumulative amounts. A further Q4 derivation covers ACB 2020 in the baseline. Python and R independently check this arithmetic and preserve all eighteen annual totals separately. The counterparty scope of these expense lines remains unresolved, so neither customer-only nor all-deposit funding-cost rates are calculated. Expense amounts reflect bank size and deposit volume as well as pricing; their graph cannot test H1.')
        if heading.startswith('7.'):
            paras=['The pilot establishes an auditable demand-account definition and complete main-window quantity controls for four banks, together with a reproducible expense-flow reconstruction. It does not establish whether initial CASA protected Vietnamese banks during tightening. The intended sample still requires expansion, and expense counterparty scope and realized bucket rates remain unresolved. Final hypothesis tests, practical implications and the abstract remain pending.']
        doc.add_heading(heading,1)
        for text in paras:
            text=text.replace('Annual totals are retained separately and are not treated as Q4-only expense.', 'Annual totals are retained separately; Q4-only expense is derived only by subtracting the immediately preceding same-year nine-month amount with matching scope. Python and R independently reconcile the derived value, and missing or conflicting inputs stop reconstruction.')
            doc.add_paragraph(text)
        if heading.startswith('1.'):
            doc.add_paragraph('The foundation paper shows that cheap deposit relationships can create franchise value that erodes when deposits leave (Drechsler et al., 2026). However, it (and the earlier literature reviewed here) does not establish whether Vietnamese banks with higher pre-tightening demand-account shares retained a comparable funding-cost advantage and demand balances during the 2022 episode. This study fills that gap by constructing an auditable quarterly comparison of fixed pre-event exposure, deposit quantities and, where accounting scope permits, funding costs. The present contribution remains a planned test; the pilot alone cannot establish the substantive findings.')
        if heading.startswith('4.'):
            doc.add_paragraph('ACB reports a separately labelled non-term savings category in 2024 and provides a comparable breakdown for 2023 year-end. The main narrow series consistently retains the explicit demand-account line; non-term savings are stored separately and a savings-inclusive alternative is computed only where disclosed. At 2023 year-end, the original savings category of 274,083,407 VND million equals later term savings of 269,599,658 plus non-term savings of 4,483,749. The demand-account balance of 103,970,539 is unchanged. This reconciles the presentation change without silently enlarging the main numerator. Earlier savings splits remain missing; this narrow measure is not asserted to equal every bank-published CASA definition.')
            doc.add_paragraph('The HDBank feasibility extension illustrates why discovering reports does not by itself establish a comparable panel. Twenty official consolidated reports for 2020–2024 have been retained, and selected notes supply 57 image-checked values held outside the main panel. For the same 2021 year-end date, the Q3 2022 statement reports demand deposits of 23,949,408 VND million, whereas the reviewed 6M 2022 statement separately reports VND and foreign-currency demand-account balances summing to 23,925,107. Both report total customer deposits of 183,283,117. The 24,301 difference may reflect classification or revision; its cause has not been established. No undisclosed savings split is imputed and HDBank is not counted as a fifth regression bank.')
        if heading.startswith('2.'):
            doc.add_paragraph('Five legitimate full-text copies are now archived, with version-specific locators in the literature methods matrix. The FTU paper by Le et al. (2023), Table 1 and Sections 3.2–3.3, defines an annual log customer-deposit outcome and an expense-to-average-deposit rate measure. Those choices do not verify the scope of the present quarterly expense numerator. Its random-effects choice also addresses a different objective, including a time-invariant ownership main effect; this project instead uses bank effects and time-varying exposure–regime interactions. The distinction supports a cautious application rather than importing an estimator or coefficient mechanically. Original FTU pages 59–60 were visually reviewed after local OCR resolved a damaged text layer.')
        if heading.startswith('5.'):
            doc.add_paragraph('The pooled regime model and the event-study reference must be distinguished. In the pooled model, exposure interacted with tightening or easing is compared with the omitted pre-tightening regime within the 2021–2024 window, conditional on bank and quarter effects. It is not a single-quarter comparison with 2022Q2. That quarter is the omitted event-study interaction and the base for the separately implemented accounting decomposition. Baseline CASA is measured in percentage points, so interaction coefficients are log-point differences per one percentage point of baseline exposure. Unit conversions are stated explicitly when considering a ten-percentage-point contrast.')
        if heading.startswith('6.') and exploratory:
            doc.add_heading('6.1 Exploratory genuine-data fits and sensitivity — not final hypothesis tests',2)
            controlled=next(r for r in exploratory_rows if r['excluded_bank']=='NONE' and 'lagged_controls' in r['specification'] and r['term']=='exp_tight')
            uncontrolled=next(r for r in exploratory_rows if r['excluded_bank']=='NONE' and r['specification']=='bank_and_quarter_FE' and r['term']=='exp_tight')
            omitted=[r for r in exploratory_rows if r['excluded_bank']!='NONE' and r['term']=='exp_tight']
            doc.add_paragraph(f"A separate exploratory runner fits genuine demand-balance regressions to the existing {exploratory['observations']} complete observations for ACB, MBB, TCB and VPB. These point estimates do not bypass the main pipeline's minimum-sample safeguards. The bank-and-quarter fixed-effects specification with lagged log assets and loan-to-deposit controls produces a tightening interaction of {float(controlled['estimate']):.6f}; the specification without those controls yields {float(uncontrolled['estimate']):.6f}. No p-values, confidence intervals or claims of statistical significance are reported for this four-bank exercise.")
            doc.add_paragraph(f"Dropping one bank at a time leaves 48 observations and three banks per fit. The controlled tightening coefficients range from {min(float(r['estimate']) for r in omitted):.6f} to {max(float(r['estimate']) for r in omitted):.6f}. Omitting MBB changes the sign relative to the full controlled fit. The change in sign across specifications and bank exclusions demonstrates sensitivity of the point estimates; it does not support accepting or rejecting H2. The exercise also does not test H1 because no matched funding-cost outcome is observed.")
            doc.add_paragraph('All six fitted specifications were independently reproduced using an explicit dummy-variable least-squares design in Python/NumPy, in addition to the R fixed-effects/lm crosscheck. Agreement verifies the implemented algebra and sample handling, not identification or generalizability. The purposively collected pilot can differ from the intended sample in ownership, customer mix, digital services and exposure to contemporaneous confidence shocks. These unresolved differences are material even when within-bank and common-quarter variation are removed.')
            table=doc.add_table(rows=1,cols=4);table.style='Table Grid'
            for cell,label in zip(table.rows[0].cells,['Exploratory specification','Tightening coefficient','Rows','Banks']):cell.text=label
            for r in [controlled,uncontrolled,*omitted]:
                label=('Omit '+r['excluded_bank']) if r['excluded_bank']!='NONE' else ('Full: controls' if 'lagged_controls' in r['specification'] else 'Full: no controls')
                for cell,value in zip(table.add_row().cells,[label,f"{float(r['estimate']):.6f}",r['observations'],r['banks']]):cell.text=value
            doc.add_picture(str(exploratory_file.parent/'point_estimate_sensitivity.png'),width=Cm(16))
            doc.paragraphs[-1].paragraph_format.space_before=Pt(8)
    doc.add_heading('References',1)
    proposal=next((ROOT/'01_PRIMARY_SOURCES/approved_phase1').glob('*Research_Proposal*.docx'))
    original=[p.text for p in Document(proposal).paragraphs]
    references=[t for t in original if 'https://doi.org/' in t and t.startswith(('Drechsler,','Egan,','Le,','Li,','Ngo,','Nguyen,'))]
    references=list(dict.fromkeys(references))
    references.append('Iyer, R., & Puri, M. (2012). Understanding bank runs: The importance of depositor-bank relationships and networks. American Economic Review, 102(4), 1414–1445. https://doi.org/10.1257/aer.102.4.1414')
    for reference in sorted(references):doc.add_paragraph(reference)
    doc.add_heading('Appendix A. Current source-feasibility audit — not final descriptive statistics',1)
    with input_path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    tab=doc.add_table(rows=1,cols=4);tab.style='Table Grid'
    for cell,text in zip(tab.rows[0].cells,['Bank','Period','Narrow CASA (%)','Cost scope']):cell.text=text
    for row in rows:
        values=[row['bank_code'],f"{row['year']}Q{row['quarter']}",f"{100*int(row['demand_deposits_mn'])/int(row['customer_deposits_mn']):.2f}",row['deposit_expense_scope']]
        for cell,text in zip(tab.add_row().cells,values):cell.text=text
    reports=list((ROOT/'data/raw/reports').glob('*.pdf'))
    doc.add_paragraph(f"Coverage: {audit['banks']} banks, {len(rows)} bank-quarters, {len(reports)} retained PDF files and {audit['raw_lines']} immutable transcribed values. Retained PDFs include aliases, alternative report versions and abbreviated documents; not all have been reviewed in full. All four banks have four observed 2020 baseline quarters and both Q2/Q3 2022. Publication evidence and exact-byte/page equivalence are recorded separately in data/processed/source_alias_publication_register_v1.csv. Some issuer publication dates and mirror equivalences remain unresolved. See data/source_queue_v2.csv and data/raw/extracts for the audit trail.")
    doc.add_paragraph('Reconstructed Q3 2022 deposit-expense magnitudes: TCB 2,203,997 and VPB 3,528,495 VND million, each from adjacent 9M minus 6M YTD. These are not confirmed customer-only expense observations and do not identify a customer funding-cost outcome. VPB 2024 annual expense is 21,300,529 VND million, kept separate from quarter-only flows.')
    doc.add_paragraph('MB Q3 2022 deposit expense is similarly reconstructed as 2,598,836 VND million from adjacent 9M minus 6M YTD; counterparty scope remains unknown. MB 2022Q4 and 2023Q4 deposit stocks are directly reported prior-year comparatives in later statements, with observation period and source-report period retained separately. They are not interpolated observations. Differences between report versions require reconciliation before final sample inclusion.')
    doc.add_paragraph(f"Source-version checks are separate from the {audit['raw_lines']} main extracted values: 21 audited MB values match the selected observations, while three VPB year-end asset totals differ between quarterly and audited versions. The audited asset totals are selected explicitly. The workbook and version-check CSV files retain both alternatives and the selection reason. The annual-to-quarter flow audit identifies both source reports and the arithmetic for all {audit['q4_flows_derived']} derived Q4 values.")
    for figure in ['bank_CASA_2020_2024','CASA_Q2_Q3_2022','demand_balances_index_Q2_Q3_2022','reported_deposit_expense_2021_2024']:
        doc.add_picture(str(ROOT/f'outputs/public_pilot_figures_v2/{figure}.png'),width=Cm(15.5))
    for sid in ['TCB_2022Q2_CONSOLIDATED','TCB_2022Q3_CONSOLIDATED','VPB_2022Q2_CONSOLIDATED','VPB_2022Q3_CONSOLIDATED','MBB_2022Q3_CONSOLIDATED_MIRROR','VPB_2024Q4_CONSOLIDATED_MIRROR']:
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        doc.add_paragraph(sid+': '+meta['source_url'])
    footer=s.footer.paragraphs[0];footer.alignment=1
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    for table in doc.tables:
        header=OxmlElement('w:tblHeader');table.rows[0]._tr.get_or_add_trPr().append(header)
        for row in table.rows:
            row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    for paragraph in [*doc.paragraphs,*[p for table in doc.tables for row in table.rows for cell in row.cells for p in cell.paragraphs]]:
        for text_run in paragraph.runs:
            text_run.font.name='Times New Roman';text_run.font.size=Pt(12)
    doc.save(target)
    # Structural verification; no claim of rendered pagination/visual review.
    check=Document(target)
    alltext='\n'.join(p.text for p in check.paragraphs)
    assert TITLE in alltext and len(references)==9 and len(check.tables)==(2 if exploratory else 1)
    assert len(check.tables[-1].rows)==len(rows)+1 and check.styles['Normal'].font.size.pt==12
    summary=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),file=target.relative_to(ROOT).as_posix(),
      sha256=hashlib.sha256(target.read_bytes()).hexdigest(),paragraphs=len(check.paragraphs),
      narrative_words=len(alltext.split()),references=len(references),pilot_table_rows=len(rows),
      a4=True,font='Times New Roman 12',line_spacing=1.5,page_number_field=True,
      descriptive_results_available=True,inferential_models_executed=0,input_md5=input_md5,
      exploratory_real_data_fits=exploratory['fits'] if exploratory else 0,
      analysis_run=latest.parent.relative_to(ROOT).as_posix(),ready_for_submission=False,visual_render_checked=False)
    (out/f'draft_build_v{args.version}.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
