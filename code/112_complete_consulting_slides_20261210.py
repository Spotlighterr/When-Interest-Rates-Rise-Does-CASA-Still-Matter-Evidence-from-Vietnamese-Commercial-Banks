"""Populate unchanged native consulting layouts; retain all original non-logo design."""
from pathlib import Path
from copy import deepcopy
import argparse,hashlib,io,json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Pt
from lxml import etree

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
ap=argparse.ArgumentParser();ap.add_argument('--version',type=int,default=1);v=ap.parse_args().version
DEST=OUT/f'presentation_consulting_v{v}.pptx';assert not DEST.exists()
SOURCE=OUT/'Consulting_1on1_template_original.pptx'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
original_hash=sha(SOURCE);prs=Presentation(SOURCE);oldids=list(prs.slides._sldIdLst)
notes=json.loads((OUT/'presentation_content.json').read_text(encoding='utf8'))
ASSETS=OUT/f'consulting_charts_v{v}';ASSETS.mkdir(exist_ok=False)
LOGOS={'594a4d8feedf28303e46d33bb218b9499f50fe2e441cd9c6284deb075adadd4a','7f12de2bf858dfe8434f2860de1c7509633f1b2328b391f3f63981e9f2257f2a','bc94c11c8ef4a6c2877695087e3aebec073ba65b517661b84ccc0e184ef00859','f8d0da88052b680651e8cce75fd04d327c515630f67702f8f2bbe45df8a6b5a2'}
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

def walk(shapes):
    for s in shapes:
        yield s
        if s.shape_type==6:yield from walk(s.shapes)

def clean(owner):
    for s in list(walk(owner.shapes)):
        bad=s.shape_type==7
        try:bad=bad or hashlib.sha256(s.image.blob).hexdigest() in LOGOS
        except (AttributeError,ValueError):pass
        if bad:
            ids=s._element.xpath('.//a:blip/@r:embed')
            s._element.getparent().remove(s._element)
            for rid in ids:
                if not owner._element.xpath(f'.//*[@r:embed="{rid}"]'):owner.part.drop_rel(rid)
    for e in list(owner._element.xpath('.//p:tags')):e.getparent().remove(e)

def clone(src):
    s=prs.slides.add_slide(src.slide_layout)
    tag='{http://schemas.openxmlformats.org/presentationml/2006/main}cSld'
    el=deepcopy(src._element.find(tag));s._element.replace(s._element.find(tag),el);s.__dict__.pop('shapes',None)
    for node in el.iter():
        for key,rid in list(node.attrib.items()):
            if key.startswith(R):
                rel=src.part.rels[rid]
                if rel.reltype.endswith('/image'):
                    newrid=s.part.relate_to(rel.target_part,rel.reltype);node.set(key,newrid)
    clean(s)
    return s

def design(shape):
    return (shape.left,shape.top,shape.width,shape.height,tuple(etree.tostring(x).decode() for x in shape._element if etree.QName(x).localname in ('spPr','style','grpSpPr')))

def replace(sh,txt,size=None):
    """Keep native paragraph and run formatting, including original heading/body colors."""
    tf=sh.text_frame;ps=list(tf.paragraphs)
    runs=[r for p in ps for r in p.runs]
    first=deepcopy(runs[0]._r.rPr) if runs and runs[0]._r.rPr is not None else None
    plain=next((deepcopy(r._r.rPr) for r in reversed(runs) if r.font.bold is not True and r._r.rPr is not None),first)
    pp=[deepcopy(p._p.pPr) for p in ps]
    tf.clear()
    lines=txt.split('\n')
    for i,line in enumerate(lines):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        proto=pp[min(i,len(pp)-1)]
        if proto is not None:
            if p._p.pPr is not None:p._p.remove(p._p.pPr)
            p._p.insert(0,deepcopy(proto))
        parts=line.split('|',1)
        for j,t in enumerate(parts):
            separator=' | ' if sh.shape_id==5 else ' '
            r=p.add_run();r.text=t.strip()+(separator if len(parts)>1 and j==0 else '')
            style=first if j==0 and i==0 else plain
            if style is not None:r._r.insert(0,deepcopy(style))
            if size:r.font.size=Pt(size)

