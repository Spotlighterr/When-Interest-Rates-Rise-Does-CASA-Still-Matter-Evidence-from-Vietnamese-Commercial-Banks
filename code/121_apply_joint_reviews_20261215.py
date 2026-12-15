"""Build the joint-review revised paper (v6) from frozen inputs and R15 results."""
from pathlib import Path
from copy import deepcopy
import argparse, hashlib, json, re, shutil, math, importlib.util
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from docx.shared import Cm, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument('--version', type=int, default=6)
args = ap.parse_args()
OUT = ROOT / f'outputs/revision/20261215_report_v{args.version}'
OUT.mkdir(parents=True, exist_ok=False)
(OUT / 'figures').mkdir()

RUN = ROOT / 'outputs/revision/20261215_analysis_v2'
key_meta = json.loads((RUN / 'key_results.json').read_text(encoding='utf8'))
assert key_meta['status'] == 'COMPLETED'
assert key_meta['bootstrap']['tests'] == 26

NAME = 'When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks'
TITLE = 'When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
SRC = ROOT / 'outputs/drafts/2026-12-07/Group2_Phase2_v32.docx'
doc = Document(SRC)
original = list(doc.element.body)

results = pd.read_csv(RUN / 'all_model_results_with_inference.csv')
primary = pd.read_csv(RUN / 'primary_three_window_results.csv')
pre = pd.read_csv(RUN / 'pretrend_tests.csv')
placebo_df = pd.read_csv(RUN / 'preperiod_placebo.csv')
annual = pd.read_csv(RUN / 'annual_CASA_mean_reversion_check.csv')
rob_all = pd.read_csv(RUN / 'robustness_all_windows.csv')
ctrl_int = pd.read_csv(RUN / 'robustness_control_interactions.csv')
events = pd.read_csv(RUN / 'event_study_coefficients.csv')

data = pd.read_csv(ROOT / 'data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv')
s = data[(data.eligible_main == True) & data.year.between(2021, 2024)].copy()
s['tq'] = 4 * s.year + s.quarter - 1
expos = s[['bank', 'pre_casa2020_pct']].drop_duplicates()
s['group'] = np.where(s.pre_casa2020_pct >= expos.pre_casa2020_pct.median(), 'Higher CASA', 'Lower CASA')
s['phase'] = np.select([s.tq < 8090, s.tq < 8092, s.tq < 8094], ['Reference', 'Hike', 'Adjust'], default='Later')


def row(model, term):
    z = results[(results.model == model) & (results.term == term)]
    assert len(z) == 1, (model, term)
    return z.iloc[0]


def pval(x, d=3):
    return '<0.001' if float(x) < 0.001 else f'{float(x):.{d}f}'


def p_eq(x, d=3):
    return 'p<0.001' if float(x) < 0.001 else f'p={float(x):.{d}f}'


def beta(x, d=4):
    return f'{float(x):+.{d}f}'


def pct(x):
    return 100 * math.expm1(float(x))


H = row('primary_NB151_three_windows', 'E_Hike')
A = row('primary_NB151_three_windows', 'E_Adjust')
L = row('primary_NB151_three_windows', 'E_Later')
Q = row('secondary_log_nonterm', 'E_Hike')
QA = row('secondary_log_nonterm', 'E_Adjust')
QL = row('secondary_log_nonterm', 'E_Later')
C = row('secondary_reported_casa_pct', 'E_Hike')
CA = row('secondary_reported_casa_pct', 'E_Adjust')
CON = row('primary_Hike_minus_Adjust', 'delta_HikeAdjust')

pl_exp = placebo_df[placebo_df.outcome == 'log_deposit_expense'].iloc[0]
pl_ttm = placebo_df[placebo_df.outcome == 'cof_ttm_pct'].iloc[0]
pl_nt = placebo_df[placebo_df.outcome == 'log_nonterm'].iloc[0]

ttm_ev = events[events.outcome == 'cof_ttm_pct'].set_index('period')


def normal(p):
    for r in p.runs:
        r.font.name = 'Times New Roman'
        r.font.size = Pt(12)
        r.bold = False
        r.italic = False


def change(i, text):
    p = Paragraph(original[i], doc)
    p.text = text
    if p.style.name == 'Normal':
        normal(p)


def delete(i):
    e = original[i]
    if e.getparent() is not None:
        e.getparent().remove(e)


# --- Abstract ---
abstract = (
    'This study examines whether initial CASA predicts funding-cost sensitivity and deposit retention at Vietnamese commercial banks during the 2022-2024 interest-rate cycle. '
    'A balanced panel covers 20 banks and 320 bank-quarter observations over 2021-2024, with exposure fixed at mean 2020 CASA. '
    'The primary specification relates quarterly deposit-interest expense to initial CASA, conditional on average deposit volumes and bank and quarter fixed effects, '
    'across separate windows for the late-2022 rate hikes (2022Q3-Q4), early-2023 adjustment (2023Q1-Q2) and later quarters (2023Q3-2024Q4). '
    f'Per ten percentage points of initial CASA, conditional expense changes by {beta(H.estimate)} log points (about {pct(H.estimate):.2f}%, wild-bootstrap p={pval(H.p_value_wild)}) during the hike window, '
    f'{beta(A.estimate)} during adjustment (p={pval(A.p_value_wild)}) and {beta(L.estimate)} later (p={pval(L.p_value_wild)}); '
    'all three point estimates are positive, yet none rejects at 5% after Holm adjustment. '
    f'Non-term balance retention is inconclusive ({beta(Q.estimate)}, p={pval(Q.p_value_wild)} in the hike window). '
    'Across size, state-ownership and sample-exclusion checks, CASA expense coefficients remain positive, while exploratory control interactions show smaller conditional expense increases at large and state-majority banks. '
    'Higher-CASA banks maintain lower descriptive funding-cost levels, but the panel offers no evidence of incremental cost protection. '
    'Differential pretrends, concurrent banking stress and missing category-level realized rates restrict inference to conditional associations.'
)
change(36, abstract)

# --- Section 1: Introduction ---
change(39,
    'Current-account and savings-account deposits, commonly grouped under CASA, are widely viewed as an inexpensive source of bank funding. '
    'Their appeal is sharpest when interest rates rise: a bank that holds steady transaction balances can fund lending without immediately matching market rates on competing term deposits. '
    'Yet a low funding-cost level does not guarantee smaller cost increases through a tightening cycle. '
    'Depositors can shift into term accounts, move funds across banks or draw down cash, while banks adjust both pricing and funding mix. '
    'Evaluating CASA resilience therefore requires examining funding costs and deposit quantities together.'
)
change(40,
    'This paper asks whether Vietnamese commercial banks with higher CASA before the 2022 tightening episode experienced smaller increases in funding costs and stronger retention of non-term customer deposits. '
    'Vietnam offers an informative setting because the late-2022 rate hikes coincided with exchange-rate pressure, the Saigon Commercial Bank (SCB) episode and corporate-bond stress (International Monetary Fund, 2024). '
    'Those concurrent shocks make funding stability economically important, while limiting econometric analysis to conditional cross-bank associations.'
)
change(41,
    'The foundation paper is Deposit Franchise Runs by Drechsler, Savov, Schnabl, and Wang (2026). '
    'Its central tension is that cheap deposits generate franchise value only so long as balances remain; rising rates widen potential spreads while also raising withdrawal incentives. '
    'This study applies that joint price-and-quantity perspective to Vietnamese bank accounts, using pre-tightening CASA to measure baseline exposure to low-paid funding and tracking subsequent expense and balance dynamics at the bank level.'
)
change(42,
    'The foundation paper shows that low-cost deposit value and deposit-withdrawal risk are tightly linked. '
    'However, it and the existing Vietnamese banking literature leave open how pre-tightening CASA relates jointly to funding-cost sensitivity and non-term deposit balances across Vietnamese banks during the 2022-2024 cycle. '
    'This study fills that gap by pairing a fixed 2020 CASA exposure with quarterly cost and quantity outcomes for 20 Vietnamese commercial banks over 2021-2024.'
)
delete(43)
change(44,
    'Quarterly deposit-interest expense, conditional on average customer and interbank deposits, serves as the primary cost outcome because it avoids the three-quarter overlap built into trailing twelve-month (TTM) averages. '
    'The TTM funding-cost proxy and expense relative to assets provide secondary accounting comparisons, while log non-term balances measure deposit retention. '
    'Section 3 details the counterparty-scope and deposit-classification limits of these series.'
)
change(45,
    'Three main findings emerge from the 320-observation panel. '
    'First, higher-CASA banks maintain lower descriptive funding-cost levels throughout 2021-2024. '
    f'Second, conditional on funding volume, all three primary expense-window point estimates are positive ({beta(H.estimate)} in the hike window, about {pct(H.estimate):.2f}%, wild p={pval(H.p_value_wild)}; '
    f'{beta(A.estimate)} in adjustment; {beta(L.estimate)} later), and every sensitivity check yields positive coefficients, offering no evidence of cost protection even though none of the primary tests rejects at 5% after Holm adjustment. '
    f'Third, non-term balance retention is inconclusive across windows ({beta(Q.estimate)}, wild p={pval(Q.p_value_wild)} in the hike window).'
)
change(46,
    'Sensitivity tests add baseline size and state-majority ownership interactions, exclude the three state-majority banks, drop reconciliation-flagged bank-years and test alternative baselines. '
    'Exploratory control interactions indicate smaller conditional expense growth at state-majority and larger banks during early 2023, while keeping the CASA coefficients positive. '
    'The paper therefore distinguishes a persistent cost-level advantage from unconfirmed shock resilience and documents the data needed for a full pricing decomposition.'
)

