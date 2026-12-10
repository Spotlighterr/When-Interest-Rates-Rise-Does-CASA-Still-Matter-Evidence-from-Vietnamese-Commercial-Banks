"""Replace template text, retaining native shape styling and geometry from three originals."""
from pathlib import Path
from copy import deepcopy
import json, hashlib, io
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from lxml import etree

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/handoff/20261210_v1'
paths=[OUT/x for x in ['Mentoring_template_original.pptx','Kieu_Dinh_Nam_template_original.pptx','Student_roadmap_template_original.pptx']]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes=[sha(p) for p in paths]
sources=[Presentation(p) for p in paths]
prs=sources[0]
original_ids=list(prs.slides._sldIdLst)
content=json.loads((OUT/'presentation_content.json').read_text(encoding='utf8'))
logos={sha(OUT/f'template_image_{i:02d}.png') for i in [1,3,5]}
logos.add('f8d0da88052b680651e8cce75fd04d327c515630f67702f8f2bbe45df8a6b5a2')
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

def signature(s):
    e=s._element
    # Exact original non-text design: geometry, fill, stroke, effects and theme style.
    return [etree.tostring(x).decode() for x in e if etree.QName(x).localname in ('spPr','style','grpSpPr')]

def clean(owner):
    for s in list(owner.shapes):
        bad=s.shape_type==7
        try:bad=bad or hashlib.sha256(s.image.blob).hexdigest() in logos
        except (AttributeError,ValueError):pass
        if bad:
            ids=s._element.xpath('.//a:blip/@r:embed')
            s._element.getparent().remove(s._element)
            for rid in ids:
                if not owner._element.xpath(f'.//*[@r:embed="{rid}"]'):owner.part.drop_rel(rid)
    for e in list(owner._element.xpath('.//p:tags')):e.getparent().remove(e)

def clone(src):
    layout=next(x for x in prs.slide_layouts if x.name==src.slide_layout.name)
    s=prs.slides.add_slide(layout)
    old=s._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}cSld')
    new=deepcopy(src._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}cSld'))
    s._element.replace(old,new)
    s.__dict__.pop('shapes',None)
    for el in new.iter():
        for key,value in list(el.attrib.items()):
            if key.startswith(R):
                rel=src.part.rels[value]
                if rel.reltype.endswith('/image'):
                    _,rid=s.part.get_or_add_image_part(io.BytesIO(rel.target_part.blob))
                    el.set(key,rid)
    clean(s)
    # Remove orphan OLE relationships and their payloads from the derivative.
    return s

