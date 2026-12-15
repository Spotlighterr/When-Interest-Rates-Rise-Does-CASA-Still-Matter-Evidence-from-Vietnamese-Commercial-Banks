"""Build the teacher-revised paper from frozen inputs and actually executed R results."""
from pathlib import Path
from copy import deepcopy
import argparse,hashlib,json,re,shutil,math,importlib.util
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.shared import Cm,Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--version',type=int,default=1);args=ap.parse_args()
OUT=ROOT/f'outputs/revision/20261215_report_v{args.version}';OUT.mkdir(parents=True,exist_ok=False);(OUT/'figures').mkdir()
RUN=ROOT/'outputs/revision/20261215_analysis_v1'
assert json.loads((RUN/'key_results.json').read_text())['status']=='COMPLETED'
NAME='When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks'
TITLE='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
SRC=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v32.docx'
doc=Document(SRC);original=list(doc.element.body)
results=pd.read_csv(RUN/'all_model_results_with_inference.csv');primary=pd.read_csv(RUN/'primary_three_window_results.csv');pre=pd.read_csv(RUN/'pretrend_tests.csv')
annual=pd.read_csv(RUN/'annual_CASA_mean_reversion_check.csv')
data=pd.read_csv(ROOT/'data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv')
s=data[(data.eligible_main==True)&data.year.between(2021,2024)].copy();s['tq']=4*s.year+s.quarter-1
expos=s[['bank','pre_casa2020_pct']].drop_duplicates();s['group']=np.where(s.pre_casa2020_pct>=expos.pre_casa2020_pct.median(),'Higher CASA','Lower CASA')
s['phase']=np.select([s.tq<8090,s.tq<8092,s.tq<8094],['Reference','Hike','Adjust'],default='Later')
def row(model,term):
    z=results[(results.model==model)&(results.term==term)];assert len(z)==1,(model,term);return z.iloc[0]
def pval(x,d=3):return '<0.001' if float(x)<.001 else f'{float(x):.{d}f}'
def beta(x,d=4):return f'{float(x):+.{d}f}'
def pct(x):return 100*math.expm1(float(x))
H=row('primary_NB151_three_windows','E_Hike');A=row('primary_NB151_three_windows','E_Adjust');L=row('primary_NB151_three_windows','E_Later')
Q=row('secondary_log_nonterm','E_Hike');C=row('secondary_reported_casa_pct','E_Hike');CA=row('secondary_reported_casa_pct','E_Adjust')
CON=row('primary_Hike_minus_Adjust','delta_HikeAdjust')
placebo=pd.read_csv(RUN/'preperiod_placebo.csv').iloc[0]
def normal(p):
    for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(12);r.bold=False
def change(i,text):
    p=Paragraph(original[i],doc);p.text=text
    if p.style.name=='Normal':normal(p)
def delete(i):
    e=original[i]
    if e.getparent() is not None:e.getparent().remove(e)

AGR=('Agribank was excluded because a comparable quarterly dataset could not be assembled from the sources available for this study. '
     'Nine of the twenty report positions for 2020-2024 remained unresolved in the collection, including 2022Q3 and two quarters of the 2020 baseline. '
     'The available reports had not yielded verified, scope-consistent observations for the required deposit and expense fields. '
     'Non-listing and full state ownership describe the institution, but are not the sample-selection criteria.')
abstract=(f'This study examines whether initial CASA predicts funding-cost sensitivity and deposit retention at Vietnamese commercial banks. '
 'A balanced panel covers 20 banks and 320 bank-quarter observations over sixteen quarters during 2021-2024, with exposure fixed at mean 2020 CASA. '
 'The primary specification relates quarterly deposit-interest expense to initial CASA, conditional on average deposit volumes and bank and quarter fixed effects. '
 'Separate windows distinguish the late-2022 rate increases, early-2023 adjustment and later quarters. '
 f'For ten-percentage-point greater initial CASA, the hike-window log-expense coefficient is {H.estimate:.4f}, about {pct(H.estimate):.2f}%, '
 f'with a wild-cluster bootstrap p-value of {pval(H.p_value_wild)}. '
 f'The adjustment and later coefficients are {A.estimate:.4f} and {L.estimate:.4f}; none of the three primary tests rejects at 5% after Holm adjustment. '
 f'The hike-window non-term-balance coefficient is {Q.estimate:.4f}, with p={pval(Q.p_value_wild)}. '
 'Ownership and size interactions, a sample excluding BID, CTG and VCB and reconciliation exclusions do not establish cost protection. '
 'Higher-CASA banks retain lower descriptive funding-cost levels, but the resilience predictions remain inconclusive. '
 'Differential pretrends and concurrent banking stress restrict interpretation to associations. Missing category-specific realized rates prevent composition-versus-repricing decomposition.')