# --- Section 2: Literature review (tighten defensive phrasing, keep citations intact) ---
change(49,
    'Drechsler et al. (2026) model the interplay between deposit-franchise value and fragility, showing why valuable low-cost funding can still be exposed to withdrawals when rates move. '
    'The transferable insight for Vietnam is that a cheap deposit base must be evaluated jointly with balance stability. '
    'At the same time, reported CASA is not an insured-deposit share, and bank-quarter statements cannot track individual uninsured depositors, so bank-level Vietnamese associations are not a direct test of the foundation paper\'s structural model.'
)
change(50,
    'Drechsler, Savov, and Schnabl (2017) link deposit-market power to incomplete deposit-rate pass-through and outflows during monetary tightening, giving a clear reason to expect heterogeneous bank responses. '
    'In Vietnam, however, a high initial CASA ratio can reflect corporate cash management, payroll networks or business model alongside local deposit-market power. '
    'Baseline CASA is therefore treated as a predetermined exposure capturing these bundled funding characteristics.'
)
change(53,
    'Vietnamese studies examine adjacent dimensions of transmission and deposits. '
    'Ngo, Ariyoshi, and Tran (2021) document incomplete and delayed aggregate interest-rate pass-through in Vietnam, which motivates tracking bank responses beyond the initial rate-hike quarter. '
    'Adding a cross-sectional CASA dimension shows how individual banks adjust along the cycle, though lagged repricing and common macro shocks remain intertwined.'
)
change(54,
    'Le, Pham, Bui, and Nguyen (2023) study determinants of customer-deposit levels at Vietnamese commercial banks and construct average deposit rates from accounting ratios. '
    'Total customer deposits, however, do not separate transaction balances from term deposits, and an accounting ratio requires matching the counterparty scope of its numerator and denominator.'
)
change(56,
    'These strands yield two directional hypotheses. '
    'H1 predicts that banks with higher pre-tightening CASA experience a smaller increase in funding cost during the rate-increase window, implying a negative initial-CASA interaction in volume-conditioned quarterly deposit expense. '
    'H2 predicts a smaller decline, or stronger growth, in non-term customer-deposit balances, implying a positive interaction for log balances. '
    'The TTM cost indicator and expense-to-assets burden provide secondary comparisons on broader accounting measures.'
)
change(57,
    'Either hypothesis can fail even when a deposit franchise has real level value. '
    'Higher-CASA banks may hold a larger share of rate-sensitive corporate liquidity that migrates into term deposits when spreads widen. '
    'Moreover, aggregate deposit cost blends funding composition with within-category deposit rates. '
    'Separating those two channels requires realized category-specific rates and compatible average balances, which are unavailable in published Vietnamese bank statements; the decomposition is therefore retained as an explicit identification boundary.'
)

# --- Section 3: Data, sample and measurement ---
AGR = (
    'Agribank was excluded because a comparable quarterly panel could not be assembled from available sources: '
    'nine of the twenty 2020-2024 report positions remained unresolved, including 2022Q3 and two quarters of the 2020 baseline, '
    'leaving unverified deposit and expense series. Non-listing and full state ownership describe the bank but are not exclusion rules.'
)
change(59,
    'The dataset combines FiinPro-X corporate exports obtained by the author (FiinGroup, 2026) with an archive of public bank financial statements. '
    'The provider workbooks supply reported CASA ratios, non-term customer-deposit balances, quarterly deposit-interest expense, TTM funding-cost proxies and balance-sheet ratios, while published interim and annual reports support numerical and definitional checks. '
    'Raw collection spans 2019Q1-2024Q4; estimation covers 2021Q1-2024Q4, with 2020 forming the fixed pre-event baseline.'
)
change(60,
    AGR + ' Sample eligibility requires at least three valid 2020 CASA quarters and complete main outcomes over 2021-2024. '
    'VietABank has only one valid baseline quarter and is excluded under the same rule. '
    'The resulting balanced panel covers 20 commercial banks over 16 quarters (320 bank-quarters), with no imputed baseline values (Appendix A, Tables A1 and A2).'
)
change(62,
    'The target quantity concept is total non-term customer deposits, including non-term savings where disclosed. '
    'Because FiinPro field NB121 reflects bank-specific reporting lines (with known classification differences at ACB, HDB and EIB), it is labelled the reported non-term customer-deposit balance. '
    'A separately verified broader series for ABB serves as a source check.'
)
change(64,
    'The primary cost outcome is the natural logarithm of positive quarterly deposit-interest expense (FiinPro field NB151), with log endpoint-average customer plus interbank deposits controlling for deposit-base scale. '
    'Sacombank\'s financial statements confirm an all-deposit counterparty scope for this line, whereas the remaining 19 banks carry shorter labels that leave interbank inclusion unverified. '
    'The specification therefore tests conditional deposit-interest expense at a given observed funding volume, keeping the distinction from a verified customer-only deposit rate explicit (Table A2).'
)
change(65,
    'The secondary TTM funding-cost proxy (FiinPro indicator RT0287, in percentage points; FiinGroup, n.d.) covers a broader liability base whose underlying components are not independently reconstructed for every bank. '
    'Adjacent quarterly TTM values share three of four underlying quarters, smoothing changes and carrying earlier repricing forward. '
    'This overlap motivates prioritizing the non-overlapping quarterly expense flow while keeping RT0287 as a reported-cost comparator.'
)
change(67,
    'Each source extract logs the bank, period, report scope, title, locator, note, page, unit and transformation, keeping raw and normalized values separate. '
    'Consolidated and separate statements are never mixed, and corrections or exclusions remain visible in the source register (Appendix A, Table A2; Appendix B).'
)
change(68,
    'Sensitivity checks introduce frozen 2020 log mean total assets and a state-majority indicator for BID, CTG and VCB, each interacted with the three event windows to test whether scale or perceived state backing drives the CASA estimates. '
    'All 80 baseline asset observations are populated, though 34 come from public-aggregator extracts without stated consolidation scope; size controls are therefore kept as sensitivity specifications. '
    'A complete-case check adds lagged log assets, loan-to-deposit ratio and equity-to-assets (319 observations; LPB 2024Q3 lacks lagged gross loans). '
    'A separate subsample drops BID, CTG and VCB entirely (17 banks, 272 observations).'
)
change(70,
    'Positive quarterly NB151 expense is observed for all 320 bank-quarters, and four-quarter sums match annual totals within VND 2 million in 72 of 80 bank-years. '
    'Eight bank-years (ABB 2022, CTG 2021-2023, SHB 2021-2023 and VCB 2021; 32 quarterly rows) show reconciliation discrepancies and are excluded in an unbalanced sensitivity sample (288 observations). '
    'A balanced sensitivity restriction drops all four affected banks (16 banks, 256 observations). Table 1 summarizes the main panel variables.'
)
# Update Table 1 note (index 73 in original? Let's verify exact index of Table 1 note!)
# Let's check Table 1 note index safely by scanning original[70:76]
for idx_scan in range(70, 76):
    if original[idx_scan].tag.endswith('}p') and Paragraph(original[idx_scan], doc).text.startswith('Notes:'):
        change(idx_scan,
            'Notes: Panel outcomes and quarterly expense measures use 320 observations; baseline CASA moments use 20 distinct bank exposures. '
            'SD denotes sample standard deviation. Expense is a quarter-only flow; average deposits are endpoint means. '
            'Expense/assets equals 400 times quarterly expense divided by average total assets. VND million is divided by 1,000,000 for VND trillion.'
        )