plt.rcParams.update({'font.family':'Calibri','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#093578','xtick.color':'#555555','ytick.color':'#555555','text.color':'#093578','axes.edgecolor':'#BBBBBB','figure.facecolor':'none','axes.facecolor':'none','savefig.transparent':True})
DAT=ROOT/'outputs/submission/20261207T212648Z'
trends=pd.read_csv(DAT/'group_quarter_trends.csv')
event=pd.read_csv(DAT/'event_study_coefficients.csv');ev=event[event.outcome=='cof_ttm_pct'].copy()
fig,ax=plt.subplots(figsize=(7.1,1.6),layout='constrained')
for label,color,short in [('Higher baseline CASA','#0051BA','Higher CASA'),('Lower baseline CASA','#CF9700','Lower CASA')]:
    df=trends[trends.casa_group==label];ax.plot(df.tq,df.cof_ttm_pct,label=short,color=color,lw=1.9)
ax.axvspan(8090,8093,color='#E6EDF7',zorder=0);ax.set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4']);ax.set_ylabel('TTM cost (%)');ax.tick_params(labelsize=10);ax.legend(loc='upper left',ncol=2,fontsize=10,frameon=False);fig.savefig(ASSETS/'cost_levels.png',dpi=220);plt.close(fig)
fig,ax=plt.subplots(figsize=(7.1,1.6),layout='constrained')
ax.axhline(0,color='#777777',lw=.8);ax.axvspan(8090,8093,color='#E6EDF7',zorder=0)
ax.errorbar(ev.tq,ev.estimate,yerr=[ev.estimate-ev.ci_low,ev.ci_high-ev.estimate],fmt='o',ms=3,color='#0051BA',ecolor='#7FADD7',elinewidth=1,capsize=2)
ax.set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4']);ax.set_ylabel('Cost beta (pp)');ax.tick_params(labelsize=10);fig.savefig(ASSETS/'cost_pretrends.png',dpi=220);plt.close(fig)