change(36,abstract)
delete(43)
change(41,'The foundation paper is Deposit Franchise Runs by Drechsler, Savov, Schnabl, and Wang (2026). Its central tension is that cheap deposits create franchise value while their departure can undermine that value. This study adopts the joint price-and-quantity perspective and applies it to Vietnamese bank accounts. Initial CASA represents the importance of low-paid funding before the rate increases; subsequent expense and balance changes indicate how durable that advantage appears in the accounting data. The measures cover bank-level funding relationships rather than the foundation paper\'s insured and uninsured depositor categories.')
change(44,'Quarterly deposit-interest expense is the primary cost-side outcome, conditional on average customer and interbank deposits. This avoids the overlapping four-quarter window of the provider TTM indicator. The TTM measure and expense relative to assets provide complementary comparisons, while log non-term balances measure the quantity dimension. Expense counterparty coverage and differences in non-term savings classifications define the measurement limits discussed in Section 3.')
change(45,f'The balanced panel contains 320 observations from 20 banks. The estimated proportional change in conditional expense from the reference period to 2022Q3-Q4 is {pct(H.estimate):.2f}% higher per ten percentage points of initial CASA, but the bootstrap p-value is {pval(H.p_value_wild)}. The corresponding non-term-balance coefficient is {Q.estimate:.4f}, with p={pval(Q.p_value_wild)}. Separating early-2023 adjustment from the rate-increase window reveals that the pooled episode conceals different expense-to-assets movements. The main result is a distinction between a persistent cost-level advantage and uncertain resilience when market conditions change.')
change(46,'The analysis tests whether these patterns survive controls for baseline size, state-majority ownership and changes in sample composition. Pre-event expense dynamics remain important, and accounting normalization changes the secondary results. The contribution is therefore a transparent comparison of observed funding responses, with the data requirements for a stronger test of franchise durability made explicit.')
change(56,'These strands lead to two directional hypotheses. H1 predicts that banks with higher pre-tightening CASA experience a smaller increase in funding cost during the rate-increase window. Its primary observable implication is a negative initial-CASA interaction in quarterly deposit expense conditional on funding volumes. H2 predicts a smaller decline, or stronger growth, in non-term customer-deposit balances and therefore a positive interaction for log balances. The cost test is conditional on the measured deposit base; it is not an estimate of the total effect of changing a bank\'s CASA ratio. The TTM cost indicator provides a secondary test on a broader, smoothed measure.')
change(60,AGR+' Eligibility requires at least three valid 2020 CASA quarters and complete main outcomes during 2021-2024. VietABank has only one valid baseline quarter and is excluded under the same coverage rule. The resulting sample consists of twenty conventional commercial banks with branch networks, each observed for sixteen quarters. Missing baseline observations are not imputed. Appendix A records the bank list and the coverage conditions.')
change(64,'The primary cost-side outcome is the logarithm of positive quarterly deposit-interest expense, FiinPro field NB151. Log endpoint-average customer plus interbank deposits controls for the scale of the deposit base. STB statements explicitly support the all-deposit scope; the other nineteen banks retain unresolved counterparty labels. Consequently, this specification measures expense at a given observed funding volume. It is the closest consistently available quarterly accounting test of the cost hypothesis, while retaining a boundary between a conditional amount and a matched customer-deposit rate.')
change(65,'FiinPro indicator RT0287 supplies the secondary TTM funding-cost proxy, in percentage points. It covers a broader liability base and its components have not been independently reconstructed for every bank. Two adjacent TTM observations overlap in three of their four underlying quarters. This smooths changes and can carry earlier repricing into subsequent quarters. It motivates using the non-overlapping quarterly expense flow as the primary outcome and retaining RT0287 as a comparison of reported funding costs. Clustering by bank accounts for within-bank dependence but does not remove the overlap or resolve differences in accounting scope.')
change(68,'Sensitivity specifications use the natural logarithm of mean quarter-end total assets in 2020 and a state-majority indicator for BID, CTG and VCB, each interacted with the three windows. These baseline characteristics may distinguish deposit franchises from size and perceived state backing. Asset observations are available for all eighty baseline bank-quarters, but thirty-four come from sources with an unspecified aggregation scope; size controls are therefore sensitivity checks. Lagged assets, loans relative to customer deposits and equity relative to assets provide an additional complete-case specification. The sample excluding BID, CTG and VCB excludes the three state-majority banks rather than interpreting their dummy coefficient as a separate causal effect.')
change(70,'Positive quarterly NB151 expense is available for all 320 main observations. Four-quarter expense totals agree with the annual amount within VND 2 million in 72 of 80 bank-years. Eight bank-years are flagged and excluded in a sensitivity sample: ABB 2022, CTG 2021-2023, SHB 2021-2023 and VCB 2021. They represent 32 quarterly observations, not eight observations. The restricted sample has 288 observations and twenty banks, with unequal time coverage. A separate balanced restriction removes all four affected banks and leaves sixteen banks with 256 observations.')
change(75,'The primary model estimates log Expense_it = alpha_i + lambda_t + beta_H(E_i * Hike_t) + beta_A(E_i * Adjust_t) + beta_L(E_i * Later_t) + gamma log Deposits_it + u_it. E_i is mean 2020 reported CASA in ten-percentage-point units. Deposits is the endpoint-average sum of customer and interbank deposits. Bank fixed effects absorb persistent cross-bank levels, and quarter fixed effects absorb common time shocks. The coefficients measure exposure-related changes relative to the reference window. The same exposure and windows are used for log non-term balances, CASA share, the TTM proxy and expense relative to assets; only the expense-amount model includes the contemporaneous funding-volume control.')
change(76,'The reference window is 2021Q1-2022Q2. Hike covers 2022Q3-Q4, Adjust covers 2023Q1-Q2, and Later covers 2023Q3-2024Q4. These contain six, two, two and six quarters respectively. Rate increases in late September and October 2022 motivate the hike window, although the first increase occurs near the end of 2022Q3 (Kim Loan, 2022; Huong Giang, 2022). Cuts in some policy rates begin in March 2023, within adjustment; refinancing-rate reductions follow from April through June (State Bank of Viet Nam, 2023, Appendix 1, p. 62). Separating the two short windows avoids interpreting their average as the effect of uninterrupted tightening. Quarterly accounts can still reflect lagged repricing; the windows organize the comparison rather than isolate a policy experiment.')
change(77,'A single quarterly expense specification guides the cost-side interpretation. The non-term-balance model addresses H2, and the other cost and share measures are secondary. This hierarchy limits selective emphasis when signs differ across accounting measures. It was specified for this revision, rather than preregistered before the data were first examined. All three primary-window tests are reported, together with Holm-adjusted bootstrap p-values for that family. P-values for secondary outcomes, alternative samples and controls are reported without adjustment across those additional specifications and should be read as exploratory evidence.')
change(78,'Conventional confidence intervals use bank-clustered covariance estimates and t critical values with G-1 degrees of freedom, where G is the number of banks in the fitted sample. Main models have twenty clusters. The null-imposed wild-cluster bootstrap uses Webb six-point weights and 9,999 draws. It supplements rather than replaces conventional inference; neither procedure supplies a source of exogenous variation. Each bootstrap test uses the same seed (20261215) and 9,999 draws. Coefficient tests are two-sided.')
change(79,'The coefficient difference beta_H - beta_A is tested directly. It compares exposure-related expense changes between the hike and adjustment windows. Comparing the two separate p-values would not test that difference. A reparameterized regression estimates the same contrast and supports a wild-bootstrap test under its null. The contrast remains a comparison of conditional associations, with a wide confidence interval expected when the two windows each contain only two quarters.')
change(80,'The event study replaces the three phase interactions with quarter-specific interactions and omits 2022Q2. For the quarterly expense outcome it retains the deposit-volume control. A joint Wald test covers five pre-event interactions, 2021Q1-2022Q1. A separate preperiod placebo uses only 2021Q1-2022Q2 and an artificial break at 2021Q4. These diagnostics distinguish evidence against stable prior relationships from a failure to detect it; they do not establish parallel trends when the null is not rejected.')
change(81,'Baseline log size and state-majority ownership enter only through their interactions with Hike, Adjust and Later. Their time-invariant levels are absorbed by bank fixed effects, while the phase indicators themselves are absorbed by quarter fixed effects. Separate size, ownership and joint-control regressions show how the CASA interaction changes with each restriction. A specification excluding BID, CTG and VCB asks whether the result is confined to the state-majority group. These comparisons address observable dimensions of confidence and scale without claiming to control directly for each bank\'s SCB-related deposit inflows or bond-market exposure.')
change(82,'CASA ratios may also converge after unusually high initial values. A separate annual-interaction model relates the ratio to 2020 exposure interacted with 2022, 2023 and 2024, using 2021 as reference. It is estimated without the three phase interactions: combining the two sets would create linear dependence. This annual model describes exposure-related changes at a coarser frequency and is not a correction that eliminates regression to the mean. The quantity test and an alternative 2021 exposure provide complementary checks on the role of the baseline definition.')
change(83,'Several simultaneous developments remain outside these controls. The SCB episode, corporate-bond stress and shifts between banks can affect funding quantities and prices through confidence rather than CASA. High-CASA banks also differ in scale, business models and depositor composition. Contemporary deposit volume may itself respond to the same shocks, so conditioning on it changes the estimand. The models identify conditional cross-bank associations with observed exposure, rather than a policy effect or the outcome of a managerial intervention that raises CASA.')
change(84,'H1 predicts a negative hike-window cost coefficient and H2 a positive log-balance coefficient. Point signs, confidence intervals and the declared inference procedures are reported together. Retaining lower funding-cost levels and experiencing smaller cost increases are separate claims. The main hypothesis tests concern changes in the measured outcomes after persistent bank levels have been absorbed, while the descriptive group comparison documents the levels themselves.')
change(86,'The secondary asset-normalized measure equals 400 times quarterly expense divided by endpoint-average assets. It is an annualized percentage burden. The TTM proxy, this burden and the volume-conditioned amount respond differently to liability composition and bank growth. A common coefficient sign is therefore not required by accounting, and a negative burden coefficient does not by itself measure cheap-deposit repricing. The economic interpretation follows each numerator, denominator and reporting period rather than selecting the measure with the smallest p-value.')