# --- Section 4: Empirical methodology ---
change(75,
    'The primary model is: log Expense_it = alpha_i + lambda_t + beta_H(E_i * Hike_t) + beta_A(E_i * Adjust_t) + beta_L(E_i * Later_t) + gamma log Deposits_it + u_it. '
    'Here E_i is mean 2020 reported CASA in ten-percentage-point units, Deposits_it is endpoint-average customer plus interbank deposits, alpha_i denotes bank fixed effects and lambda_t denotes quarter fixed effects. '
    'The interaction coefficients measure exposure-related changes relative to the reference period. '
    'The same exposure and window indicators are applied to log non-term balances, CASA share, the TTM proxy and expense relative to assets, without the contemporaneous volume control.'
)
change(76,
    'The windows divide the panel into Reference (2021Q1-2022Q2, six quarters), Hike (2022Q3-Q4, two quarters), Adjust (2023Q1-Q2, two quarters) and Later (2023Q3-2024Q4, six quarters). '
    'Policy-rate increases in late September and October 2022 anchor the Hike window (Kim Loan, 2022; Huong Giang, 2022), while initial policy-rate reductions in March 2023 and refinancing-rate cuts across April-June 2023 motivate separating Adjust (State Bank of Viet Nam, 2023, Appendix 1, p. 62). '
    'Importantly, Adjust is a calendar label marking the turn in policy rates, not instantaneous deposit repricing: term deposits roll over with a lag, so delayed pass-through from the late-2022 hikes can peak in early 2023. '
    'The windows therefore structure the timeline comparison without isolating an exogenous policy shock.'
)
change(77,
    'One quarterly expense model anchors the cost-side test, the log non-term-balance model tests H2, and the remaining cost and share specifications are secondary. '
    'This hierarchy was specified post-review rather than preregistered before the data were first examined, and it prevents selective emphasis when accounting normalizations diverge. '
    'All three primary-window estimates are reported with Holm-adjusted wild-bootstrap p-values across that three-test family; p-values for secondary outcomes, control interactions and alternative samples are unadjusted and exploratory.'
)
change(78,
    'Conventional 95% confidence intervals use bank-clustered standard errors with t(G-1) critical values, where G is the number of banks (20 in main models). '
    'Null-imposed wild-cluster bootstrap tests use Webb six-point weights, 9,999 draws and fixed seed 20261215 for each two-sided test, supplementing conventional inference under small cluster counts.'
)
change(79,
    'To test whether exposure-related expense changes differ between Hike and Adjust, a reparameterized regression estimates the direct linear contrast beta_H - beta_A and tests it via the same 9,999-draw Webb wild bootstrap. '
    'Because each short window spans only two quarters, wide confidence intervals are expected.'
)
change(80,
    'Event-study regressions replace the three phase dummies with quarter-specific interactions relative to 2022Q2 (retaining the deposit-volume control for quarterly expense). '
    'A conventional bank-clustered joint Wald test evaluates the five pre-event quarters (2021Q1-2022Q1), complemented by preperiod placebo regressions on 2021Q1-2022Q2 with an artificial break at 2021Q4 for all three event-study outcomes.'
)
change(81,
    'Baseline log size and state-majority ownership enter via interactions with Hike, Adjust and Later, since bank fixed effects absorb time-invariant levels. '
    'Separate size, state-ownership, joint-control and 17-bank (excluding BID, CTG, VCB) specifications assess how observable scale and state backing relate to funding costs, though they cannot directly capture bank-specific SCB inflows or corporate-bond exposures.'
)
change(82,
    'Because extreme initial CASA ratios can mean-revert, a separate annual-interaction model regresses reported CASA on 2020 exposure interacted with 2022, 2023 and 2024 (reference 2021) without the phase indicators, avoiding collinearity. '
    'This documents annual convergence descriptively without eliminating regression to the mean; the log-balance model and 2021-exposure check provide complementary safeguards.'
)
change(83,
    'Concurrent shocks, including the SCB episode, corporate-bond stress and confidence-driven deposit shifts, lie outside these controls, and high-CASA banks also differ in scale and client mix. '
    'Because contemporaneous deposit volume may respond to the same shocks, conditioning on it defines a volume-held-constant estimand. '
    'All regression coefficients should therefore be read as conditional cross-bank associations, not causal treatment effects.'
)
change(84,
    'Under H1, greater initial CASA predicts a negative Hike-window cost interaction; under H2, it predicts a positive log-balance interaction. '
    'Because bank fixed effects absorb baseline levels, maintaining a lower cost level and experiencing a smaller cost increase are distinct empirical questions.'
)
change(86,
    'The secondary expense-to-assets burden equals 400 times quarterly expense divided by endpoint-average assets (an annualized percentage). '
    'Because this ratio depends on asset growth and non-deposit leverage, while TTM smooths across four quarters and NB151 conditions on deposit volume, the three cost measures need not share a common sign. '
    'Each is interpreted strictly according to its numerator, denominator and timing.'
)

# --- Figures ---
plt.rcParams.update({
    'font.family': 'DejaVu Serif', 'font.size': 9,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.labelsize': 9, 'legend.fontsize': 8
})
colors = {'Higher CASA': '#174978', 'Lower CASA': '#B67A22'}

# Figure 1
fig, axs = plt.subplots(2, 2, figsize=(10, 6.2), layout='constrained')
for ax, var, label in zip(
    axs.flat,
    ['log_deposit_expense', 'cof_ttm_pct', 'reported_nonterm_deposits_mn', 'reported_casa_pct'],
    ['Log quarterly expense', 'TTM cost proxy (%)', 'Log reported non-term balance', 'Reported CASA (%)']
):
    for group, color in colors.items():
        z = s[s.group == group].copy()
        if var == 'reported_nonterm_deposits_mn':
            z[var] = np.log(z[var])
        g = z.groupby('tq')[var].mean()
        ax.plot(g.index, g.values, color=color, label=group, lw=1.8)
    for x in [8089.5, 8091.5, 8093.5]:
        ax.axvline(x, color='#999999', ls=':', lw=0.8)
    ax.set_title(label)
    ax.set_xticks([8084, 8088, 8092, 8096, 8099], ['2021Q1', '2022Q1', '2023Q1', '2024Q1', '2024Q4'], rotation=25)
    ax.legend(frameon=False)
fig.savefig(OUT / 'figures/Figure_1.png', dpi=190)
plt.close(fig)

# Figure 2 with verified manual offsets eliminating VIB/MBB and all other label overlaps
wide = s.pivot(index='bank', columns='tq', values=['cof_ttm_pct', 'reported_nonterm_deposits_mn'])
dx = wide['cof_ttm_pct'][8091] - wide['cof_ttm_pct'][8087]
dy = 100 * np.log(wide['reported_nonterm_deposits_mn'][8091] / wide['reported_nonterm_deposits_mn'][8087])
corr = float(dx.corr(dy))
fig, ax = plt.subplots(figsize=(8.8, 5.2), layout='constrained')
ax.scatter(dx, dy, color='#174978', s=28, zorder=3)
# Manual (dx_pts, dy_pts, ha, va) for every bank to guarantee clean separation
offsets = {
    'VPB': (5, 3, 'left', 'bottom'),
    'LPB': (5, 3, 'left', 'bottom'),
    'HDB': (5, 3, 'left', 'bottom'),
    'OCB': (5, 3, 'left', 'bottom'),
    'TPB': (-5, -3, 'right', 'top'),
    'MSB': (5, 3, 'left', 'bottom'),
    'SHB': (5, 3, 'left', 'bottom'),
    'SSB': (5, -2, 'left', 'center'),
    'NAB': (5, 3, 'left', 'bottom'),
    'VIB': (-6, 5, 'right', 'bottom'),
    'BVB': (5, 4, 'left', 'bottom'),
    'MBB': (-6, -8, 'right', 'top'),
    'BID': (-6, 4, 'right', 'bottom'),
    'EIB': (6, 2, 'left', 'bottom'),
    'ACB': (6, -5, 'left', 'top'),
    'CTG': (5, 3, 'left', 'bottom'),
    'STB': (5, -5, 'left', 'top'),
    'VCB': (5, 3, 'left', 'bottom'),
    'TCB': (5, 3, 'left', 'bottom'),
    'ABB': (5, 3, 'left', 'bottom'),
}
for bank in dx.index:
    ox, oy, ha, va = offsets[bank]
    arrow = dict(arrowstyle='-', color='#888888', lw=0.5) if bank in ('VIB', 'MBB') else None
    ax.annotate(
        bank, (dx[bank], dy[bank]), xytext=(ox, oy),
        textcoords='offset points', fontsize=7.5, ha=ha, va=va,
        arrowprops=arrow, zorder=4
    )
ax.axhline(0, color='#888888', lw=0.6)
ax.axvline(0, color='#888888', lw=0.6)
ax.set_xlim(dx.min() - 0.12, dx.max() + 0.16)
ax.set_ylim(dy.min() - 4.0, dy.max() + 4.5)
ax.set_xlabel('TTM cost-proxy change (pp), 2021Q4-2022Q4')
ax.set_ylabel('Non-term balance log change x 100, 2021Q4-2022Q4')
fig.savefig(OUT / 'figures/Figure_2.png', dpi=190)
plt.close(fig)

# Figure 3 & Figure 4
def eventplot(ax, outcome, title):
    z = events[events.outcome == outcome].sort_values('tq')
    ax.axhline(0, color='#777777', lw=0.8)
    ax.axvspan(8089.5, 8091.5, color='#E8EFF6')
    ax.axvspan(8091.5, 8093.5, color='#FFF0DC')
    ax.errorbar(z.tq, z.estimate, yerr=[z.estimate - z.ci_low, z.ci_high - z.estimate],
                fmt='o', ms=3, color='#174978', ecolor='#8BA5BC', elinewidth=0.9, capsize=2)
    ax.plot([8089], [0], marker='s', ms=4, color='#777777')
    ax.set_xticks([8084, 8088, 8092, 8096, 8099], ['2021Q1', '2022Q1', '2023Q1', '2024Q1', '2024Q4'], rotation=25)
    ax.set_title(title)