# All containers below come from original slide 15 (three rows, navy sidebar)
# or 17 (four teal columns). Only text and scientific chart content are replaced.
three={
2:('Main answer | Lower cost levels do not establish stronger protection',[
    'Observed levels. | Higher-CASA banks have lower average funding costs in the descriptive data.',
    'Main tests. | Neither a smaller cost increase nor stronger non-term balance retention is statistically established.',
    'Interpretation. | Results depend on measurement. Pretrends and concurrent shocks prevent causal conclusions.']),
3:('Literature | Cheap deposit relationships motivate two separate tests',[
    'Deposit franchises. | Drechsler and co-authors explain the value and risks of low-cost deposit relationships.',
    'Two margins. | The price paid on deposits and the quantity retained can adjust differently when market rates rise.',
    'Vietnam contribution. | Compare observable funding costs and non-term balances; do not claim a structural franchise-value estimate.']),
8:('Model | Compare changes per +10 percentage points of initial CASA',[
    'Specification. | Y_it = alpha_i + lambda_t\n+ beta_1(E_i * Episode_t)\n+ beta_2(E_i * Later_t) + u_it',
    'Fixed effects. | E_i is mean 2020 CASA divided by 10. Bank and quarter effects absorb persistent levels and common shocks.',
    'Inference. | Twenty bank clusters; null-imposed wild-cluster bootstrap with Webb weights and 9,999 draws. Associations, not causal effects.']),
9:('Descriptive evidence | Higher-CASA banks retain a lower cost level',[
    '',
    'Reference means. | 3.318% for higher-CASA banks versus 4.763% for lower-CASA banks; ten banks in each group.',
    'Episode increases. | +0.344 pp versus +0.236 pp. A lower level does not imply a smaller increase.']),
10:('Main results | The estimates do not establish either protective relationship',[
    'H1: TTM funding cost. | +0.0881 percentage points per +10 pp initial CASA; wild p = 0.318. Expected sign: negative.',
    'H2: non-term balance. | +0.0250 log points, about +2.53%; wild p = 0.424. Expected sign: positive.',
    'Conclusion. | H1 has the opposite sign; H2 has the predicted sign. Both estimates are imprecise; neither establishes protection.']),
11:('CASA share | A falling ratio does not prove a deposit outflow',[
    'Secondary result. | Episode interaction: -1.364 percentage points; wild p = 0.057. Treat this result as exploratory.',
    'Ratio mechanics. | CASA share = non-term deposits / total customer deposits. The denominator can grow faster than the numerator.',
    'Retention test. | Use the absolute non-term balance outcome. The share does not identify composition versus repricing.']),
12:('Quarterly extension | Results change with the accounting measure',[
    'Log expense. | +0.0660, wild p = 0.082, conditional on average customer plus interbank deposits; N = 320.',
    'Expense / average assets. | -0.1075 annualized percentage points; wild p = 0.048. This measures accounting burden.',
    'Reconciliation exclusions. | After omitting eight bank-years: -0.0779 pp, wild p = 0.123; N = 288.']),
13:('Diagnostics | Cost dynamics already differed before the episode',[
    '',
    'TTM cost. | Joint pretrend p = 0.0078; pre-period placebo p = 0.0275. Pre-existing dynamics limit interpretation.',
    'Other outcomes. | Log-balance pretrend p = 0.160 does not prove parallel trends. Quarterly expense diagnostics also raise concerns.']),
14:('Robustness | Sensitivity checks qualify the accounting interpretation',[
    'Specifications. | Alternative 2021 exposure, year-on-year changes, lagged controls, leave-one-bank-out and definition-sensitive exclusions.',
    'Matched STB example. | Annualized half-year all-deposit cost: 3.6031% in 2022H1; 6.3710% in 2023H1; 3.7675% in 2024H2.',
    'Boundary. | STB matches expense to customer plus interbank balances. It is a single-bank illustration, not a customer-only rate.']),
16:('Conclusion | CASA has a visible level advantage; resilience remains uncertain',[
    'What is observed. | Higher-CASA banks have lower average funding-cost levels in the descriptive data.',
    'What is not established. | The main regressions do not establish smaller cost increases or stronger non-term balance retention.',
    'What comes next. | Obtain comparable category rates, average balances and depositor composition; strengthen identification. Thank you.'])}
four={
4:('Two directional hypotheses distinguish funding prices from deposit quantities',[
    ('Economic mechanism','Low-paid transactional deposits can lower the average cost of funding.\nA lower cost level is distinct from a smaller cost increase.'),
    ('H1: funding costs','Prediction: beta_1 < 0.\nGreater initial CASA is associated with a smaller subsequent increase in funding costs.'),
    ('H2: deposit balances','Prediction: beta_1 > 0.\nGreater initial CASA is associated with stronger retention or growth of non-term deposit balances.'),
    ('Separate outcomes','Test cost and quantity separately.\nA falling CASA share does not by itself establish an absolute deposit outflow.')]),
5:('Twenty commercial banks contribute a balanced panel of 320 bank-quarters',[
    ('Estimation sample','20 commercial banks with branch networks.\n16 quarters per bank, 2021Q1-2024Q4.\n320 bank-quarter observations.'),
    ('Baseline exposure','Mean reported CASA in 2020.\nAt least three valid baseline quarters.\nExposure is fixed before the episode.'),
    ('Banks in the panel','ABB, ACB, BID, BVB, CTG\nEIB, HDB, LPB, MBB, MSB\nNAB, OCB, SHB, SSB, STB\nTCB, TPB, VCB, VIB, VPB'),
    ('Source and selection','FiinPro exports and official financial reports.\nAgribank excluded at author request.\nVAB lacks sufficient 2020 exposure coverage.')]),
6:('The four measures answer different questions about bank funding',[
    ('TTM funding cost','Provider-reported average funding-cost proxy.\nBroad coverage and overlapping four-quarter windows.\nNot a customer-only quarterly rate.'),
    ('Non-term balances','Log of reported non-term customer deposits.\nSavings-inclusive coverage is not uniform across banks.\nMain quantity outcome for H2.'),
    ('Quarterly expense','NB151 deposit-interest expense.\nAmount rather than price.\nCounterparty scope unresolved for 19 banks.\nQuarterly flows kept distinct from YTD totals.'),
    ('Asset-normalized burden','400 x quarterly expense / average assets.\nAnnualized accounting burden.\nChanging the denominator changes the question; it does not reveal a deposit rate.')]),
7:('The episode window includes late-2022 tightening and early-2023 adjustment',[
    ('2020: baseline','Initial CASA exposure is calculated before the estimation panel.\nUse at least three valid quarters per bank.'),
    ('Reference window','2021Q1-2022Q2.\nSix quarters before the episode.\nReference for the episode and later interaction coefficients.'),
    ('Episode window','2022Q3-2023Q2.\nRate increases in late September and October 2022.\nRate cuts begin in March 2023.'),
    ('Later window','2023Q3-2024Q4.\nSix quarters for subsequent comparison.\nThese are operational windows, not clean policy experiments.')]),
15:('Unobserved category prices and imperfect comparability limit the mechanism test',[
    ('Definitions and scope','Non-term savings coverage differs across banks.\nExpense counterparties are unresolved for most banks.\nKeep customer-only and all-deposit concepts separate.'),
    ('Identification','Twenty clusters and differential pretrends.\nSCB and corporate-bond stress overlap with the rate episode.\nNo causal claim from these regressions.'),
    ('Composition vs repricing','Need realized rates or separate expenses for non-term and other deposits.\nAlso need compatible average category balances.\nCurrent inputs do not identify the decomposition.'),
    ('Depositor composition','Comparable corporate-deposit shares are absent from the current panel.\nNB129-NB134 exist in the catalog; coverage and classification still need checking.')])}