# Produce new figures from observed data and actual coefficient files.
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.labelsize':9,'legend.fontsize':8})
colors={'Higher CASA':'#174978','Lower CASA':'#B67A22'}
fig,axs=plt.subplots(2,2,figsize=(10,6.2),layout='constrained')
for ax,var,label in zip(axs.flat,['log_deposit_expense','cof_ttm_pct','reported_nonterm_deposits_mn','reported_casa_pct'],['Log quarterly expense','TTM cost proxy (%)','Log reported non-term balance','Reported CASA (%)']):
    for group,color in colors.items():
        z=s[s.group==group].copy()
        if var=='reported_nonterm_deposits_mn':z[var]=np.log(z[var])
        g=z.groupby('tq')[var].mean();ax.plot(g.index,g.values,color=color,label=group,lw=1.8)
    for x in [8089.5,8091.5,8093.5]:ax.axvline(x,color='#999999',ls=':',lw=.8)
    ax.set_title(label);ax.set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4'],rotation=25);ax.legend(frameon=False)
fig.savefig(OUT/'figures/Figure_1.png',dpi=190);plt.close(fig)
wide=s.pivot(index='bank',columns='tq',values=['cof_ttm_pct','reported_nonterm_deposits_mn']);dx=wide['cof_ttm_pct'][8091]-wide['cof_ttm_pct'][8087];dy=100*np.log(wide['reported_nonterm_deposits_mn'][8091]/wide['reported_nonterm_deposits_mn'][8087]);corr=float(dx.corr(dy))
fig,ax=plt.subplots(figsize=(8.8,5.0),layout='constrained');ax.scatter(dx,dy,color='#174978')
for bank in dx.index:ax.annotate(bank,(dx[bank],dy[bank]),xytext=(3,3),textcoords='offset points',fontsize=7)
ax.axhline(0,color='#888888',lw=.6);ax.axvline(0,color='#888888',lw=.6);ax.set_xlabel('TTM cost-proxy change (pp), 2021Q4-2022Q4');ax.set_ylabel('Non-term balance log change x 100, 2021Q4-2022Q4');fig.savefig(OUT/'figures/Figure_2.png',dpi=190);plt.close(fig)
events=pd.read_csv(RUN/'event_study_coefficients.csv')
def eventplot(ax,outcome,title):
    z=events[events.outcome==outcome].sort_values('tq');ax.axhline(0,color='#777777',lw=.8);ax.axvspan(8089.5,8091.5,color='#E8EFF6');ax.axvspan(8091.5,8093.5,color='#FFF0DC')
    ax.errorbar(z.tq,z.estimate,yerr=[z.estimate-z.ci_low,z.ci_high-z.estimate],fmt='o',ms=3,color='#174978',ecolor='#8BA5BC',elinewidth=.9,capsize=2);ax.plot([8089],[0],marker='s',ms=4,color='#777777');ax.set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4'],rotation=25);ax.set_title(title)
fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained');eventplot(axs[0],'log_deposit_expense','Quarterly log expense; volume controlled');eventplot(axs[1],'log_nonterm','Log non-term balance');fig.savefig(OUT/'figures/Figure_3.png',dpi=190);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained');eventplot(axs[0],'cof_ttm_pct','Secondary TTM funding cost');
for group,color in colors.items():
 z=s[s.group==group].groupby('tq')['deposit_expense_assets_burden_pct'].mean();axs[1].plot(z.index,z.values,label=group,color=color)
axs[1].set_title('Expense / average assets (% annualized)');axs[1].set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4'],rotation=25);axs[1].legend(frameon=False);fig.savefig(OUT/'figures/Figure_4.png',dpi=190);plt.close(fig)

frag=Document()
def para(t,style=None):
    p=frag.add_paragraph(t,style=style)
    if not style:normal(p)
    return p
def heading(t,level=1):return para(t,'Heading '+str(level))
def table(caption,headers,rows,note):
    para(caption);t=frag.add_table(rows=1,cols=len(headers));t.style='Table Grid'
    for c,x in zip(t.rows[0].cells,headers):c.text=str(x)
    for rowvalues in rows:
        for c,x in zip(t.add_row().cells,rowvalues):c.text=str(x)
    for rowx in t.rows:
        for c in rowx.cells:
            for p in c.paragraphs:
                p.paragraph_format.line_spacing=1.;p.paragraph_format.space_after=Pt(2)
                for r in p.runs:r.font.name='Times New Roman';r.font.size=Pt(10.5);r.bold=False
    para('Notes: '+note);return t
def figure(n,caption):
    frag.add_picture(str(OUT/f'figures/Figure_{n}.png'),width=Cm(15.5));para('Figure '+str(n)+'. '+caption)
heading('5. Empirical results')
para('The results distinguish three questions. First, do high-CASA banks continue to have lower funding-cost levels? Second, is greater initial CASA associated with a smaller conditional expense increase or stronger deposit retention during the hike window? Third, do conclusions depend on the window, bank group or accounting measure? The descriptive comparison answers the first question; the fixed-effects models and their sensitivity checks address the latter two. Table 2 gives the primary expense model and the non-term-balance test before considering the secondary measures.')
rows=[]
for model,label in [('primary_NB151_three_windows','Log expense'),('secondary_log_nonterm','Log non-term balance')]:
 for term,window in [('E_Hike','Hike'),('E_Adjust','Adjust'),('E_Later','Later')]:
  r=row(model,term);holm=primary.set_index('term').loc[term,'p_holm_wild'] if model.startswith('primary') else None
  rows.append([label,window,f'{beta(r.estimate,3)} ({r.std_error:.3f})',pval(r.p_value_wild),pval(holm) if holm is not None else '-',int(r.n)])