fig, axs = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
eventplot(axs[0], 'log_deposit_expense', 'Quarterly log expense; volume controlled')
eventplot(axs[1], 'log_nonterm', 'Log non-term balance')
fig.savefig(OUT / 'figures/Figure_3.png', dpi=190)
plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
eventplot(axs[0], 'cof_ttm_pct', 'Secondary TTM funding cost')
for group, color in colors.items():
    z = s[s.group == group].groupby('tq')['deposit_expense_assets_burden_pct'].mean()
    axs[1].plot(z.index, z.values, label=group, color=color)
axs[1].set_title('Expense / average assets (% annualized)')
axs[1].set_xticks([8084, 8088, 8092, 8096, 8099], ['2021Q1', '2022Q1', '2023Q1', '2024Q1', '2024Q4'], rotation=25)
axs[1].legend(frameon=False)
fig.savefig(OUT / 'figures/Figure_4.png', dpi=190)
plt.close(fig)

# --- Sections 5 & 6 fragment ---
frag = Document()


def para(t, style=None):
    p = frag.add_paragraph(t, style=style)
    if not style:
        normal(p)
    return p


def heading(t, level=1):
    return para(t, 'Heading ' + str(level))


def table(caption, headers, rows, note):
    para(caption)
    t = frag.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    for c, x in zip(t.rows[0].cells, headers):
        c.text = str(x)
    for rowvalues in rows:
        for c, x in zip(t.add_row().cells, rowvalues):
            c.text = str(x)
    for rowx in t.rows:
        for c in rowx.cells:
            for p in c.paragraphs:
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(10.5)
                    r.bold = False
                    r.italic = False
    para('Notes: ' + note)
    return t


def figure(n, caption):
    frag.add_picture(str(OUT / f'figures/Figure_{n}.png'), width=Cm(15.5))
    para('Figure ' + str(n) + '. ' + caption)


heading('5. Empirical results')
para(
    'The empirical analysis addresses three questions. First, do higher-CASA banks maintain lower funding-cost levels? '
    'Second, does higher initial CASA predict a smaller conditional expense increase (H1) or stronger non-term deposit retention (H2) when rates rise? '
    'Third, how sensitive are the estimates to the event window, bank characteristics and accounting measure? '
    'Table 2 presents the primary expense model and the non-term-balance model before turning to descriptive trends and secondary outcomes.'
)

rows = []
for model, label in [('primary_NB151_three_windows', 'Log expense'), ('secondary_log_nonterm', 'Log non-term balance')]:
    for term, window in [('E_Hike', 'Hike'), ('E_Adjust', 'Adjust'), ('E_Later', 'Later')]:
        r = row(model, term)
        holm = primary.set_index('term').loc[term, 'p_holm_wild'] if model.startswith('primary') else None
        rows.append([label, window, f'{beta(r.estimate, 3)} ({r.std_error:.3f})', pval(r.p_value_wild), pval(holm) if holm is not None else '-', int(r.n)])
table(
    'Table 2\nPrimary quarterly expense and non-term-balance estimates',
    ['Outcome', 'Window', 'Beta (SE)', 'Wild p', 'Holm p', 'N'],
    rows,
    'Exposure is per 10 pp mean 2020 CASA. All models include bank and quarter fixed effects and 20 bank clusters. Only log expense controls for log average customer plus interbank deposits. Holm p-values adjust the three primary expense-window tests; non-term p-values are raw. Standard errors are bank-clustered.'
)

heading('5.1. Descriptive patterns: levels and changes', 2)
figure(1, 'Equally weighted quarterly means for ten higher- and ten lower-baseline-CASA banks (split at median 2020 CASA). Dotted lines mark the reference, hike, adjustment and later windows. Expense and balance panels plot means of logs.')
means = s.groupby(['group', 'phase'])['cof_ttm_pct'].mean()
para(
    f'Figure 1 shows lower mean TTM funding costs for the higher-CASA group in every window. '
    f'Reference-window means are {means["Higher CASA", "Reference"]:.3f}% versus {means["Lower CASA", "Reference"]:.3f}%; '
    f'hike-window means are {means["Higher CASA", "Hike"]:.3f}% versus {means["Lower CASA", "Hike"]:.3f}%. '
    'This persistent level gap reflects low-paid transaction balances. '
    'In the fixed-effects regressions, bank fixed effects absorb these baseline differences so that interaction terms isolate changes relative to the reference period.'
)
para(
    'The quantity panels separate deposit shares from deposit amounts. '
    'A bank can grow nominal non-term balances while its CASA ratio falls if term deposits expand faster. '
    'Moreover, bank-level aggregates cannot reveal whether funds leaving non-term accounts move into the same bank\'s term deposits or exit the bank altogether.'
)
para(
    'Similarly, raw log quarterly expense combines unit funding costs with deposit-base growth. '
    'An expanding bank can record higher total expense while enjoying favorable rates, whereas a shrinking bank can record lower total expense at higher unit rates. '
    'Conditioning on average deposit volume in the primary regression separates expense changes from funding-base expansion.'
)

heading('5.2. Quarterly funding expense and H1', 2)
para(
    f'In the primary expense model (Table 2), the Hike-window coefficient is {beta(H.estimate)} log points per 10 pp of initial CASA (clustered SE = {H.std_error:.4f}, about {pct(H.estimate):.2f}%). '
    f'Its conventional 95% confidence interval spans [{H.ci_low:.4f}, {H.ci_high:.4f}] and its wild-bootstrap p-value is {pval(H.p_value_wild)}. '
    'To illustrate magnitude, the 31.9 pp baseline CASA gap between TCB (36.19%) and NAB (4.25%) corresponds to roughly 3.2 exposure units, though the wide interval covers both a small decline and a moderate increase. '
    'The Hike estimate therefore offers no support for H1\'s negative cost-protection prediction.'
)
para(
    f'The Adjust-window estimate rises to {beta(A.estimate)} ({A.std_error:.4f}, about {pct(A.estimate):.2f}%, raw wild p={pval(A.p_value_wild)}), '
    f'and the Later-window estimate is {beta(L.estimate)} ({L.std_error:.4f}, about {pct(L.estimate):.2f}%, raw wild p={pval(L.p_value_wild)}). '
    f'Across the three primary windows, Holm-adjusted bootstrap p-values are {pval(primary.set_index("term").loc["E_Hike", "p_holm_wild"])}, '
    f'{pval(primary.set_index("term").loc["E_Adjust", "p_holm_wild"])} and {pval(primary.set_index("term").loc["E_Later", "p_holm_wild"])}; none rejects at 5%. '
    'Because Adjust captures delayed repricing of term deposits following the late-2022 hikes, the larger point estimate in early 2023 is consistent with lagged pass-through, though family-wise inference remains above 5%.'
)
para(
    f'The direct Hike-minus-Adjust contrast is {beta(CON.estimate)} log points (SE = {CON.std_error:.4f}, conventional p={pval(CON.p_value_cluster_t)}, wild p={pval(CON.p_value_wild)}, 95% CI [{CON.ci_low:.4f}, {CON.ci_high:.4f}]). '
    'While the point estimate is larger during Adjust than Hike, the bootstrap contrast does not confirm a statistically distinct jump between the two two-quarter windows.'
)
para(
    'Consistently positive expense point estimates across all three windows can reflect term-deposit repricing, replacement of departing cheap funds or growth in higher-cost funding outside customer demand accounts. '
    'Because contemporaneous deposit volume may respond to the same stress, the estimates describe conditional expense changes at a given deposit scale.'
)

heading('5.3. Non-term balances and H2', 2)
para(
    f'For log non-term balances (Table 2), the Hike-window coefficient is {beta(Q.estimate)} (about {pct(Q.estimate):.2f}%, wild p={pval(Q.p_value_wild)}), '
    f'with a 95% interval [{Q.ci_low:.4f}, {Q.ci_high:.4f}] spanning both outflows and inflows. '
    f'The Adjust coefficient is {beta(QA.estimate)} (p={pval(QA.p_value_wild)}) and the Later coefficient is {beta(QL.estimate)} (p={pval(QL.p_value_wild)}). '
    'Although the Hike and Adjust point signs align with H2, wide confidence intervals leave deposit retention inconclusive across all three windows.'
)
para(
    'Non-term balances reflect countervailing forces beyond baseline CASA: payroll and payment flows, corporate liquidity needs and perceived institutional safety. '
    'During late-2022 stress, confidence-driven inflows can lift balances at large banks while concentrated corporate deposits can exit rapidly elsewhere. '
    'Bank-level totals combine these channels and admit both stronger and weaker depositor retention within the estimation uncertainty.'
)