four[11]=('A falling CASA share does not by itself establish a deposit outflow',[
    ('Numerator','Reported non-term customer-deposit balance.\nThe absolute balance may rise even when its share falls.'),
    ('Denominator','Total customer deposits.\nFaster term-deposit growth can reduce CASA share without an absolute non-term outflow.'),
    ('Episode result','CASA-share interaction: -1.364 percentage points.\nWild-bootstrap p = 0.057.\nExploratory evidence; definitions vary across banks.'),
    ('Retention inference','Main H2 uses log non-term balances.\nEpisode beta = +0.0250; wild p = 0.424.\nThe ratio cannot replace the quantity test.')])

tables={
6:('Different funding measures require different accounting interpretations',[
('Initial CASA exposure','2020 mean; at least 3 valid quarters; divide percentage by 10.'),
('TTM funding-cost proxy','Broad average funding cost; overlapping four-quarter window.'),
('Log non-term customer deposits','Main H2 quantity outcome; savings scope is not uniform.'),
('Quarterly NB151 expense','Reported deposit-interest expense amount; not a realized rate.'),
('Average customer deposits','Average opening and closing balances; not a daily average.'),
('Average interbank deposits','Separate counterparty category; retain in all-deposit control.'),
('Average all-deposit balances','Customer plus interbank deposits; used as a volume control.'),
('Expense-to-assets burden','400 x quarterly expense / average assets; annualized percent.'),
('Reported CASA share','Non-term / total customer deposits; secondary ratio outcome.'),
('Counterparty scope','Unresolved for 19 banks; STB supports an all-deposit match.'),
('Category-level realized rates','Not observed across the panel; decomposition unidentified.')],
 [('Scope','Do not label broad expense as customer-only.'),('Timing','Quarterly flows, YTD and TTM windows differ.'),('Meaning','Amounts, ratios and realized prices are distinct.')]),
10:('The main estimates do not establish cost or deposit-retention protection',[
('H1: TTM cost, episode','+0.0881 pp; wild p = 0.318.'),('H1: TTM cost, later','+0.1070 pp; wild p = 0.511.'),
('H2: log non-term balance, episode','+0.0250 log; wild p = 0.424.'),('H2: log non-term balance, later','-0.0227 log; wild p = 0.607.'),
('CASA share, episode','-1.364 pp; wild p = 0.057; exploratory.'),('CASA share, later','-1.718 pp; wild p = 0.077; exploratory.'),
('Exposure unit','Each +10 percentage points of initial CASA.'),('Estimation sample','20 banks; 320 observations; 2021Q1-2024Q4.'),
('Fixed effects','Bank and quarter fixed effects.'),('Small-cluster inference','Webb wild bootstrap; 9,999 null-imposed draws.'),
('Interpretation','Associations; insignificant estimates are not proof of zero.')],
 [('H1','Opposite predicted sign; imprecise estimate.'),('H2','Predicted sign; retention protection not established.'),('Conclusion','Do not infer a causal effect or a proven cost penalty.')]),
12:('Quarterly expense results depend on normalization and reconciliation',[
('Log expense, all-deposit control','+0.0660 log; wild p = 0.082; N = 320.'),
('Expense / average assets','-0.1075 annualized pp; wild p = 0.048.'),
('Burden after reconciliation exclusions','-0.0779 pp; wild p = 0.123; N = 288.'),
('Reconciliation exclusions','Eight bank-years with quarterly-sum versus annual differences.'),
('Positive expense observations','320 bank-quarters in the main expense extension.'),
('Contemporaneous volume control','Average customer plus interbank deposit balances.'),
('Annualized asset burden','400 x quarter expense / average assets.'),
('What is not measured','Neither outcome is an observed customer-only deposit rate.'),
('Counterparty comparability','Expense scope remains unresolved for 19 banks.'),
('Log-expense pretrend','Joint bank-clustered pretrend p = 0.0267.'),
('Burden pretrend','Joint pretrend p < 0.001; causal interpretation unsupported.')],
 [('Amount','Conditional expense association: about +6.82%.'),('Burden','A different denominator changes the economic question.'),('Sensitivity','The negative burden result loses significance after exclusions.')])}