table('Table 2\nPrimary quarterly expense and non-term-balance estimates',['Outcome','Window','Beta (SE)','Wild p','Holm p','N'],rows,'Exposure is per 10 pp mean 2020 CASA. All models have bank and quarter fixed effects and twenty bank clusters. Only log expense controls for log average customer plus interbank deposits. Holm p-values adjust the three primary expense-window tests; other p-values are raw. Standard errors are conventionally bank-clustered.')
heading('5.1. Descriptive patterns: levels and changes',2)
figure(1,'Equally weighted quarterly means for ten higher- and ten lower-baseline-CASA banks. Groups are fixed using median 2020 exposure. Dotted lines separate the reference, hike, adjustment and later windows. Expense and balance panels show means of logs; these group means are not conditional regression estimates.')
means=s.groupby(['group','phase'])['cof_ttm_pct'].mean()
para(f'Figure 1 shows lower mean TTM costs for the higher-CASA group in every window. Reference-window means are {means["Higher CASA","Reference"]:.3f}% and {means["Lower CASA","Reference"]:.3f}%; the hike-window means are {means["Higher CASA","Hike"]:.3f}% and {means["Lower CASA","Hike"]:.3f}%. The difference in levels is economically consistent with low-paid transaction funding. It does not establish that the lower-cost group experiences a smaller increase. Bank fixed effects absorb persistent level differences. The interactions measure changes in the exposure-outcome relationship relative to the reference period.')
para('The quantity panels also distinguish the reported share from the amount held. A bank can retain more non-term funding in nominal terms while its CASA ratio declines if other deposits grow faster. Aggregate non-term balances likewise do not identify the destination of funds leaving a category. A shift into the same bank\'s term products and a transfer to another bank have different implications for funding stability even if both reduce CASA. The data track bank-level categories, not customer account transitions.')
para('Quarterly expense responds to the size of the funding base as well as the amount paid per unit of funding. This is why a raw group difference in the log-expense panel is not the same estimand as the conditional model. During a period of rapid deposit growth, expenditure can rise even when a bank retains favorable pricing. Conversely, a bank that loses funding can reduce total expense while facing higher rates on the remaining balances. The descriptive panels establish the accounting context for the regression rather than a ranking of the quality of each bank\'s deposit franchise.')
heading('5.2. Quarterly funding expense and H1',2)
para(f'The primary hike-window coefficient is {beta(H.estimate)} log points per 10 pp higher initial CASA, with a bank-clustered standard error of {H.std_error:.4f}. The associated proportional difference is {pct(H.estimate):.2f}%. Its conventional 95% interval runs from {H.ci_low:.4f} to {H.ci_high:.4f} log points and its wild-bootstrap p-value is {pval(H.p_value_wild)}. The positive point sign is opposite to H1\'s negative prediction, but the interval includes both a modest decrease and an increase in conditional expense. The hike-window test therefore does not establish either the predicted protection or a statistically precise positive penalty.')
para(f'The adjustment-window estimate is {beta(A.estimate)} ({A.std_error:.4f}), equivalent to {pct(A.estimate):.2f}%, and the later-window estimate is {beta(L.estimate)} ({L.std_error:.4f}), equivalent to {pct(L.estimate):.2f}%. Their raw bootstrap p-values are {pval(A.p_value_wild)} and {pval(L.p_value_wild)}. Across the three declared primary tests, Holm-adjusted p-values are {pval(primary.set_index("term").loc["E_Hike","p_holm_wild"])}, {pval(primary.set_index("term").loc["E_Adjust","p_holm_wild"])} and {pval(primary.set_index("term").loc["E_Later","p_holm_wild"])}. None rejects at the 5% family-wise level. The later raw threshold crossing should therefore not be treated as an independent confirmation of a general CASA cost penalty.')
para(f'The direct hike-minus-adjustment contrast is {beta(CON.estimate)} log points, with a standard error of {CON.std_error:.4f}, conventional p={pval(CON.p_value_cluster_t)} and wild p={pval(CON.p_value_wild)}. Its interval is [{CON.ci_low:.4f}, {CON.ci_high:.4f}]. The point estimate suggests a larger expense association during adjustment, but the direct bootstrap comparison is inconclusive. This distinction matters because significance in one window and insignificance in another does not establish that their coefficients differ. Both short windows contain limited time variation and share a common set of bank exposures.')
para('The positive expense associations can reflect several economic channels. Repricing of term balances, replacement of departing cheap funds, growth in interest-bearing funding outside the measured customer base and differences in client mix can all affect expense conditional on the observed deposit base. The contemporaneous volume control also conditions on a quantity that may respond to the banking stress. Accordingly, the finding concerns the observed expense relationship at a given measured volume, rather than the total franchise effect of entering the episode with more CASA.')
heading('5.3. Non-term balances and H2',2)
qa=row('secondary_log_nonterm','E_Adjust');ql=row('secondary_log_nonterm','E_Later')
para(f'The hike-window log-balance coefficient is {beta(Q.estimate)}, or approximately {pct(Q.estimate):.2f}%, with wild p={pval(Q.p_value_wild)}. Its 95% interval [{Q.ci_low:.4f}, {Q.ci_high:.4f}] spans a decline and an increase. This is the predicted sign for H2, but not evidence precise enough to establish stronger retention. The adjustment coefficient is {beta(qa.estimate)} with p={pval(qa.p_value_wild)}, and the later coefficient is {beta(ql.estimate)} with p={pval(ql.p_value_wild)}. The signs and uncertainty do not support a stable exposure-related retention advantage across the three windows.')
para('Balances can remain resilient for reasons that are not captured by a high initial CASA ratio. Transaction needs, payroll relationships, corporate cash demand and perceived institutional safety may pull in different directions. In late 2022, confidence-related transfers can increase one bank\'s funding even if that institution did not offer the lowest rates. A bank with concentrated corporate deposits can also lose balances when large clients make payments or shift liquidity. The bank-level quantity model combines these developments; neither a positive point estimate nor a failure to reject identifies the relationship at the depositor level.')
para('The quantity evidence is still informative alongside the expense result. It prevents a strong interpretation that high-CASA banks clearly protected costs by retaining their initial cheap funding base. It also prevents the opposite claim that those banks suffered a demonstrated loss of non-term balances. The observed data admit both stronger and weaker retention within the uncertainty of the estimates. More detailed client-level flows or comparable depositor composition would be needed to separate deposit-franchise durability from differences in the shocks faced by each bank.')
heading('5.4. CASA shares, convergence and the cost-quantity comparison',2)
para(f'The secondary CASA-share interaction is {beta(C.estimate,3)} pp in the hike window, with raw wild p={pval(C.p_value_wild)}, and {beta(CA.estimate,3)} pp in the adjustment window, with p={pval(CA.p_value_wild)}. The point estimate is more negative in adjustment than in the hike window; no direct phase-difference test is reported for this secondary ratio. A declining share can reflect changes in both numerator and denominator; it is not a substitute for the log-balance retention test. These share comparisons are exploratory and their p-values are not adjusted across the secondary outcome family.')
para('The annual-interaction check uses a different time aggregation to assess whether the ratio declines broadly with its initial level. Relative to 2021, the coefficients for 2022, 2023 and 2024 are '+', '.join(f'{beta(r.estimate,3)} pp (p={pval(r.p_value_cluster_t)})' for r in annual.itertuples())+'. The 2023 relationship is visible at the annual frequency, but that does not identify a hike-specific effect or remove regression to the mean. The annual and phase interaction sets are not combined because they contain linearly dependent components. Appendix C reports the annual estimates with their conventional intervals.')
para(f'Figure 2 compares observed TTM cost changes and non-term balance growth from 2021Q4 to 2022Q4 across the twenty banks. The Pearson correlation is {corr:.4f}. This scatter is a descriptive cross-bank comparison ending in the hike window. It combines an overlapping TTM cost measure with a change in a reported deposit category, so it cannot estimate a realized deposit-price elasticity. Its purpose is to show whether the cost and quantity dimensions move together in the observed cross section, while the fixed-effects models use the full quarterly panel.')
figure(2,'Observed changes from 2021Q4 to 2022Q4 across twenty banks. The horizontal axis is the TTM funding-cost proxy change and the vertical axis is the non-term-balance log change multiplied by 100. Labels identify banks. The scatter is descriptive.')
heading('5.5. A matched-scope six-month accounting illustration',2)
for i in range(113,120):
    frag.element.body.insert(len(frag.element.body)-1,deepcopy(original[i]))