def replace(s, text, size=None):
    tf=s.text_frame
    p0=tf.paragraphs[0]
    rp=deepcopy(p0.runs[0]._r.rPr) if p0.runs and p0.runs[0]._r.rPr is not None else None
    pp=deepcopy(p0._p.pPr)
    tf.clear()
    for i,line in enumerate(text.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        if pp is not None:
            if p._p.pPr is not None:p._p.remove(p._p.pPr)
            p._p.insert(0,deepcopy(pp))
        run=p.add_run();run.text=line
        if rp is not None:run._r.insert(0,deepcopy(rp))
        if size:run.font.size=Pt(size)

def fill(s, values, sizes=None):
    for sh in s.shapes:
        if sh.has_text_frame:
            # Every original text box is replaced, preventing residual CV information.
            replace(sh,values.get(sh.shape_id,''),(sizes or {}).get(sh.shape_id))

titles={2:'Lower cost levels, uncertain protection',3:'Literature and research gap',4:'Two hypotheses: costs and balances',5:'Sample: 20 banks, 320 observations',6:'Four measures, different interpretations',7:'Baseline, episode and later period',8:'Model: bank and quarter fixed effects',9:'Cost levels differ before the episode',10:'Main results per +10 pp initial CASA',11:'CASA share is a ratio, not an outflow',12:'Quarterly expense: results depend on scale',13:'Pretrends limit causal interpretation',14:'Robustness and a matched-scope example',15:'Limits and the data still needed',16:'Lower costs, uncertain resilience'}

# Five native milestone heads and their white bodies, then nine native lower chevrons.
grids={
2:([('Question','Does CASA protect banks?'),('Sample','20 banks\n320 observations'),('Exposure','Mean CASA in 2020'),('Cost test','+0.0881 pp\nWild p = 0.318'),('Balance test','+0.0250 log\nWild p = 0.424')],['20 commercial banks with branches','Reference: 2021Q1-2022Q2','Episode: 2022Q3-2023Q2','Lower cost levels are observed','Smaller cost increases are not established','Associations; causal protection is not identified','G = 20 banks','9,999 bootstrap draws','Cost and quantity are separate tests']),
6:([('Cost','TTM broad\nfunding-cost proxy'),('Balance','Reported non-term\ncustomer deposits'),('Expense','NB151 quarterly\ninterest expense'),('Burden','400 x expense /\naverage assets'),('Scope','Unresolved for\n19 of 20 banks')],['Quarterly flows derived from adjacent YTD values','Do not mix separate and consolidated reports','Non-term definitions vary across banks','Savings totals are not added to CASA','Customer-only expense is not established','Broad cost proxy is not a realized customer-deposit rate','NB124: margin','NB125: special purpose','STB: customer + interbank']),
10:([('Exposure','Each +10 pp\ninitial CASA'),('TTM cost','+0.0881 pp\nWild p = 0.318'),('Non-term','+0.0250 log\nWild p = 0.424'),('CASA share','-1.364 pp\nWild p = 0.057'),('Inference','Main cost and\nbalance tests: NS')],['Later cost: +0.1070 pp; wild p = 0.511','H1 predicts a negative cost interaction','H2 predicts a positive balance interaction','Positive cost sign does not prove a penalty','Balance sign is consistent with H2 but imprecise','Evidence does not establish stronger cost or balance protection','20 bank clusters','Bank + quarter FE','Later balance: p = 0.607']),
11:([('Numerator','Reported non-term\ndeposit balance'),('Denominator','Total customer\ndeposits'),('Share','Numerator /\ndenominator'),('Episode','-1.364 pp\nWild p = 0.057'),('Meaning','A ratio can fall\nwithout an outflow')],['Total deposits may grow faster than non-term balances','Share is an exploratory outcome','Inspect levels and logs alongside shares','Definitions vary across banks','Preserve bank-reported and comparable measures','A lower CASA ratio is not sufficient evidence of deposit flight','Main H2: log balance','Wild p = 0.424','Composition needs separate evidence']),
12:([('Input','320 positive\nexpense observations'),('Control','Average customer +\ninterbank deposits'),('Log expense','+0.0660 log\nWild p = 0.082'),('Asset burden','-0.1075 pp\nWild p = 0.048'),('Reconciled','288 observations\nWild p = 0.123')],['Log expense controls for average all-deposit balances','Asset burden: annualized percentage points','Different scales answer different questions','Exclude eight bank-years for reconciliation','Burden estimate becomes less precise','Quarterly expense results do not identify a customer-deposit price effect','Joint pretrend','Log expense: p = 0.0267','Burden: p < 0.001']),
14:([('Exposure','Alternative\n2021 baseline'),('Changes','Year-on-year\ntransformations'),('Controls','Lagged balance\nsheet covariates'),('Influence','Leave-one-bank-out\nchecks'),('STB example','Matched all-deposit\nhalf-year cost')],['STB: customer plus interbank expense and balances','Alternative designs assess sensitivity','They do not solve unobserved confounding','Half-year costs use average matched balances','Do not extrapolate one bank to the full panel','STB cost (%) = 200 x six-month expense / average all-deposit balances','2022H1: 3.6031%','2023H1: 6.3710%','2024H2: 3.7675%']),
15:([('Definitions','Non-term measures\nare not uniform'),('Scope','Expense counterparties\nare unresolved'),('Identification','Pretrends and\nconcurrent shocks'),('Composition','Category-level\nrealized rates absent'),('Needed data','Matched expense\nand average balances')],['Corporate-deposit composition remains uncontrolled','SCB and corporate-bond stress overlap','A small panel limits inference','Composition versus repricing is not identified','Do not replace realized rates with ceilings','Conclusion: lower descriptive cost levels; resilience remains unestablished','Realized category rates','Corporate deposit shares','Consistent customer-only expense'])}

audits=[]
for n in range(1,17):
    srcset,idx=(0,2)
    if n==1:srcset,idx=1,0
    elif n in (3,16):srcset,idx=0,1
    elif n==4:srcset,idx=2,2
    elif n in (5,7):srcset,idx=1,1
    elif n==8:srcset,idx=0,4
    elif n in (9,13):srcset,idx=0,6
    src=sources[srcset].slides[idx]
    s=clone(src)
    before={sh.shape_id:signature(sh) for sh in s.shapes}
    footer='Source: paper and verified R outputs. Associations, not causal effects.'
    values={2:footer,3:str(n)};sizes={2:9}
    if n==1:
        values={10:'When Interest Rates Rise, Does CASA Still Matter?\nEvidence from Vietnamese Commercial Banks',21:'Vũ Đức Huy | Individual submission\n2412340057 | TCHE442'};sizes={10:27,21:16}
    elif n in (3,16):
        values={sh.shape_id:titles[n] for sh in s.shapes if sh.has_text_frame};sizes={k:36 for k in values}
    elif n in grids:
        heads,strips=grids[n]
        values.update({8:titles[n],9:str(n),19:'Research setting',21:'Measurement',23:'Empirical evidence',25:'Interpretation',18:'Focus',58:'Data',129:'Tests',127:'Caveats',14:'Answer'})
        for hid,bid,pair in zip([16,20,24,28,39],[43,5,7,11,13],heads):values[hid],values[bid]=pair;sizes[hid]=12;sizes[bid]=12
        for sid,text in zip([136,138,140,142,144,146,148,45,47],strips):values[sid]=text;sizes[sid]=11 if sid not in (146,148,45,47) else 10
        sizes[8]=26
        for group in s.shapes:
            if group.shape_type==6:
                for child in group.shapes:
                    if child.has_text_frame:replace(child,{48:'Conclusion',51:'Setup',54:'Evidence'}.get(group.shape_id,''),12)
    elif n in (5,7):
        values.update({14:titles[n],30:'Research design',5:'Basis',6:'Study',7:'Data',10:'Tests',11:'Check',12:'Proof',13:'Use',15:'Set',20:'Rule'})
        if n==5:
            values.update({19:'2020 exposure',21:'2021 panel starts',23:'2022 rate increases',25:'2024 panel ends',66:'20\nbanks',60:'320\nrows',62:'Commercial banks\nwith branches',136:'Balanced panel\n16 quarters per bank',138:'At least three valid\n2020 CASA quarters',140:'Agribank excluded at author request',142:'Public financial reports\nand FiinPro extracts',144:'Raw figures preserved; definitions\nand transformations documented',146:'ABB ACB BID BVB CTG EIB HDB LPB MBB MSB',24:'NAB OCB SHB SSB STB TCB TPB VCB VIB VPB',148:'2021Q1-2024Q4',54:'No digital-only',57:'VAB excluded',52:'Sample rules\nCommercial banks\nBranch networks\nVaried ownership\nVaried scale',48:'Coverage\n20 banks x 16 quarters\n320 observations',50:'VAB lacks sufficient 2020 exposure coverage.',80:'Audit trail\nBank and period\nStatement scope\nSource and unit\nTransformation'})
        else:
            values.update({19:'2020 baseline',21:'2021-2022Q2',23:'2022Q3-2023Q2',25:'2023Q3-2024Q4',66:'Rate\nrises',60:'Episode\nwindow',62:'Later\ncomparison',136:'Policy cuts start\nin March 2023',138:'Reference:\n2021Q1-2022Q2',140:'Episode includes the early easing period',142:'Mean 2020 CASA\nat least 3 quarters',144:'Fixed pre-event exposure\nNo time-varying treatment assignment',146:'Episode and later windows use interactions with initial CASA',24:'Bank and quarter fixed effects; common reference window',148:'Quarterly panel',54:'SCB stress',57:'Bond stress',52:'Windows\nBaseline: 2020\nReference: 6 quarters\nEpisode: 4 quarters\nLater: 6 quarters',48:'Important distinction\nEpisode window !=\ncontinuous tightening',50:'Common time shocks are absorbed by quarter fixed effects.',80:'Interpretation\nNot a sharp policy experiment\nNo causal identification\nPretrends require caution'})
        sizes.update({14:27,52:13,48:13,50:12,80:12,146:10,24:10,148:11,54:10,57:10})
    elif n==4:
        values.update({59:titles[n],19:'Initial CASA',21:'Funding mix',23:'Rate increases',25:'Expected outcomes',54:'H1: funding-cost sensitivity',53:'H2: non-term deposit retention',91:'More\nCASA',89:'Lower-paid\nfunding',93:'Smaller\ncost increase',99:'Expected\nbeta < 0',101:'Cost\noutcome',79:'More\nCASA',95:'Transactional\nrelationships',97:'Stronger\nbalance retention',103:'Expected\nbeta > 0',105:'Balance\noutcome',136:'Test cost and quantity outcomes separately',138:'CASA definitions vary\nacross bank reports',140:'Lower cost levels do not prove smaller changes',142:'Initial exposure:\nmean 2020 CASA',144:'Main H2 outcome:\nlog non-term customer deposits',146:'A lower CASA share can coexist with growing non-term deposits',148:'Directional hypotheses',150:'No causal claim',152:'Composition needs realized category rates'})
        sizes.update({59:27})
        for k in [91,89,93,99,101,79,95,97,103,105]:sizes[k]=12
        for group in s.shapes:
            if group.shape_type==6:
                for child in group.shapes:
                    if child.has_text_frame:
                        txt=({73:'Outcomes',32:'Initial exposure',72:'Mechanisms and directional predictions'}.get(group.shape_id) if group.shape_id!=4 else {5:'Basis',6:'Hypotheses',7:'Data',8:'Tests',9:'Check',10:'Evidence',11:'Measure',12:'Input'}.get(child.shape_id))
                        replace(child,txt or '',11)
    elif n==8:
        values.update({11:titles[n],9:'2020 BASELINE',7:'2021-2024 PANEL',8:'20 banks\n320 observations',12:'Exposure E_i',14:'Outcome Y_it',16:'Bank fixed effects',18:'Persistent bank traits',20:'Quarter fixed effects',22:'Common time shocks',24:'Cost proxy (%)',26:'Log non-term balance',28:'Quarterly expense',32:'Interactions',34:'Accounting burden',36:'Webb weights; 9,999 draws',40:'G = 20 clusters',42:'Cluster by bank',44:'Reference: 2021Q1-2022Q2 | Episode: 2022Q3-2023Q2 | Later: 2023Q3-2024Q4',6:'No causal claim'})
        sizes.update({k:11 for k in values if k not in (2,3)});sizes[44]=11
    elif n in (9,13):
        values[5]=titles[n];sizes[5]=27
        lines=(['10 higher-CASA banks','10 lower-CASA banks','Reference cost: 3.318% vs 4.763%','Episode cost: 3.662% vs 4.999%','Higher-CASA increase: +0.344 pp','Lower-CASA increase: +0.236 pp','Groups fixed using 2020 CASA','Lower level != smaller increase'] if n==9 else ['Reference quarter: 2022Q2','95% bank-clustered intervals','Cost joint pretrend: p = 0.0078','Cost placebo: p = 0.0275','Balance pretrend: p = 0.160','Expense pretrend: p = 0.0267','Cost dynamics predate the episode','Causality is not identified'])
        for sid,txt in zip([6,7,10,11,8,9,14,15],lines):values[sid]=txt;sizes[sid]=13
    fill(s,values,sizes)
    if n in (9,13):
        sh=next(x for x in s.shapes if x.shape_id==5)
        for p in sh.text_frame.paragraphs:
            for r in p.runs:r.font.color.rgb=RGBColor.from_string('FFFFFF')
        fn='cost_levels.png' if n==9 else 'cost_event_study.png'
        s.shapes.add_picture(str(OUT/'charts_v4'/fn),Inches(6),Inches(1.65),width=Inches(6.6))
    s.notes_slide.notes_text_frame.text=content[n-1]['notes']
    after={sh.shape_id:signature(sh) for sh in s.shapes if sh.shape_id in before}
    assert before==after, f'Native non-text shape design changed on slide {n}'
    audits.append({'slide':n,'source_template':paths[srcset].name,'source_slide':idx+1,'native_shape_design_unchanged':True,'original_shapes_preserved':len(before),'added_chart_images':int(n in (9,13))})

for entry in original_ids:prs.part.drop_rel(entry.rId);prs.slides._sldIdLst.remove(entry)
for m in prs.slide_masters:clean(m)
for layout in prs.slide_layouts:clean(layout)
prs.core_properties.title='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
prs.core_properties.author='Vũ Đức Huy'
prs.core_properties.subject='Individual submission | TCHE442 | Native template design restored'
dest=OUT/'presentation_native_templates_v2.pptx'
assert not dest.exists()
prs.save(dest)
check=Presentation(dest)
assert len(check.slides)==16
assert all(x.notes_slide.notes_text_frame.text==y['notes'] for x,y in zip(check.slides,content))
assert hashes==[sha(p) for p in paths]
(OUT/'native_template_design_audit_v2.json').write_text(json.dumps({'source_sha256':dict(zip([p.name for p in paths],hashes)),'pptx_sha256':sha(dest),'slides':audits,'speaker_notes_unchanged':True,'duration_seconds':sum(x['seconds'] for x in content)},ensure_ascii=False,indent=2),encoding='utf8')
print(dest)