heading('5.4. CASA shares, convergence and the cost-quantity comparison', 2)
para(
    f'In the secondary CASA-share model (Table 4), the exposure interaction is {beta(C.estimate, 3)} pp in Hike (raw wild p={pval(C.p_value_wild)}) and {beta(CA.estimate, 3)} pp in Adjust (p={pval(CA.p_value_wild)}). '
    'The sharper share decline in early 2023 aligns with the positive Adjust expense point estimate and suggests a compositional shift toward term funding, though a ratio drop can reflect faster growth in total deposits as well as non-term outflows.'
)
para(
    'The separate annual-interaction model tests broader convergence relative to 2021, yielding '
    + ', '.join(f'{r.term[-4:]}: {beta(r.estimate, 3)} pp (p={pval(r.p_value_cluster_t)})' for r in annual.itertuples())
    + ' (Appendix C, Table A3). The negative 2023 coefficient shows annual-frequency convergence without isolating a rate-hike effect from regression to the mean.'
)
para(
    f'Figure 2 plots observed 2021Q4-2022Q4 changes in the TTM cost proxy against log non-term balance growth across the 20 banks (Pearson r = {corr:.4f}). '
    'The near-zero cross-sectional correlation shows no simple linear trade-off between reported cost increases and non-term balance retention ending in the hike window.'
)
figure(2, 'Observed changes from 2021Q4 to 2022Q4 across twenty banks. Horizontal axis: TTM funding-cost proxy change (pp). Vertical axis: log non-term balance change multiplied by 100.')

heading('5.5. A matched-scope six-month accounting illustration', 2)
for i in range(113, 120):
    frag.element.body.insert(len(frag.element.body) - 1, deepcopy(original[i]))

heading('5.6. Secondary cost measures and the timing of the pooled result', 2)
tt = row('secondary_cof_ttm_pct', 'E_Hike')
bh = row('secondary_expense_assets_burden', 'E_Hike')
ba = row('secondary_expense_assets_burden', 'E_Adjust')
para(
    f'Table 4 reports the secondary outcomes under the three-window specification. '
    f'For the TTM funding-cost proxy, the Hike coefficient is {beta(tt.estimate)} pp (raw wild p={pval(tt.p_value_wild)}). '
    f'However, the TTM event study in Figure 4 (Appendix C) shows that relative to 2022Q2, the 2022Q3 ({beta(ttm_ev.loc["2022Q3", "estimate"], 3)}, p={pval(ttm_ev.loc["2022Q3", "p_value_cluster_t"])}) '
    f'and 2022Q4 ({beta(ttm_ev.loc["2022Q4", "estimate"], 3)}, p={pval(ttm_ev.loc["2022Q4", "p_value_cluster_t"])}) estimates are near zero, whereas 2021Q1-2021Q4 sit between -0.095 and -0.186 pp. '
    'The positive TTM Hike estimate therefore primarily reflects earlier preperiod differences relative to the six-quarter reference average, combined with three-quarter TTM smoothing, not a clean new hike-window jump.'
)
para(
    f'For the annualized expense-to-assets burden (Table 4; Figure 4, right panel), the Hike coefficient is {beta(bh.estimate)} pp (raw wild p={pval(bh.p_value_wild)}) '
    f'and the Adjust coefficient is {beta(ba.estimate)} pp (raw wild p={pval(ba.p_value_wild)}). '
    'Because this measure scales deposit expense by total assets, its sign depends on asset growth and non-deposit leverage as well as deposit pricing. '
    'Consistent with the preselected outcome hierarchy, this unadjusted secondary comparison is retained to illustrate sensitivity to accounting normalization, not elevated above the primary volume-conditioned expense result.'
)
rows = []
for model, label in [('secondary_cof_ttm_pct', 'TTM cost (pp)'), ('secondary_expense_assets_burden', 'Expense/assets (pp)'), ('secondary_reported_casa_pct', 'CASA share (pp)')]:
    for term, window in [('E_Hike', 'Hike'), ('E_Adjust', 'Adjust'), ('E_Later', 'Later')]:
        r = row(model, term)
        rows.append([label, window, f'{beta(r.estimate, 3)} ({r.std_error:.3f})', pval(r.p_value_wild), int(r.n)])
table(
    'Table 4\nSecondary outcomes under the three-window specification',
    ['Outcome', 'Window', 'Beta (SE)', 'Wild p', 'N'],
    rows,
    'All models include bank and quarter fixed effects and 20 bank clusters. Wild p-values are raw (9,999 Webb draws) and unadjusted across secondary outcomes. Expense/assets is annualized accounting burden; TTM is an overlapping broad funding-cost proxy.'
)

# --- Section 6: Robustness checks and pre-event diagnostics ---
heading('6. Robustness checks and pre-event diagnostics')
para(
    'Table 5 reports all three window coefficients for the primary expense model across eight sensitivity specifications covering baseline size, state-majority ownership, sample exclusions, alternative 2021 exposure and lagged balance-sheet controls. '
    'Every single CASA coefficient across all specifications and all three windows is positive (ranging from +0.039 to +0.128), and every Hike-window wild-bootstrap p-value remains above 5%.'
)

rs_h = row('robust_frozen_size', 'E_Hike'); rs_a = row('robust_frozen_size', 'E_Adjust')
ro_h = row('robust_state_majority', 'E_Hike'); ro_a = row('robust_state_majority', 'E_Adjust')
rb_h = row('robust_size_and_state', 'E_Hike'); rb_a = row('robust_size_and_state', 'E_Adjust')
rp_h = row('robust_exclude_state3', 'E_Hike'); rp_a = row('robust_exclude_state3', 'E_Adjust')
st_h = row('robust_state_majority', 'state_Hike'); st_a = row('robust_state_majority', 'state_Adjust'); st_l = row('robust_state_majority', 'state_Later')
sz_a = row('robust_frozen_size', 'size_Adjust'); sz_l = row('robust_frozen_size', 'size_Later')

para(
    f'Adding frozen 2020 size interactions yields a Hike CASA coefficient of {beta(rs_h.estimate)} (wild p={pval(rs_h.p_value_wild)}), '
    f'adding state-majority interactions gives {beta(ro_h.estimate)} (wild p={pval(ro_h.p_value_wild)}), '
    f'and including both gives {beta(rb_h.estimate)} (wild p={pval(rb_h.p_value_wild)}). '
    f'Notably, once size or state ownership is controlled, the CASA Adjust and Later coefficients become larger ({beta(ro_a.estimate, 3)} to {beta(rs_a.estimate, 3)} in Adjust). '
    f'Appendix C (Table A4) reports the exploratory control interactions: in the state-majority model, state_Hike ({beta(st_h.estimate, 3)}, conventional {p_eq(st_h.p_value_cluster_t)}), '
    f'state_Adjust ({beta(st_a.estimate, 3)}, {p_eq(st_a.p_value_cluster_t)}) and state_Later ({beta(st_l.estimate, 3)}, {p_eq(st_l.p_value_cluster_t)}) are all negative, '
    f'and in the size model size_Adjust ({beta(sz_a.estimate, 3)}, {p_eq(sz_a.p_value_cluster_t)}) and size_Later ({beta(sz_l.estimate, 3)}, {p_eq(sz_l.p_value_cluster_t)}) are likewise negative. '
    'These exploratory conventional tests (not wild-bootstrapped) involve only three state-majority banks (BID, CTG, VCB) and do not identify SCB-specific flight-to-safety, '
    'but they indicate that larger and state-backed banks experienced smaller conditional expense increases during 2023.'
)

para(
    f'Excluding BID, CTG and VCB leaves 17 banks and 272 observations, giving a Hike coefficient of {beta(rp_h.estimate)} (wild p={pval(rp_h.p_value_wild)}) and an Adjust coefficient of {beta(rp_a.estimate)}. '
    'Thus, the absence of CASA cost protection is not driven solely by the three state-majority banks, though this restriction cannot substitute for Agribank or capture unmeasured differences in depositor mix.'
)

rr = row('robust_exclude_eight_bankyears', 'E_Hike')
rrb_h = row('robust_balanced_exclude_flagged_banks', 'E_Hike')
rrb_a = row('robust_balanced_exclude_flagged_banks', 'E_Adjust')
rrb_l = row('robust_balanced_exclude_flagged_banks', 'E_Later')
alt = row('robust_exposure2021', 'A_Hike')
lag = row('robust_lagged_controls', 'E_Hike')

para(
    f'Excluding the eight reconciliation-flagged bank-years (32 observations; unbalanced N=288) gives a Hike estimate of {beta(rr.estimate)} (wild p={pval(rr.p_value_wild)}). '
    f'Dropping all four affected banks yields a balanced 16-bank panel (N=256) with Hike {beta(rrb_h.estimate)} (conventional p={pval(rrb_h.p_value_cluster_t)}, wild p={pval(rrb_h.p_value_wild)}), '
    f'Adjust {beta(rrb_a.estimate)} (wild p={pval(rrb_a.p_value_wild)}) and Later {beta(rrb_l.estimate)} (wild p={pval(rrb_l.p_value_wild)}). '
    'Accounting for 16 clusters via Webb bootstrap moves the balanced Hike p-value above 5%, reinforcing caution against over-interpreting conventional small-sample p-values. '
    f'Using 2021 exposure gives Hike {beta(alt.estimate)} (wild p={pval(alt.p_value_wild)}), and adding lagged balance-sheet controls (N=319; LPB 2024Q3 lacks lagged gross loans) gives {beta(lag.estimate)} (wild p={pval(lag.p_value_wild)}).'
)