heading('5.6. Secondary cost measures and the timing of the pooled result',2)
tt=row('secondary_cof_ttm_pct','E_Hike');bh=row('secondary_expense_assets_burden','E_Hike');ba=row('secondary_expense_assets_burden','E_Adjust')
para(f'The secondary TTM hike coefficient is {beta(tt.estimate)} pp, with a raw wild p-value of {pval(tt.p_value_wild)}. This indicates a positive exposure-related increase in the smoothed broad funding-cost proxy, opposite to the protection prediction. It is a secondary, unadjusted comparison and its interpretation is constrained by the significant pre-event TTM dynamics. The broader numerator and three-quarter overlap can also separate its timing from the conditional quarterly expense measure.')
para(f'The expense-to-assets burden has a hike coefficient of {beta(bh.estimate)} annualized pp, with p={pval(bh.p_value_wild)}, and an adjustment coefficient of {beta(ba.estimate)} pp, with p={pval(ba.p_value_wild)}. The point estimate is more negative in adjustment than in the hike window. No direct difference test is reported for the two secondary burden coefficients. Separating the windows therefore clarifies the pattern of point estimates that a pooled episode coefficient obscures. It does not follow that policy easing caused the difference, since the same periods include changing deposit volumes, asset growth and funding composition.')
para('The two normalizations should not be ranked according to statistical significance. The expense model conditions on deposit volume. The burden measure divides expense by average assets, so either part of that ratio can change. The latter also depends on how the bank finances its assets and on the share of liabilities that bear interest. The study therefore reports the preselected primary model first, retains the full secondary results, and interprets disagreement as evidence about the accounting comparison rather than a reason to switch the preferred outcome after estimation.')
rows=[]
for model,label in [('secondary_cof_ttm_pct','TTM cost (pp)'),('secondary_expense_assets_burden','Expense/assets (pp)'),('secondary_reported_casa_pct','CASA share (pp)')]:
 for term,window in [('E_Hike','Hike'),('E_Adjust','Adjust'),('E_Later','Later')]:
  r=row(model,term);rows.append([label,window,f'{beta(r.estimate,3)} ({r.std_error:.3f})',pval(r.p_value_wild),int(r.n)])
table('Table 4\nSecondary outcomes under the three-window specification',['Outcome','Window','Beta (SE)','Wild p','N'],rows,'All models have bank and quarter fixed effects and twenty bank clusters. P-values are raw and not corrected for testing multiple secondary outcomes. Expense/assets is annualized accounting burden. TTM is a broad, overlapping funding-cost comparison; neither is a category-level realized deposit rate.')
heading('6. Robustness checks and pre-event diagnostics')
para('The robustness analysis asks whether the primary hike coefficient is explained by observable bank size, the state-majority group, exposure measurement or expense reconciliation. Table 5 keeps the same primary outcome, reference window and funding-volume control while varying one clearly stated restriction. The purpose is to show which comparisons are stable, not to select a preferred model from the resulting p-values. All three phase coefficients and the full model outputs are retained in the replication data.')
rs=row('robust_frozen_size','E_Hike');ro=row('robust_state_majority','E_Hike');rb=row('robust_size_and_state','E_Hike');rp=row('robust_exclude_state3','E_Hike')
para(f'Interacting frozen 2020 log size with all three windows gives a hike coefficient of {beta(rs.estimate)} with wild p={pval(rs.p_value_wild)}. Interacting state-majority ownership instead gives {beta(ro.estimate)} with p={pval(ro.p_value_wild)}, and the joint-control version gives {beta(rb.estimate)} with p={pval(rb.p_value_wild)}. These estimates remain positive and imprecise. State-majority ownership here refers specifically to BID, CTG and VCB. Its interactions allow their common window pattern to differ from the other banks, while the size interactions allow proportional scale to proxy for another source of heterogeneous adjustment.')
para(f'Excluding those three state-majority banks leaves seventeen banks and 272 observations. The primary hike coefficient becomes {beta(rp.estimate)}, with wild p={pval(rp.p_value_wild)}. The positive sign is therefore not confined to the three-bank state-majority group, although the remaining banks can still differ in state connections, perceived safety and customer composition. This restriction does not add Agribank or restore coverage of the full banking system. It answers the narrower question of whether the reported comparison depends on retaining BID, CTG and VCB in this observed sample.')
rr=row('robust_exclude_eight_bankyears','E_Hike');rrb=row('robust_balanced_exclude_flagged_banks','E_Hike');alt=row('robust_exposure2021','A_Hike');lag=row('robust_lagged_controls','E_Hike')
para(f'Excluding the eight flagged bank-years removes 32 bank-quarter observations and leaves an unbalanced panel of 288 observations. The hike coefficient is {beta(rr.estimate)} with wild p={pval(rr.p_value_wild)}. CTG and SHB then contribute only 2024, so this restriction changes both sample composition and time coverage. Removing all four flagged banks instead yields a balanced sixteen-bank panel with 256 observations; its coefficient is {beta(rrb.estimate)}, with conventional clustered p={pval(rrb.p_value_cluster_t)}. No bootstrap result is reported for that balanced restriction. The conventional threshold crossing is retained as a sensitivity result rather than promoted above the declared full-sample test.')
para(f'Using 2021 exposure gives a hike coefficient of {beta(alt.estimate)} with wild p={pval(alt.p_value_wild)}. Adding lagged balance-sheet controls gives {beta(lag.estimate)} with p={pval(lag.p_value_wild)} and 319 complete observations. Together with the ownership and size comparisons, these results suggest that the lack of a negative primary coefficient is not an artifact of one simple specification choice. They do not show that every omitted funding characteristic has been controlled or that a small positive point estimate is a structural effect. The baseline-year change also cannot eliminate the possibility that initial ratios reflect persistent bank strategies or temporary client balances.')
labels={'robust_frozen_size':'2020 size x windows','robust_state_majority':'State-majority x windows','robust_size_and_state':'Size and ownership x windows','robust_exclude_state3':'Exclude BID, CTG, VCB','robust_exclude_eight_bankyears':'Exclude 8 bank-years','robust_balanced_exclude_flagged_banks':'Balanced: exclude 4 flagged banks','robust_exposure2021':'2021 CASA exposure','robust_lagged_controls':'Lagged balance-sheet controls'}
rows=[['Primary',f'{beta(H.estimate,3)} ({H.std_error:.3f})',pval(H.p_value_wild),320,20]]
for model,label in labels.items():
 r=row(model,'A_Hike' if model=='robust_exposure2021' else 'E_Hike');rows.append([label,f'{beta(r.estimate,3)} ({r.std_error:.3f})',pval(r.p_value_wild) if pd.notna(r.p_value_wild) else '-',int(r.n),int(r.banks)])