targets={
3:('Deposit-franchise research motivates separate cost and quantity tests',[
('Deposit channel','Low-paid deposits can adjust differently from market rates.'),('Franchise value','Persistent deposit relationships can provide cheap funding.'),('Deposit risk','The value of those relationships depends on balances retained.'),('Vietnam context','Bank-level accounting evidence rather than depositor switching.'),('This study','Compare pre-event CASA exposure with later cost and balance changes.')],
 [('Cost sensitivity','H1 asks whether costs rise less.'),('Balance retention','H2 asks whether non-term balances are stronger.'),('Measurement','No structural franchise-value or category-price estimate.')]),
14:('Sensitivity checks qualify the results; STB illustrates matched accounting scope',[
('Alternative exposure','Use a 2021 baseline as a sensitivity check.'),('Year-on-year changes','Check whether conclusions depend on outcome transformations.'),('Lagged covariates','Assess sensitivity to balance-sheet controls.'),('Leave one bank out','Check whether a single institution drives the estimates.'),('Definition and reconciliation','Exclude sensitive definitions and eight discrepant bank-years.')],
 [('STB: 2022H1','Matched all-deposit half-year cost: 3.6031%.'),('STB: 2023H1','Matched all-deposit half-year cost: 6.3710%.'),('STB: 2024H2','Matched all-deposit half-year cost: 3.7675%. Single-bank illustration.')])}

# Full-size research charts populate a native blank content master. Its header,
# background, theme and footer geometry are copied unchanged from the template.
for fname,kind in [('cost_levels_full.png','levels'),('cost_pretrends_full.png','event')]:
    fig,ax=plt.subplots(figsize=(11.96,4.65),layout='constrained')
    if kind=='levels':
        for label,color,short in [('Higher baseline CASA','#0051BA','Higher baseline CASA'),('Lower baseline CASA','#CF9700','Lower baseline CASA')]:
            df=trends[trends.casa_group==label];ax.plot(df.tq,df.cof_ttm_pct,label=short,color=color,lw=2.6)
        ax.set_ylabel('TTM funding-cost proxy (%)',fontsize=15);ax.legend(frameon=False,fontsize=14,loc='upper left')
        ax.set_title('Reference means: 3.318% vs 4.763% | Episode increases: +0.344 pp vs +0.236 pp',fontsize=14,pad=15)
    else:
        ax.axhline(0,color='#777777',lw=1)
        ax.errorbar(ev.tq,ev.estimate,yerr=[ev.estimate-ev.ci_low,ev.ci_high-ev.estimate],fmt='o',ms=5,color='#0051BA',ecolor='#7FADD7',elinewidth=1.4,capsize=3)
        ax.set_ylabel('TTM cost interaction (pp per +10 pp CASA)',fontsize=14)
        ax.set_title('Joint pretrend p = 0.0078 | Placebo p = 0.0275 | Reference quarter: 2022Q2',fontsize=14,pad=15)
    ax.axvspan(8090,8093,color='#E6EDF7',zorder=0)
    ax.set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4']);ax.tick_params(labelsize=13)
    fig.savefig(ASSETS/fname,dpi=200);plt.close(fig)