labels = [
    ('primary_NB151_three_windows', 'Primary'),
    ('robust_frozen_size', '2020 size x windows'),
    ('robust_state_majority', 'State-majority x windows'),
    ('robust_size_and_state', 'Size and ownership x windows'),
    ('robust_exclude_state3', 'Exclude BID, CTG, VCB'),
    ('robust_exclude_eight_bankyears', 'Exclude 8 bank-years'),
    ('robust_balanced_exclude_flagged_banks', 'Balanced: exclude 4 flagged banks'),
    ('robust_exposure2021', '2021 CASA exposure'),
    ('robust_lagged_controls', 'Lagged balance-sheet controls'),
]
rows5 = []
for model, label in labels:
    pref = 'A_' if model == 'robust_exposure2021' else 'E_'
    rh = row(model, pref + 'Hike')
    ra = row(model, pref + 'Adjust')
    rl = row(model, pref + 'Later')
    rows5.append([
        label,
        f'{beta(rh.estimate, 3)} ({rh.std_error:.3f})',
        pval(rh.p_value_wild),
        f'{beta(ra.estimate, 3)} ({ra.std_error:.3f})',
        f'{beta(rl.estimate, 3)} ({rl.std_error:.3f})',
        f'{int(rh.n)} ({int(rh.banks)})',
    ])
table(
    'Table 5\nPrimary quarterly expense sensitivity across all three windows',
    ['Specification', 'Hike beta (SE)', 'Hike wild p', 'Adjust beta (SE)', 'Later beta (SE)', 'N (G)'],
    rows5,
    f'Outcome is log quarterly deposit expense with log average deposits control and bank/quarter fixed effects. Standard errors are bank-clustered. Hike wild p uses 9,999 Webb draws (raw, unadjusted). For the balanced 16-bank restriction, Webb wild p-values are {pval(rrb_h.p_value_wild)} (Hike), {pval(rrb_a.p_value_wild)} (Adjust) and {pval(rrb_l.p_value_wild)} (Later); other Adjust/Later cells show conventional SEs only (exploratory). Lagged controls have N=319 due to missing lag_ldr at LPB 2024Q3. Control interaction coefficients appear in Table A4.'
)

pp = float(pre[pre.outcome == 'log_deposit_expense'].p_value.iloc[0])
pt = float(pre[pre.outcome == 'cof_ttm_pct'].p_value.iloc[0])
pq = float(pre[pre.outcome == 'log_nonterm'].p_value.iloc[0])
para(
    f'Table 6 and Figure 3 evaluate pre-event dynamics relative to 2022Q2. '
    f'Joint Wald tests across 2021Q1-2022Q1 reject flat pretrends for both primary quarterly expense (p={pval(pp, 4)}) and the TTM cost proxy (p={pval(pt, 4)}), '
    f'while log non-term balances do not reject (p={pval(pq, 4)}). '
    f'Preperiod placebo regressions on 2021Q1-2022Q2 (N=120) with a 2021Q4 break yield p={pval(pl_exp.p_value_cluster_t, 4)} for quarterly expense (beta={beta(pl_exp.estimate)}), '
    f'p={pval(pl_ttm.p_value_cluster_t, 4)} for TTM cost (beta={beta(pl_ttm.estimate)}) and p={pval(pl_nt.p_value_cluster_t, 4)} for log non-term balances (beta={beta(pl_nt.estimate)}). '
    'Because the richer joint pretrend tests reject for both cost outcomes, post-2022Q2 estimates cannot be interpreted as clean causal responses to policy announcements.'
)
table(
    'Table 6\nPre-event diagnostics',
    ['Outcome', 'Joint pretrend p', 'Placebo p', 'Event reference'],
    [
        ['Quarterly log expense', pval(pp, 4), pval(pl_exp.p_value_cluster_t, 4), '2022Q2'],
        ['TTM cost proxy', pval(pt, 4), pval(pl_ttm.p_value_cluster_t, 4), '2022Q2'],
        ['Log non-term balance', pval(pq, 4), pval(pl_nt.p_value_cluster_t, 4), '2022Q2'],
    ],
    'Joint Wald tests cover 2021Q1-2022Q1 (df=5,19). Placebos use 2021Q1-2022Q2 (N=120, 20 banks) with an artificial 2021Q4 break. All p-values are conventional bank-clustered diagnostics, not wild-bootstrap p-values. Quarterly log expense retains the deposit-volume control.'
)
figure(3, 'Quarterly exposure interactions relative to 2022Q2. Left: primary log expense with funding-volume control. Right: log non-term balance. Bars show conventional 95% bank-clustered intervals. Blue shading marks Hike (2022Q3-Q4) and beige shading marks Adjust (2023Q1-Q2).')

# Insert Sections 5-6 fragment and remove old Sections 5-6
anchor = original[148]
for e in list(frag.element.body):
    if not e.tag.endswith('}sectPr'):
        anchor.addprevious(deepcopy(e))
for e in original[87:148]:
    if e.getparent() is not None:
        e.getparent().remove(e)

# --- Section 7: Discussion, accounting limits and implications ---
change(149,
    'The central empirical distinction is between the level advantage of cheap deposits and its durability under stress. '
    'Higher-CASA banks retain lower descriptive funding-cost levels throughout 2021-2024. '
    'Once bank fixed effects absorb persistent levels, however, every conditional expense estimate across all three windows and all sensitivity models is positive, while non-term balance retention remains inconclusive. '
    'High initial CASA thus signals cheaper baseline funding without guaranteeing smaller incremental cost increases during a tightening and stress episode.'
)
change(150,
    'This pattern connects directly to the franchise-versus-withdrawal tension in Drechsler et al. (2026). '
    'Low-paid deposits create value while balances stay put, but higher rates heighten incentives to migrate into term products or competing banks. '
    'Vietnamese bank-level associations can diverge from US deposit-beta predictions for three structural reasons: reported CASA is not equivalent to insured retail deposit-market power; '
    'high-CASA Vietnamese banks often rely heavily on corporate transaction balances that reprice or migrate quickly when liquidity tightens; and late-2022 banking stress shifted depositor attention toward perceived institutional safety, as reflected in the negative exploratory state-majority and size interactions.'
)
change(151,
    'Accounting scope shapes how far these bank-level estimates can be pushed. '
    'Sacombank\'s reviewed and audited notes verify a customer-plus-interbank scope and permit an exact all-deposit denominator (Table 3), whereas the other 19 banks retain shorter counterparty labels. '
    'Using quarterly NB151 flows resolves the four-quarter overlap of TTM proxies, while keeping counterparty ambiguity explicit.'
)
change(152,
    'Separating deposit-mix shifts from within-category repricing requires realized category-specific rates and matching average-balance weights (Section 4). '
    'Although the negative CASA-share interaction in early 2023 (-2.263 pp, Table 4) points toward compositional migration into term deposits, share changes alone cannot quantify the exact cost contribution. '
    'Historical posted deposit rates were not assembled across all 20 banks and would in any case measure advertised schedules, not realized interest paid.'
)
change(153,
    'Sample coverage and confounding also bound interpretation. '
    'Agribank\'s unresolved quarterly positions and VietABank\'s incomplete 2020 baseline exclude both banks under a uniform data rule, and excluding BID, CTG and VCB cannot restore system-wide coverage. '
    'Moreover, size and state-ownership interactions capture only observable dimensions of confidence; corporate-deposit concentration, bond-market exposure and customer-level flows remain unmeasured.'
)
change(154,
    'For bank analysts and risk managers in Vietnam, the practical lesson is to evaluate cost levels, incremental cost sensitivity and deposit quantities jointly. '
    'A headline CASA ratio can mask concentration in rate-sensitive corporate accounts or vulnerability to term-deposit migration. '
    'Consistent disclosure of deposit-interest expense by counterparty and of non-term savings classifications would materially improve external monitoring of bank funding resilience.'
)
change(155,
    'Three findings summarize the empirical evidence. '
    'First, higher-CASA banks preserve persistently lower descriptive funding-cost levels. '
    'Second, conditional quarterly deposit-expense estimates are positive across all three windows and all sensitivity checks, providing no evidence of cost protection (with primary Holm-adjusted p-values above 5%). '
    'Third, non-term balance retention is statistically inconclusive across the cycle, while exploratory controls show smaller conditional expense increases at state-majority and larger banks during early 2023.'
)