table('Table 5\nPrimary hike-window sensitivity',['Specification','Hike beta (SE)','Wild p','N','Banks'],rows,'The outcome is log quarterly expense with the deposit-volume control and bank/quarter fixed effects. Raw wild p-values use 9,999 Webb draws. A dash denotes no bootstrap test, not a zero p-value. The balanced four-bank exclusion has conventional p='+pval(rrb.p_value_cluster_t)+'. The eight-bank-year exclusion is unbalanced; all other sample counts are stated explicitly.')
pp=float(pre[pre.outcome=='log_deposit_expense'].p_value.iloc[0]);pt=float(pre[pre.outcome=='cof_ttm_pct'].p_value.iloc[0]);pq=float(pre[pre.outcome=='log_nonterm'].p_value.iloc[0])
para(f'Table 6 and Figure 3 examine the pre-event relationship using 2022Q2 as reference. The primary quarterly expense model, including the deposit-volume control, has a joint pretrend p-value of {pval(pp,4)}. The TTM cost comparison gives {pval(pt,4)}, while log non-term balances give {pval(pq,4)}. The expense outcomes therefore exhibit exposure-related movement before the late-2022 increases. Splitting the subsequent window improves the temporal interpretation of the coefficients but does not remove this prior difference. For balances, failure to reject is compatible with limited precision and should not be interpreted as proof that the design satisfies parallel trends.')
para(f'The primary preperiod placebo uses only the 120 observations during 2021Q1-2022Q2 and an artificial break at 2021Q4. Its coefficient is {beta(placebo.estimate)}, with conventional clustered p={pval(placebo.p_value_cluster_t)}. This particular break does not detect a shift in volume-conditioned expense, whereas the richer joint quarter-interaction test does. The diagnostics answer different questions, so the placebo does not override the failed joint pretrend test. The earlier TTM placebo rejects at p=0.0275. Taken together, these checks limit interpretation to changing observed relationships rather than a clean response to policy announcements.')
table('Table 6\nPre-event diagnostics',['Outcome','Joint pretrend p','Placebo p','Event reference'],[['Quarterly log expense',pval(pp,4),pval(placebo.p_value_cluster_t,4),'2022Q2'],['TTM cost proxy',pval(pt,4),'0.0275','2022Q2'],['Log non-term balance',pval(pq,4),'0.7065','2022Q2']],'Joint tests cover 2021Q1-2022Q1. Placebos use the preperiod only with a 2021Q4 break. All p-values in this table are conventional bank-clustered diagnostics, not wild-bootstrap p-values. The expense event study retains its funding-volume control.')
figure(3,'Quarterly exposure interactions relative to 2022Q2. Left: primary log expense with funding-volume control. Right: log non-term balance. Bars are conventional 95% bank-clustered intervals. The reference is normalized to zero. Blue shading marks the hike quarters and beige shading marks early-2023 adjustment.')

# Replace the original results/robustness blocks as one documented scope change.
anchor=original[148]
for e in list(frag.element.body):
 if not e.tag.endswith('}sectPr'):anchor.addprevious(deepcopy(e))
for e in original[87:148]:
 if e.getparent() is not None:e.getparent().remove(e)