audit=[]
for n in range(1,17):
    srcindex=1 if n==1 else (12 if n in tables else (58 if n in targets else (16 if n in four else 14)))
    src=prs.slides[srcindex]
    if n in (9,13):
        slide=prs.slides.add_slide(prs.slide_layouts[1])
        for sh in slide.shapes:
            if sh.has_text_frame:sh.text=''
        # The original template omits footer placeholders on new slides.
        for sid in (2,9):
            el=deepcopy(next(x for x in prs.slides[16].shapes if x.shape_id==sid)._element)
            for c in el.xpath('.//p:cNvPr'):c.set('id',str(slide.shapes._next_shape_id))
            slide.shapes._spTree.insert_element_before(el,'p:extLst')
        srcindex=None
    else:slide=clone(src)
    before={s.shape_id:design(s) for s in walk(slide.shapes)}
    if n==1:
        values={10:'When Interest Rates Rise, Does CASA Still Matter?\nEvidence from Vietnamese Commercial Banks',21:'Vũ Đức Huy | Individual submission\n2412340057 | TCHE442'};sizes={10:28,21:18}
    elif n in (9,13):
        values={};sizes={}
        for sh in slide.shapes:
            if sh.has_text_frame:
                if sh.top<1.5*914400:values[sh.shape_id]=('Higher-CASA banks have lower cost levels, but not smaller episode increases' if n==9 else 'Pre-existing cost dynamics prevent a causal interpretation of the episode')
                elif sh.top>6.8*914400:values[sh.shape_id]=(str(n) if sh.width<914400 else ('Source: R event-study output; 95% bank-clustered intervals; shaded episode window.' if n==13 else 'Source: R group-quarter trends; groups fixed at median 2020 CASA; shaded episode window.'))
        from pptx.util import Inches
        pic=slide.shapes.add_picture(str(ASSETS/('cost_levels_full.png' if n==9 else 'cost_pretrends_full.png')), Inches(.68), Inches(1.83),width=Inches(11.96),height=Inches(4.65))
        pic.name=f'CASA_Chart_{n:02d}'
    elif n in tables:
        title,rows,right=tables[n]
        prefix={6:'Measurement',10:'Main results',12:'Quarterly extension'}[n]
        values={8:prefix+' | '+title,3:str(n),5:'#',6:'Measure / specification',7:'Definition / verified result',157:'Interpretation'};sizes={}
        for k,(num,head,body) in enumerate(zip([26,28,29,30,50,32,34,77,73,84,92],[42,39,40,41,43,45,47,78,74,86,94],[52,54,55,63,56,58,60,79,80,88,96])):
            values[num]=f'{k+1:02d}';values[head]=rows[k][0];values[body]=rows[k][1]
        for hid,bid,nid,txt in zip([147,143,159],[None,None,None],[149,145,161],right):
            values[hid]=txt[0]+'\n'+txt[1];values[nid]=str([149,145,161].index(nid)+1)
    elif n in targets:
        title,rows,right=targets[n];values={5:title,2:'Source: paper and verified R outputs.',3:str(n),112:('Five foundations connect the research question to observable accounting evidence.' if n==3 else 'Five checks assess sensitivity; they do not eliminate confounding or unclear expense scope.')};sizes={}
        for (hid,bid,nid),(head,body),k in zip([(57,66,61),(59,69,64),(58,68,63),(56,67,62),(60,70,65)],rows,range(1,6)):
            values[hid]=head;values[bid]=body;values[nid]=f'{k:02d}.'
        for (hid,bid),(head,body) in zip([(77,76),(81,80),(86,85)],right):values[hid]=head;values[bid]=body
    elif n in four:
        title,cols=four[n];values={3:title,9:str(n),2:'Source: paper, FiinPro extracts and verified R outputs.'};sizes={}
        for hid,bid,(head,body) in zip([51,13,16,23],[142,26,28,33],cols):values[hid]=head;values[bid]=body
    else:
        title,rows=three[n];values={5:title,2:str(n),3:'Source: paper and R outputs.',4:'1',39:'2',44:'3',14:rows[0],10:rows[1],16:rows[2]};sizes={}
        if n==8:sizes={14:20,10:22,16:22}
    for sh in walk(slide.shapes):
        if sh.has_text_frame:replace(sh,values.get(sh.shape_id,''),sizes.get(sh.shape_id))
    if n in (9,13) and srcindex is not None:
        box=next(s for s in slide.shapes if s.shape_id==14)
        fname='cost_levels.png' if n==9 else 'cost_pretrends.png'
        pic=slide.shapes.add_picture(str(ASSETS/fname),box.left,box.top,width=box.width,height=box.height)
        pic.name=f'CASA_Chart_{n:02d}'
    for sh in walk(slide.shapes):
        if sh.has_text_frame:sh.name=f'CASA_Text_{n:02d}_{sh.shape_id}'
    slide.notes_slide.notes_text_frame.text=notes[n-1]['notes']
    if n==15:
        slide.notes_slide.notes_text_frame.text += '\nDATA FOLLOW-UP: Corporate-deposit fields NB129-NB134 exist in the supplied catalog. Their coverage and classification are not yet verified, so no corporate-deposit control has been added to this report.'
    after={s.shape_id:design(s) for s in walk(slide.shapes) if s.shape_id in before}
    assert before==after,f'Design changed on slide {n}'
    audit.append({'slide':n,'source_slide':srcindex+1 if srcindex is not None else None,'source_layout':src.slide_layout.name if srcindex is not None else '8_Title Only','all_original_nonlogo_shapes_preserved':True,'native_geometry_fill_line_effect_style_unchanged':True,'chart_added_to_native_content_master':n in (9,13),'font_size_adjustments_for_text_fit':sizes})