# --- Section 8: Conclusion (strengthened per rubric) ---
change(157,
    'This study asks whether CASA continues to matter for Vietnamese commercial banks when interest rates rise. '
    'Across a balanced 20-bank quarterly panel (2021-2024), higher pre-tightening CASA is associated with persistently lower descriptive funding-cost levels, confirming its baseline funding value. '
    f'Conditional on deposit volume and bank and quarter fixed effects, however, initial CASA does not predict smaller expense increases: point estimates are positive in the Hike ({beta(H.estimate)}, wild p={pval(H.p_value_wild)}), '
    f'Adjust ({beta(A.estimate)}, p={pval(A.p_value_wild)}) and Later ({beta(L.estimate)}, p={pval(L.p_value_wild)}) windows, none rejects at 5% after Holm adjustment, and every sensitivity check remains positive. '
    f'Non-term deposit retention is similarly inconclusive (Hike {beta(Q.estimate)}, p={pval(Q.p_value_wild)}). '
    'Controlling for baseline size and state-majority ownership reveals smaller conditional expense increases at larger and state-backed banks during 2023 while leaving CASA cost-protection unsupported.'
)
change(158,
    'Returning to Drechsler et al. (2026), these results illustrate the tension between deposit-franchise value and balance-mix fragility in an emerging-market stress episode: low baseline funding costs can coexist with unconfirmed incremental resilience when corporate cash shifts and institutional-safety concerns operate alongside rate hikes. '
    'The study fills a documented gap by linking fixed pre-tightening CASA jointly to non-overlapping quarterly expense and non-term balances in Vietnam, while leaving two key gaps open: causal identification under concurrent stress and exact composition-versus-repricing decomposition. '
    'For Vietnamese banks, investors and regulators, headline CASA should be read alongside deposit concentration, term migration and counterparty-consistent cost disclosures. '
    'Future research with realized category-specific deposit rates, depositor-type breakdowns and exogenous variation in funding exposure can separate franchise durability from crisis-era reallocation.'
)

# --- Individual contribution and AI-use disclosure (PRESERVE EXACTLY as v5) ---
change(160, Paragraph(original[160], doc).text + ' This is an individual submission. No other student supplied or jointly collected the data.')
# original[161] is untouched (exact AI-use disclosure from v32/v5: only Codex).

# --- References cleanup ---
links = []
for i in range(163, 187):
    e = original[i]
    if not e.tag.endswith('}p'):
        continue
    p = Paragraph(e, doc)
    t = p.text
    t = t.replace('Licensed data supplied by the researcher;', 'Licensed data obtained by the author;')
    urls = re.findall(r'https?://\S+', t)
    for url in urls:
        if len(url) > 90 or 'cafef' in url:
            label = t.split('https://')[0].strip().rstrip('.')
            links.append((label, url))
            t = t.replace(url, '').strip()
    p.text = t

# --- Appendices A, B, C ---
change(190,
    'Notes: Agribank lacks a verified, comparable quarterly dataset meeting the baseline and event-window coverage rules in the assembled sources. '
    'VAB has fewer than three valid 2020 CASA quarters. No missing baseline is imputed. '
    'BID, CTG and VCB form the state-majority sensitivity group; excluding them leaves 17 banks and 272 observations. BVB denotes BVBank (formerly Ban Viet), not BaoViet Bank.'
)
# Clean 'quarantined' in Table A2 (original[192])
tbl_a2 = Table(original[192], doc)
for r_a2 in tbl_a2.rows:
    for c_a2 in r_a2.cells:
        if 'quarantined' in c_a2.text:
            c_a2.text = c_a2.text.replace('quarantined', 'excluded')

change(193,
    'Table A2 summarizes the measurement and source boundaries. The source register links provider fields to workbook cells, units and hashes, separating directly reported quarterly figures from derived quarter-only flows. '
    'The Agribank collection has unresolved report positions in 2020Q1, 2020Q3, 2021Q1, 2021Q3, 2022Q1, 2022Q3, 2023Q1, 2023Q3 and 2024Q3, preventing inclusion under the comparability rule.'
)
change(194,
    'Public financial-statement extracts provide independent statement-level checks, while the licensed quarterly panel supplies the complete NB151 series used in estimation. '
    'Reconciliation discrepancies between four-quarter sums and annual totals are tested through the explicit bank-year and four-bank exclusions instead of overwriting reported values.'
)
change(196,
    'NB124 and NB125 denote margin and special-purpose deposits; NB123 is total savings and is not added wholesale to the non-term numerator. '
    'Table 3 reports ten matched Sacombank half-year costs, and the supplementary quarterly Sacombank series provides an all-deposit accounting approximation; neither supplies realized demand- and term-deposit category rates.'
)
change(198,
    'All econometric analyses are estimated in R using code/R/15_casa_analysis_20261215.R. '
    'The script reads the frozen 480-row input panel data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv (which includes the 2020 baseline and helper quarters needed for exposure and lag construction) '
    'and writes the 320-row estimation panel data/VuDucHuy_Phase2_Main_Panel.csv as an output alongside all regression, bootstrap and diagnostic tables. '
    'From the replication-package root, with the recorded R packages installed, run: Rscript code/R/15_casa_analysis_20261215.R 9999 outputs/replay.'
)
change(199,
    'The replication package contains the executed R script, the frozen 480-row input, the generated 320-row main panel, derived analysis fields, model objects, coefficient and 26-test wild-bootstrap tables, all three preperiod placebos, event-study diagnostics, source-cell indexes and runtime logs. '
    'Result files explicitly distinguish conventional bank-clustered tests from Webb wild-bootstrap tests. Earlier pooled-window results are archived separately in the replication materials.'
)
change(200,
    'The baseline cell audit contains 1,600 cells: 20 banks * 20 quarters (2020-2024) * four original provider fields. '
    'The quarterly raw-cell intake contains 6,600 cells: 20 banks * 30 period columns (2019-2024, four quarters plus a full-year column per year) * eleven fields, including baseline, helper and annual comparator periods. '
    'The main estimation panel consists of 20 banks * 16 quarters = 320 observations, with workbook hashes, sheet names, cell addresses and units preserved for every intake row.'
)
change(201, 'Appendix C. Supplementary diagnostics, annual CASA comparison and control interactions')
delete(204)
change(203,
    'Figure 4. Secondary TTM event-study coefficients relative to 2022Q2 (left) and descriptive annualized expense-to-assets group means (right). '
    'Event-study bars are conventional 95% bank-clustered intervals. These supplementary outcomes are distinct from the primary quarterly expense model.'
)
p = Paragraph(original[202], doc)
p.clear()
p.add_run().add_picture(str(OUT / 'figures/Figure_4.png'), width=Cm(15.5))

# Add Table A3 and Table A4 in Appendix C
extra = Document()
extra.add_paragraph('Figure 4 displays the secondary TTM event study discussed in Section 5.6 alongside descriptive expense-to-assets group means. Table A3 reports the separate annual CASA-convergence model, and Table A4 reports the exploratory size and state-majority control interactions discussed in Section 6.')

extra.add_paragraph('Table A3\nAnnual CASA-exposure interactions relative to 2021')
t3 = extra.add_table(rows=1, cols=4)
t3.style = 'Table Grid'
for c, x in zip(t3.rows[0].cells, ['Year', 'Beta (SE)', 'Cluster p', '95% interval']):
    c.text = x
for r in annual.itertuples():
    for c, x in zip(t3.add_row().cells, [r.term[-4:], f'{beta(r.estimate, 3)} ({r.std_error:.3f})', pval(r.p_value_cluster_t), f'[{r.ci_low:.3f}, {r.ci_high:.3f}]']):
        c.text = x
extra.add_paragraph('Notes: Separate annual-interaction model with bank and quarter fixed effects, no phase interactions, 320 observations and 20 banks. P-values are conventional bank-clustered and unadjusted. Describes annual convergence without eliminating regression to the mean.')

extra.add_paragraph('Table A4\nExploratory baseline-size and state-majority window interactions')
t4 = extra.add_table(rows=1, cols=5)
t4.style = 'Table Grid'
for c, x in zip(t4.rows[0].cells, ['Specification', 'Interaction', 'Beta (SE)', 'Cluster p', '95% interval']):
    c.text = x
model_names = {
    'robust_frozen_size': '2020 size x windows',
    'robust_state_majority': 'State-majority x windows',
    'robust_size_and_state': 'Size and ownership x windows',
}
for r in ctrl_int.itertuples():
    for c, x in zip(t4.add_row().cells, [
        model_names[r.model], r.term,
        f'{beta(r.estimate, 3)} ({r.std_error:.3f})',
        pval(r.p_value_cluster_t),
        f'[{r.ci_low:.3f}, {r.ci_high:.3f}]'
    ]):
        c.text = x
extra.add_paragraph('Notes: All three specifications have N=320 and G=20 banks with bank and quarter fixed effects and log average deposits control. P-values are conventional bank-clustered t tests only (no wild bootstrap run; exploratory). State-majority denotes BID, CTG and VCB (three banks); estimates do not identify SCB-specific flight-to-safety.')

for e in list(extra.element.body):
    if not e.tag.endswith('}sectPr'):
        doc.element.body.insert(len(doc.element.body) - 1, deepcopy(e))

# --- Appendix D ---
doc.add_heading('Appendix D. Source locations and foundation comparison', level=1)
doc.add_paragraph('Financial statements cited in the references are issued by the named banks. Where a third-party archive hosts a copy, the host is a retrieval location, not the report author. The links below record the exact versions inspected.')
for label, url in links:
    doc.add_paragraph(label + '. Retrieval location: ' + url)