change(149,'The principal economic distinction is between the level value of cheap deposits and its durability when funding conditions change. Higher-CASA banks remain cheaper on the descriptive TTM comparison. After controlling for persistent levels, however, the primary expense model does not show a smaller hike-window increase, and the balance test remains inconclusive. This is an informative boundary on the funding-franchise interpretation: a low initial cost is observable, while reliable protection through the episode is not established in this sample. It should not be converted into a claim that CASA has no economic value.')
change(150,'Drechsler et al. (2026) connect franchise value with the possibility that depositors leave. Their central insight is that low-paid funding contributes value while its balances remain, and changes in rates can alter both the spread and incentives to withdraw. The Vietnamese evidence follows these two margins through accounting expense and non-term balances. It adds that a persistent cost-level ranking can coexist with uncertain subsequent resilience during a period of banking stress. Unlike the foundation paper, it does not estimate insured and uninsured deposit betas, a structural franchise value or a run probability. Differences in measurement and institutions therefore guide the comparison rather than a numerical equality between the two sets of coefficients.')
change(151,'Accounting scope is essential when translating that comparison. STB\'s six-month statements include customer and other-credit-institution deposit expense and permit a matching all-deposit denominator. Other banks retain shorter counterparty labels. Correct quarter reconstruction determines when an expense occurred, while scope verification determines which liabilities generated it; the two tasks are distinct. The quarterly primary outcome improves timing relative to TTM but, for nineteen banks, the notes do not establish whether expense includes interest on interbank deposits. Its advantage is a transparent non-overlapping accounting flow; the remaining counterparty ambiguity is kept explicit.')
change(152,'Composition and within-category repricing require separate evidence. The identity in Section 4 needs realized rates for non-term and other deposits together with compatible average-balance weights. Reported share changes alone cannot quantify their contribution to expense. Advertised rates would provide a different, posted-price outcome for specified tenors and currencies, rather than the missing realized category rates. A consistent historical posted-rate panel was not assembled for the twenty-bank sample, so it is not substituted into the decomposition. This distinction preserves a feasible future extension without treating regulatory ceilings or current rate listings as historical payments.')
change(153,'Coverage and selection also shape the interpretation. Agribank\'s unresolved baseline and event-quarter observations prevent its inclusion under the stated data rule, while the VAB exclusion follows the minimum-baseline requirement. Retaining or excluding the three observed state-majority banks does not address that wider coverage gap. The ownership and size interactions test observable differences among included banks, not all confidence-related reallocation after SCB. Comparable corporate-deposit shares, bank-level bond exposures and customer-flow data would strengthen the distinction between an adverse client-composition shock and a weak deposit franchise.')
change(154,'For bank assessment, the practical implication is to examine levels, changes and funding quantities together. A high CASA ratio can accompany cheap funding while masking exposure to client withdrawals or switches into term accounts. The results do not justify a universal ranking of bank resilience by initial CASA alone. Investors and risk analysts would need the concentration of transaction balances, the funding instruments replacing departures and the realized prices of those instruments to evaluate the durability of a franchise. Policymakers can improve that assessment through consistent expense-counterparty and deposit-category disclosure.')
change(155,'Three findings summarize the empirical contribution. Lower reported funding-cost levels persist at higher-CASA banks. The primary quarterly expense and non-term-balance tests do not establish the predicted hike-window protection. Finally, splitting the episode produces a more negative asset-burden point estimate in early-2023 adjustment, showing why a pooled accounting result can obscure timing. These are qualified descriptive findings, supported by explicit uncertainty and sensitivity checks. A stronger design would combine finer depositor composition with a source of variation that separates funding relationships from simultaneous confidence and macroeconomic shocks.')
change(157,f'This study asks whether CASA continues to matter when interest rates rise. In a twenty-bank panel, higher initial CASA accompanies lower descriptive funding-cost levels. The primary quarterly expense coefficient during 2022Q3-Q4 is {beta(H.estimate)} log points per 10 pp initial CASA, with wild p={pval(H.p_value_wild)}. The log non-term-balance coefficient is {beta(Q.estimate)}, with p={pval(Q.p_value_wild)}. The observed signs therefore do not establish the predicted cost or retention protection. Ownership and size controls and a sample excluding BID, CTG and VCB leave that central conclusion unchanged.')
change(158,'Separating the hike from early-2023 adjustment clarifies when the accounting associations occur. The secondary expense-to-assets point estimate is more negative in adjustment; the primary three-window expense tests do not reject at 5% after Holm adjustment. This supports reading the level advantage and its durability as distinct empirical claims, consistent with the franchise-versus-withdrawal tension in the foundation paper. Pre-event dynamics, concurrent banking stress and unresolved depositor composition constrain identification. Category-specific realized rates and compatible average balances remain necessary for composition-versus-repricing decomposition; those inputs are not supplied by the current panel.')
change(160,Paragraph(original[160],doc).text+' This is an individual submission. No other student supplied or jointly collected the data.')
change(190,'Notes: Agribank lacks a verified, comparable quarterly dataset meeting the baseline and event-window coverage requirements in the assembled sources. VAB has fewer than three valid 2020 CASA quarters. No missing baseline is imputed. BID, CTG and VCB form the state-majority sensitivity group; their exclusion leaves seventeen banks and 272 observations. BVB denotes BVBank, formerly Ban Viet, rather than BaoViet Bank.')
change(193,'The source register links the provider fields to workbook cells, units and hashes. Reported observations and calculated quarter-only flows are distinguishable, with reporting scope recorded where available and unresolved scope flagged. Source gaps and definition-sensitive categories remain visible. The Agribank collection has unresolved report positions in 2020Q1, 2020Q3, 2021Q1, 2021Q3, 2022Q1, 2022Q3, 2023Q1, 2023Q3 and 2024Q3; available documents have not supplied a verified panel meeting this study\'s comparability rule.')
change(194,'The public-source expense checks and the licensed quarterly panel serve different roles. The former provides selected statement-level comparisons; the latter supplies the complete observed NB151 series used in estimation. Cell-level audits preserve the distinction between reported quarterly values and flows reconstructed from adjacent cumulative statements. Reconciliation differences are assessed through the explicitly defined bank-year exclusions rather than overwritten to match annual totals.')
change(196,'NB124 and NB125 denote margin and special-purpose deposits. NB123 is total savings and is not added wholesale to the non-term numerator. The replication data retain those components separately. Table 3 reports ten matched STB half-year costs; the supplementary quarterly STB series is an all-deposit accounting approximation. Neither series supplies realized non-term and other-customer-deposit category rates.')
change(198,'The individual-submission dataset is data/VuDucHuy_Phase2_Main_Panel.csv, containing the 320 main bank-quarters. The frozen baseline and helper-period input is supplied separately for the exposure and lag calculations. Analyses are estimated in R. From the replication-package root, with the recorded packages installed, run: Rscript code/R/14_teacher_revision_analysis_20261215.R 9999 outputs/replay. The program writes to a new output directory and preserves earlier runs.')
change(199,'The package includes the executed program, the input panel, model objects, coefficient and bootstrap tables, event-study diagnostics, source-cell indexes and actual runtime logs. The result files distinguish conventional clustered inference from wild-bootstrap tests and record the sample for each model. The three-window primary expense model, the ownership/size checks, exclusions and annual CASA comparison are reproducible from the supplied input. Earlier pooled-window results are retained only as a historical comparator.')
change(201,'Appendix C. Supplementary diagnostics and annual CASA comparison')
delete(204)
change(203,'Figure 4. Secondary TTM event-study coefficients relative to 2022Q2 and descriptive expense-to-assets group means. Event-study bars are conventional 95% bank-clustered intervals. Expense/assets is annualized accounting burden. These supplementary outcomes are distinct from the primary quarterly expense model.')
# Replace Appendix C's old embedded image while retaining its paragraph location.
p=Paragraph(original[202],doc);p.clear();p.add_run().add_picture(str(OUT/'figures/Figure_4.png'),width=Cm(15.5))
extra=Document();p=extra.add_paragraph('Table A3\nAnnual CASA-exposure interactions relative to 2021');t=extra.add_table(rows=1,cols=4);t.style='Table Grid'
for c,x in zip(t.rows[0].cells,['Year','Beta (SE)','Cluster p','95% interval']):c.text=x
for r in annual.itertuples():
 for c,x in zip(t.add_row().cells,[r.term[-4:],f'{beta(r.estimate,3)} ({r.std_error:.3f})',pval(r.p_value_cluster_t),f'[{r.ci_low:.3f}, {r.ci_high:.3f}]']):c.text=x
extra.add_paragraph('Notes: This is a separate annual-interaction model with bank and quarter fixed effects, no phase interactions, 320 observations and twenty banks. P-values are conventional bank-clustered and unadjusted. The model describes annual convergence patterns; it does not eliminate regression to the mean.')
links=[]
for i in range(163,187):
    e=original[i]
    if not e.tag.endswith('}p'):continue
    p=Paragraph(e,doc);t=p.text
    urls=re.findall(r'https?://\S+',t)
    for url in urls:
        if len(url)>90 or 'cafef' in url:
            label=t.split('https://')[0].strip().rstrip('.')
            links.append((label,url))
            t=t.replace(url,'').strip()
    p.text=t
for e in list(extra.element.body):
    if not e.tag.endswith('}sectPr'):doc.element.body.insert(len(doc.element.body)-1,deepcopy(e))