for entry in oldids:prs.part.drop_rel(entry.rId);prs.slides._sldIdLst.remove(entry)
for owner in list(prs.slide_masters)+list(prs.slide_layouts):clean(owner)
for rid,rel in list(prs.part.package._rels.items()):
    if rel.reltype.endswith('/thumbnail'):prs.part.package._rels.pop(rid)
for part in list(prs.part.package.iter_parts()):
    el=getattr(part,'_element',None)
    if el is not None:
        for node in list(el.xpath('.//p:tags')):node.getparent().remove(node)
    for rid,rel in list(part.rels.items()):
        if rel.reltype.endswith(('/tags','/oleObject','/commentAuthors','/comments')):part.drop_rel(rid)
prs.core_properties.title='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
prs.core_properties.author='Vũ Đức Huy';prs.core_properties.subject='TCHE442 | Individual submission | 16 slides | 15 minutes'
prs.save(DEST)
assert sha(SOURCE)==original_hash
check=Presentation(DEST);assert len(check.slides)==16
for s,item in zip(check.slides,notes):assert s.notes_slide.notes_text_frame.text.startswith(item['notes'])
assert sum(x['seconds'] for x in notes)==900
record={'source_template':str(SOURCE.relative_to(ROOT)),'source_sha256':original_hash,'output_sha256':sha(DEST),'slides':audit,'slides_count':16,'rehearsal_seconds':900,'notes_language':'English','scientific_inputs':[str((DAT/x).relative_to(ROOT)) for x in ['group_quarter_trends.csv','event_study_coefficients.csv']],'notes_followup_on_slide15':True,'removed_logo_hashes':sorted(LOGOS),'visual_inspection_pending':True}
(OUT/f'consulting_design_audit_v{v}.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(DEST)