doc.add_paragraph('Drechsler et al. (2026), Deposit Franchise Runs: publisher record https://doi.org/10.1111/jofi.70034. The inspected full text is the author-hosted March 2026 journal-formatted proof at https://pages.stern.nyu.edu/~asavov/alexisavov/Alexi_Savov_files/DSSW.pdf. Its Table I, Panel B is on proof page 28; proof pagination differs from the published issue. The discussion compares the franchise-value and withdrawal mechanisms qualitatively rather than equating US insured/uninsured deposit betas with Vietnamese CASA coefficients.')

# --- Rebuild TOC field ---
for i in range(14, 34):
    delete(i)
toc = Paragraph(original[13], doc)
toc.text = 'Contents'
p = doc.add_paragraph()
toc._p.addnext(p._p)
r = p.add_run()
f = OxmlElement('w:fldSimple')
f.set(qn('w:instr'), 'TOC \\o "1-2" \\h \\z \\u')
r._r.addnext(f)
settings = doc.settings.element
u = OxmlElement('w:updateFields')
u.set(qn('w:val'), 'true')
settings.append(u)

# --- Uniform formatting pass: zero bold/italic in body paragraphs and ALL table cells ---
for p in doc.paragraphs:
    if p.style.name == 'Normal' and not p._p.xpath('.//a:blip'):
        normal(p)
    elif re.match(r'^Table (?:\d+|A\d+)\b', p.text.strip()):
        for r in p.runs:
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.bold = False
            r.italic = False

for tbl in doc.tables:
    tbl.style = 'Table Grid'
    for rowx in tbl.rows:
        for cell in rowx.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.name = 'Times New Roman'
                    r.font.size = Pt(10.5)
                    r.bold = False
                    r.italic = False

doc.core_properties.title = TITLE
doc.core_properties.author = 'Vũ Đức Huy'
doc.core_properties.subject = 'Individual submission; Phase 2 empirical research report'
dest = OUT / (NAME + '.docx')
doc.save(dest)

# --- Native LaTeX (Fin-1 layout, cover border, consistent page numbering) ---
prev = ROOT / 'outputs/handoff/20261210_v1/report_tex_v1'
oldtex = prev / (NAME + '.tex')
preamble = oldtex.read_text(encoding='utf8').split(r'\begin{document}')[0]
shutil.copy2(prev / (NAME + ' - Bìa.tex'), OUT / (NAME + ' - Bìa.tex'))
shutil.copy2(prev / 'figures/ftu_logo.png', OUT / 'figures/ftu_logo.png')

spec = importlib.util.spec_from_file_location('layout_helpers', ROOT / 'code/97_build_fin1_latex_layout_20261210.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)

body = []
records = []
active = False
inrefs = False
cap = None
pending = None
nf = 0
nt = 0

for child in doc.element.body:
    if child.tag.endswith('}p'):
        p = Paragraph(child, doc)
        text = p.text.strip()
        if text == 'Abstract':
            active = True
        if not active:
            continue
        if child.xpath('.//a:blip'):
            nf += 1
            pending = f'figures/Figure_{nf}.png'
        if not text:
            continue
        records.append({'kind': 'paragraph', 'text': text, 'style': p.style.name})
        if p.style.name == 'Heading 1':
            if inrefs and text.startswith('Appendix '):
                body.append(r'\end{hangparas}\endgroup')
                inrefs = False
            body.extend([r'\chapter*{' + helper.tex(text) + '}', r'\addcontentsline{toc}{chapter}{' + helper.tex(text) + '}'])
            if text == 'References':
                inrefs = True
                body.extend([
                    r'\begingroup\fontsize{11pt}{14.5pt}\selectfont\singlespacing',
                    r'\setlength{\parskip}{3pt}\begin{hangparas}{1cm}{1}'
                ])
            continue
        if p.style.name == 'Heading 2':
            body.extend([r'\section*{' + helper.tex(text) + '}', r'\addcontentsline{toc}{section}{' + helper.tex(text) + '}'])
            continue
        if re.match(r'^Table (?:\d+|A\d+)[.\n]', text):
            cap = text
            continue
        if re.match(r'^Figure \d+\.', text):
            assert pending, text
            body.extend([
                r'\begin{figure}[H]\centering',
                r'\includegraphics[width=\linewidth,height=0.70\textheight,keepaspectratio]{' + pending + '}',
                r'\caption*{' + helper.prose(text) + '}',
                r'\end{figure}'
            ])
            pending = None
            continue
        body.extend([helper.prose(text) + r'\par', ''])
    elif child.tag.endswith('}tbl') and active:
        assert cap
        t = Table(child, doc)
        cells = [[c.text for c in rowx.cells] for rowx in t.rows]
        n = len(cells[0])
        nt += 1
        title = cap.replace('\n', '. ', 1)
        label = title.split('. ', 1)[0]
        weights = {3: [.24, .31, .45], 4: [.29, .23, .20, .28], 5: [.35, .18, .20, .13, .14], 6: [.24, .12, .24, .12, .15, .13]}[n]
        if label == 'Table 1':
            weights = [.34, .08, .15, .15, .14, .14]
        elif label == 'Table 5':
            weights = [.25, .17, .10, .17, .17, .14]
        elif label == 'Table A2':
            weights = [.23, .35, .42]
        elif label == 'Table A4':
            weights = [.27, .17, .20, .12, .24]
        colspec = ''.join(r'>{\raggedright\arraybackslash}p{' + f'{w:.4f}' + r'\dimexpr\linewidth-' + str(2 * n) + r'\tabcolsep\relax}' for w in weights)
        header = ' & '.join(helper.tex(c) for c in cells[0]) + r' \\'
        needed = r'\Needspace{0.52\textheight}' if label in ['Table 1', 'Table 3', 'Table 4', 'Table 5'] else (
            r'\Needspace{0.60\textheight}' if label in ['Table A2', 'Table A4'] else r'\Needspace{6\baselineskip}'
        )
        size_cmd = r'\footnotesize' if label in ['Table 5', 'Table A4'] else r'\small'
        body.extend([
            r'\begingroup' + size_cmd + r'\singlespacing\setlength{\parindent}{0pt}',
            needed,
            r'\noindent ' + helper.prose(title) + r'\par\nopagebreak',
            r'\begin{longtable}{' + colspec + '}',
            r'\toprule', header, r'\midrule\endfirsthead',
            r'\toprule', header, r'\midrule\endhead',
            r'\bottomrule\endfoot'
        ])
        body.extend(' & '.join(helper.tex(c) for c in rowx) + r' \\' for rowx in cells[1:])
        body.append(r'\end{longtable}\endgroup')
        records.append({'kind': 'table', 'caption': title, 'cells': cells})
        cap = None

assert nf == 4 and nt == 10 and not pending and not cap, (nf, nt, pending, cap)
frame = r'\AddToShipoutPictureBG*{\AtPageLowerLeft{\begingroup\setlength{\unitlength}{1mm}\begin{picture}(0,0)\put(10,10){\linethickness{0.75pt}\framebox(190,277){}}\end{picture}\endgroup}}'
# Align physical page numbering with Word: cover = page 1 (unnumbered), TOC = page 2, Abstract = page 3.
text = (
    preamble + '\n' + r'\begin{document}' + '\n' + frame + '\n'
    + r'\hypersetup{pageanchor=false}\input{' + NAME + ' - Bìa.tex}' + '\n'
    + r'\clearpage\setcounter{page}{2}\hypersetup{pageanchor=true}{\singlespacing\tableofcontents}\clearpage' + '\n'
    + '\n'.join(body) + '\n' + r'\end{document}'
)
(OUT / (NAME + '.tex')).write_text(text, encoding='utf8')
(OUT / 'source_content.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf8')

words = 0
allwords = 0
main_flag = True
for rec in records:
    if rec['kind'] == 'paragraph' and rec['text'] == 'References':
        main_flag = False
    t = rec['text'] if rec['kind'] == 'paragraph' else ' '.join(c for rowx in rec['cells'] for c in rowx)
    allwords += len(t.split())
    if main_flag:
        words += len(t.split())

meta = {
    'document': str(dest.relative_to(ROOT)),
    'main_words_including_abstract_tables_disclosure': words,
    'main_plus_cover_words': words + 55,
    'full_words_excluding_cover_and_TOC': allwords,
    'figure_count': nf,
    'table_count': nt,
    'old_report_sha256': hashlib.sha256(SRC.read_bytes()).hexdigest(),
    'disclosure_unchanged': (
        next(p.text for p in Document(SRC).paragraphs if p.text.startswith('AI-use disclosure:'))
        == next(p.text for p in doc.paragraphs if p.text.startswith('AI-use disclosure:'))
    ),
    'scatter_correlation': corr,
    'input_R_results': str(RUN.relative_to(ROOT)),
}
(OUT / 'report_build.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps(meta, ensure_ascii=False, indent=2))