doc.add_heading('Appendix D. Source locations and foundation comparison',level=1)
doc.add_paragraph('The financial statements cited in the references are issued by the named banks. Where a third-party archive hosts a copy, the host is a retrieval location rather than the report author. The following locations preserve the versions used for the accounting comparisons.')
for label,url in links:doc.add_paragraph(label+'. Retrieval location: '+url)
doc.add_paragraph('Drechsler et al. (2026), Deposit Franchise Runs: publisher record https://doi.org/10.1111/jofi.70034. The inspected full text is the author-hosted March 2026 journal-formatted proof at https://pages.stern.nyu.edu/~asavov/alexisavov/Alexi_Savov_files/DSSW.pdf. Its Table I, Panel B is on proof page 28; proof pagination differs from the published issue. The discussion compares the franchise-value and withdrawal mechanisms qualitatively rather than treating US insured/uninsured deposit betas as Vietnamese CASA coefficients.')
# Drop stale cached Word TOC rows; Word regenerates this field before delivery.
for i in range(14,34):delete(i)
toc=Paragraph(original[13],doc);toc.text='Contents';p=doc.add_paragraph();toc._p.addnext(p._p)
r=p.add_run();f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'TOC \\o "1-2" \\h \\z \\u');r._r.addnext(f)
settings=doc.settings.element;u=OxmlElement('w:updateFields');u.set(qn('w:val'),'true');settings.append(u)
for p in doc.paragraphs:
    if p.style.name=='Normal' and not p._p.xpath('.//a:blip'):
        normal(p)
doc.core_properties.title=TITLE;doc.core_properties.author='Vũ Đức Huy';doc.core_properties.subject='Individual submission; revised after Phase 2 feedback'
dest=OUT/(NAME+'.docx');doc.save(dest)

# Native LaTeX keeps the approved cover, font, margins and paragraph settings.
prev=ROOT/'outputs/handoff/20261210_v1/report_tex_v1'
oldtex=prev/(NAME+'.tex');preamble=oldtex.read_text(encoding='utf8').split(r'\begin{document}')[0]
shutil.copy2(prev/(NAME+' - Bìa.tex'),OUT/(NAME+' - Bìa.tex'));shutil.copy2(prev/'figures/ftu_logo.png',OUT/'figures/ftu_logo.png')
spec=importlib.util.spec_from_file_location('layout_helpers',ROOT/'code/97_build_fin1_latex_layout_20261210.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
body=[];records=[];active=False;inrefs=False;cap=None;pending=None;nf=0;nt=0
for child in doc.element.body:
    if child.tag.endswith('}p'):
        p=Paragraph(child,doc);text=p.text.strip()
        if text=='Abstract':active=True
        if not active:continue
        if child.xpath('.//a:blip'):
            nf+=1;pending=f'figures/Figure_{nf}.png'
        if not text:continue
        records.append({'kind':'paragraph','text':text,'style':p.style.name})
        if p.style.name=='Heading 1':
            if inrefs and text.startswith('Appendix '):body.append(r'\end{hangparas}\endgroup');inrefs=False
            body.extend([r'\chapter*{'+helper.tex(text)+'}',r'\addcontentsline{toc}{chapter}{'+helper.tex(text)+'}'])
            if text=='References':
                inrefs=True;body.extend([r'\begingroup\fontsize{11pt}{14.5pt}\selectfont\singlespacing',r'\setlength{\parskip}{3pt}\begin{hangparas}{1cm}{1}'])
            continue
        if p.style.name=='Heading 2':body.extend([r'\section*{'+helper.tex(text)+'}',r'\addcontentsline{toc}{section}{'+helper.tex(text)+'}']);continue
        if re.match(r'^Table (?:\d+|A\d+)[.\n]',text):cap=text;continue
        if re.match(r'^Figure \d+\.',text):
            assert pending,text;body.extend([r'\begin{figure}[H]\centering',r'\includegraphics[width=\linewidth,height=0.70\textheight,keepaspectratio]{'+pending+'}',r'\caption*{'+helper.prose(text)+'}',r'\end{figure}']);pending=None;continue
        body.extend([helper.prose(text)+r'\par',''])
    elif child.tag.endswith('}tbl') and active:
        assert cap
        t=Table(child,doc);cells=[[c.text for c in row.cells] for row in t.rows];n=len(cells[0]);nt+=1
        title=cap.replace('\n','. ',1);label=title.split('. ',1)[0]
        weights={3:[.24,.31,.45],4:[.29,.23,.20,.28],5:[.35,.18,.20,.13,.14],6:[.24,.12,.24,.12,.15,.13]}[n]
        if label=='Table 1':weights=[.34,.08,.15,.15,.14,.14]
        if label=='Table 5':weights=[.42,.23,.13,.11,.11]
        if label=='Table A2':weights=[.23,.35,.42]
        colspec=''.join(r'>{\raggedright\arraybackslash}p{'+f'{w:.4f}'+r'\dimexpr\linewidth-'+str(2*n)+r'\tabcolsep\relax}' for w in weights)
        header=' & '.join(helper.tex(c) for c in cells[0])+r' \\'
        needed=r'\Needspace{0.52\textheight}' if label in ['Table 1','Table 3','Table 4'] else (r'\Needspace{0.60\textheight}' if label=='Table A2' else r'\Needspace{6\baselineskip}')
        body.extend([r'\begingroup\small\singlespacing\setlength{\parindent}{0pt}',needed,r'\noindent '+helper.prose(title)+r'\par\nopagebreak',r'\begin{longtable}{'+colspec+'}',r'\toprule',header,r'\midrule\endfirsthead',r'\toprule',header,r'\midrule\endhead',r'\bottomrule\endfoot'])
        body.extend(' & '.join(helper.tex(c) for c in row)+r' \\' for row in cells[1:]);body.append(r'\end{longtable}\endgroup');records.append({'kind':'table','caption':title,'cells':cells});cap=None
assert nf==4 and nt==9 and not pending and not cap,(nf,nt,pending,cap)
frame=r'\AddToShipoutPictureBG*{\AtPageLowerLeft{\begingroup\setlength{\unitlength}{1mm}\begin{picture}(0,0)\put(10,10){\linethickness{0.75pt}\framebox(190,277){}}\end{picture}\endgroup}}'
text=preamble+'\n'+r'\begin{document}'+'\n'+frame+'\n'+r'\hypersetup{pageanchor=false}\input{'+NAME+' - Bìa.tex}'+ '\n'+r'\clearpage\hypersetup{pageanchor=true}{\singlespacing\tableofcontents}\clearpage'+'\n'+'\n'.join(body)+'\n'+r'\end{document}'
(OUT/(NAME+'.tex')).write_text(text,encoding='utf8')
(OUT/'source_content.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
words=0;allwords=0;main=True
for rec in records:
    if rec['kind']=='paragraph' and rec['text']=='References':main=False
    t=rec['text'] if rec['kind']=='paragraph' else ' '.join(c for row in rec['cells'] for c in row)
    allwords+=len(t.split())
    if main:words+=len(t.split())
meta={'document':str(dest.relative_to(ROOT)),'main_words_including_abstract_tables_disclosure':words,'full_words_excluding_cover_and_TOC':allwords,'figure_count':nf,'table_count':nt,'old_report_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'disclosure_unchanged':next(p.text for p in Document(SRC).paragraphs if p.text.startswith('AI-use disclosure:'))==next(p.text for p in doc.paragraphs if p.text.startswith('AI-use disclosure:')),'scatter_correlation':corr,'input_R_results':str(RUN.relative_to(ROOT))}
(OUT/'report_build.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(meta,ensure_ascii=False,indent=2))
