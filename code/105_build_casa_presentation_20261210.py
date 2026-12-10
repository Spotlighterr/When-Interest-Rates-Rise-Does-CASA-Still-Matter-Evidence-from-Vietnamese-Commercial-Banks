"""Duplicate the Mentoring deck, remove its logos, and build the CASA talk."""
from pathlib import Path
from datetime import datetime,timezone
import io,json,hashlib,math,argparse
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
from lxml import etree

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/handoff/20261210_v1'
SLIDES=json.loads((OUT/'presentation_content.json').read_text(encoding='utf-8'))
N='093578';B='0051BA';T='2BB2B2';Y='F8BC25';LIGHT='F1F5FA';INK='243246';GRAY='637086';WHITE='FFFFFF';RED='A23B3B'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SOURCE=OUT/'Mentoring_template_original.pptx'
parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=1);args=parser.parse_args()
DEST=OUT/f'presentation_v{args.version}.pptx'
assert not DEST.exists()
prs=Presentation(SOURCE)
original_hash=sha(SOURCE)
cover_photo=next(s for s in prs.slides[0].shapes if s.shape_id==9)
cover_photo_box=(cover_photo.left,cover_photo.top,cover_photo.width,cover_photo.height)

logo_hashes={sha(OUT/f'template_image_{i:02d}.png') for i in [1,3,5]}
def remove(owner,shape):
    rids=shape._element.xpath('.//a:blip/@r:embed')
    shape._element.getparent().remove(shape._element)
    for rid in rids:
        if not owner._element.xpath(f'.//*[@r:embed="{rid}"]'):
            owner.part.drop_rel(rid)
def clean(owner,remove_placeholders=False):
    for s in list(owner.shapes):
        image_hash=None
        try:image_hash=hashlib.sha256(s.image.blob).hexdigest()
        except (AttributeError,ValueError):pass
        if s.shape_type==7 or image_hash in logo_hashes or (remove_placeholders and s.is_placeholder):remove(owner,s)
for master in prs.slide_masters:clean(master,True)
for layout in prs.slide_layouts:clean(layout,True)
for entry in list(prs.slides._sldIdLst)[1:]:
    prs.part.drop_rel(entry.rId);prs.slides._sldIdLst.remove(entry)
cover=prs.slides[0]
for s in list(cover.shapes):
    if s.shape_id not in [9,2,23]:remove(cover,s)
cover_photo=next(s for s in cover.shapes if s.shape_id==9)
cover_photo.left,cover_photo.top,cover_photo.width,cover_photo.height=cover_photo_box
# An orphaned picture placeholder can disappear in PowerPoint after its layout
# prompt is removed. Preserve the same photo bytes and crop as a normal picture.
photo_blob=cover_photo.image.blob
photo_crop=(cover_photo.crop_left,cover_photo.crop_top,cover_photo.crop_right,cover_photo.crop_bottom)
normal_photo=cover.shapes.add_picture(io.BytesIO(photo_blob),*cover_photo_box)
normal_photo.crop_left,normal_photo.crop_top,normal_photo.crop_right,normal_photo.crop_bottom=photo_crop
blip=normal_photo._element.xpath('.//a:blip')[0]
alpha=etree.SubElement(blip,'{http://schemas.openxmlformats.org/drawingml/2006/main}alphaModFix');alpha.set('amt','50000')
remove(cover,cover_photo)
tree=cover.shapes._spTree;tree.remove(normal_photo._element);tree.insert(2,normal_photo._element)

def rgb(color):return RGBColor.from_string(color)
def rect(slide,x,y,w,h,fill=LIGHT,line=None,radius=False):
    s=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h))
    s.name='CASA_CARD';s.fill.solid();s.fill.fore_color.rgb=rgb(fill)
    if line:s.line.color.rgb=rgb(line)
    else:s.line.fill.background()
    if radius:s.adjustments[0]=.06
    return s
def text(slide,x,y,w,h,content,size=20,color=INK,bold=False,align=PP_ALIGN.LEFT,italic=False):
    s=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));s.name='CASA_TEXT'
    tf=s.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=0;tf.margin_right=0;tf.margin_top=0;tf.margin_bottom=0
    for i,line in enumerate(content.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.alignment=align
        p.space_before=Pt(0);p.space_after=Pt(8);p.line_spacing=1.08
        for r in p.runs:r.font.name='Calibri';r.font.size=Pt(size);r.font.bold=bold;r.font.italic=italic;r.font.color.rgb=rgb(color)
    return s
def card(slide,x,y,w,h,label,value,detail,color=B):
    rect(slide,x,y,w,h,LIGHT,radius=True);rect(slide,x,y,.055,h,color)
    text(slide,x+.22,y+.2,w-.42,.45,label,14,color,True)
    text(slide,x+.22,y+.8,w-.42,.85,value,26 if w<4 and len(value)>13 else 35,N,True)
    text(slide,x+.22,y+1.75,w-.42,h-1.9,detail,17.5,INK)
def header(slide,title,num,source):
    text(slide,.68,.34,11.96,1.0,title,27.5,WHITE,True)
    text(slide,.68,7.04,10.9,.2,source,9.2,GRAY)
    text(slide,12.02,6.98,.7,.28,f'{num:02d}',12,N,False,PP_ALIGN.RIGHT)
def takeaway(slide,message,y=6.2):
    rect(slide,.68,y,11.96,.52,N,radius=True);text(slide,.88,y+.1,11.55,.35,message,17,WHITE,True)
def paras(slide,x,y,w,lines,size=20,gap=.73):
    for i,line in enumerate(lines):
        rect(slide,x,y+i*gap+.09,.07,.07,B)
        text(slide,x+.22,y+i*gap,w-.22,gap-.1,line,size)
def table(slide,x,y,width,headers,rows,widths=None,font=17):
    widths=widths or [1/len(headers)]*len(headers)
    rowh=.55
    for ri,row in enumerate([headers]+rows):
        xx=x
        for j,value in enumerate(row):
            ww=width*widths[j];rect(slide,xx,y+ri*rowh,ww-.015,rowh-.02,N if ri==0 else LIGHT)
            text(slide,xx+.1,y+ri*rowh+.12,ww-.2,rowh-.16,str(value),font if ri else font-1,WHITE if ri==0 else INK,ri==0)
            xx+=ww
def note(slide,item):
    slide.notes_slide.notes_text_frame.text=item['notes']
    # Automatic advancing is off; the per-slide timing is a rehearsal aid.
    slide._element.set('show','1')

assets=OUT/f'charts_v{args.version}';assets.mkdir(exist_ok=False)
plt.rcParams.update({'font.family':'Calibri','font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#B9C4D4','axes.labelcolor':'#243246','xtick.color':'#637086','ytick.color':'#637086','savefig.facecolor':'white'})
trends=pd.read_csv(ROOT/'outputs/submission/20261207T212648Z/group_quarter_trends.csv')
fig,ax=plt.subplots(figsize=(8.2,4.3),layout='constrained')
for group,color in [('Higher baseline CASA','#0051BA'),('Lower baseline CASA','#C98E05')]:
    a=trends[trends.casa_group==group].sort_values('tq');ax.plot(a.tq,a.cof_ttm_pct,'o-',color=color,lw=2.5,ms=4,label=group)
ax.axvspan(8090,8093,color='#0051BA',alpha=.06);ax.axvline(8090,color='#AAB4C3',ls='--',lw=1);ax.axvline(8094,color='#AAB4C3',ls='--',lw=1)
ax.set_xticks([8084,8088,8092,8096,8099],['2021Q1','2022Q1','2023Q1','2024Q1','2024Q4'])
ax.set_ylabel('TTM funding-cost proxy (%)');ax.grid(axis='y',color='#E5EAF0',lw=.7);ax.legend(frameon=False,loc='upper left',fontsize=12)
fig.savefig(assets/'cost_levels.png',dpi=200);plt.close(fig)
ev=pd.read_csv(ROOT/'outputs/submission/20261207T212648Z/event_study_coefficients.csv');ev=ev[ev.outcome=='cof_ttm_pct'].sort_values('tq')
fig,ax=plt.subplots(figsize=(8.2,4.3),layout='constrained')
ax.axvspan(8090,8093,color='#0051BA',alpha=.06);ax.axhline(0,color='#9AA7B6',lw=1);ax.axvline(8090,color='#AAB4C3',ls='--',lw=1)
ax.errorbar(ev.tq,ev.estimate,yerr=[ev.estimate-ev.ci_low,ev.ci_high-ev.estimate],fmt='o',color='#0051BA',ecolor='#8BA5C9',capsize=2,ms=4,lw=1.4)
ax.plot([8089],[0],marker='s',color='#C98E05',ms=5)
ax.set_xticks([8084,8088,8089,8092,8096,8099],['2021Q1','2022Q1','2022Q2','2023Q1','2024Q1','2024Q4'],rotation=20)
ax.set_ylabel('Cost interaction (pp per +10 pp CASA)');ax.grid(axis='y',color='#E5EAF0',lw=.7)
fig.savefig(assets/'cost_event_study.png',dpi=200);plt.close(fig)

for item in SLIDES:
    i=item['number'];kind=item['kind']
    s=cover if i==1 else prs.slides.add_slide(prs.slide_layouts[1])
    if i==1:
        text(s,1.1,2.9,10.9,.3,'TCHE442  |  PHASE 2 RESEARCH',13,WHITE,True)
        text(s,1.1,3.4,10.9,2.0,'When Interest Rates Rise,\nDoes CASA Still Matter?\nEvidence from Vietnamese Commercial Banks',32,WHITE,True)
        text(s,1.1,6.00,10.9,.36,'Vũ Đức Huy  |  Student ID: 2412340057  |  Individual submission',18,WHITE)
        text(s,1.1,6.52,10.9,.23,'Instructor: Nguyễn Đạt   |   December 2026   |   15-minute presentation',12,WHITE)
        note(s,item);continue
    header(s,item['title'],i,'Source: CASA Phase 2 report and executed R results, December 2026')
    if kind=='summary':
        card(s,.68,1.85,3.83,3.7,'SAMPLE','20 banks','320 bank-quarter observations\n2021Q1-2024Q4')
        card(s,4.75,1.85,3.83,3.7,'OBSERVED LEVELS','Lower costs','Higher-CASA banks retain lower average funding-cost levels.',T)
        card(s,8.82,1.85,3.83,3.7,'MAIN INFERENCE','Not established','No robust funding-cost or balance-retention protection.',Y)
        takeaway(s,'The paper separates cost levels, subsequent changes and measurement limits.')
    elif kind=='literature':
        card(s,.68,1.85,3.83,3.8,'FOUNDATION','Deposit franchise','Cheap deposit relationships have value, but balances can leave.')
        card(s,4.75,1.85,3.83,3.8,'VIETNAM GAP','Cost + quantity','Relate fixed pre-event CASA to bank-quarter funding indicators.',T)
        card(s,8.82,1.85,3.83,3.8,'BOUNDARY','Accounting evidence','No structural franchise valuation or depositor-level run model.',Y)
        takeaway(s,'Drechsler et al. (2026); Drechsler, Savov and Schnabl (2017, 2021).')
    elif kind=='hypotheses':
        for x,label,value in [(.68,'TRANSACTIONAL BALANCES','Lower-paid deposits'),(4.75,'FUNDING MIX','Lower average cost'),(8.82,'DURING RATE CHANGES','Possible resilience')]:
            rect(s,x,1.9,3.83,1.45,LIGHT,radius=True);text(s,x+.2,2.1,3.4,.35,label,13,B,True);text(s,x+.2,2.62,3.4,.6,value,23,N,True)
        card(s,.68,3.8,5.85,2.2,'H1: COST SENSITIVITY','Expected beta < 0','',B)
        card(s,6.8,3.8,5.85,2.2,'H2: NON-TERM BALANCES','Expected beta > 0','',T)
        takeaway(s,'A CASA-share decline alone does not establish an absolute deposit outflow.')
    elif kind=='sample':
        text(s,.68,1.83,4.3,.5,'Balanced estimation panel',25,N,True)
        paras(s,.68,2.55,4.1,['20 banks x 16 quarters = 320','2020 exposure: at least 3 valid quarters','FiinPro inputs + statement evidence','VAB fails baseline coverage; Agribank excluded'],20,.85)
        banks=['ABB','ACB','BID','BVB','CTG','EIB','HDB','LPB','MBB','MSB','NAB','OCB','SHB','SSB','STB','TCB','TPB','VCB','VIB','VPB']
        for j,bank in enumerate(banks):
            x=5.3+(j%5)*1.48;y=2.0+(j//5)*.94;rect(s,x,y,1.28,.65,LIGHT,radius=True);text(s,x,y+.16,1.28,.4,bank,22,N,True,PP_ALIGN.CENTER)
        takeaway(s,'Audited source cells and regression observations are different counts.')
    elif kind=='measurement':
        entries=[(.68,1.85,'TTM COST PROXY','Broad funding-cost measure; overlapping four-quarter window.'),
                 (6.8,1.85,'REPORTED NON-TERM BALANCE','Observed balance; savings-inclusive scope is not uniform.'),
                 (.68,3.9,'QUARTERLY DEPOSIT EXPENSE','Amount, not a price; scope unresolved for 19 banks.'),
                 (6.8,3.9,'EXPENSE / AVERAGE ASSETS','Annualized accounting burden, not a customer-deposit rate.')]
        for x,y,label,detail in entries:
            rect(s,x,y,5.85,1.8,LIGHT,radius=True);text(s,x+.2,y+.2,5.45,.35,label,14,B,True);text(s,x+.2,y+.75,5.45,.85,detail,22)
        takeaway(s,'Do not relabel broad expenses or TTM costs as customer-only quarterly rates.')
    elif kind=='timeline':
        rect(s,.68,1.85,11.96,.75,LIGHT);text(s,.9,2.04,11.5,.4,'Baseline exposure: observed 2020 CASA, fixed for every estimation quarter',22,N,True)
        starts=[.68,5.165,8.155];widths=[4.485,2.99,4.485]
        for x,w,color,label,period in zip(starts,widths,[B,T,N],['REFERENCE','EPISODE','LATER'],['2021Q1-2022Q2','2022Q3-2023Q2','2023Q3-2024Q4']):
            rect(s,x,3.15,w,1.3,color);text(s,x+.16,3.38,w-.32,.35,label,16,WHITE,True);text(s,x+.16,3.92,w-.32,.4,period,20,WHITE)
        paras(s,.85,4.95,11.6,['Late September and October 2022: policy-rate increases','From March 2023: policy-rate cuts begin'],20,.55)
        takeaway(s,'Episode combines late-2022 tightening with early-2023 adjustment.')
    elif kind=='model':
        rect(s,.68,1.85,11.96,1.35,LIGHT,radius=True)
        text(s,.95,2.13,11.4,.85,'Y_it = alpha_i + lambda_t + beta_1(E_i * Episode_t)\n          + beta_2(E_i * Later_t) + u_it',21,N,True)
        card(s,.68,3.6,3.83,2.25,'EXPOSURE','CASA 2020 / 10','',B)
        card(s,4.75,3.6,3.83,2.25,'FIXED EFFECTS','Bank + quarter','',T)
        card(s,8.82,3.6,3.83,2.25,'INFERENCE','20 bank clusters','',Y)
        text(s,.92,5.92,11.5,.32,'Webb wild-cluster bootstrap: 9,999 null-imposed draws',18,GRAY)
        takeaway(s,'Interactions describe exposure-related changes, not a clean policy effect.',6.45)
    elif kind=='levels':
        s.shapes.add_picture(str(assets/'cost_levels.png'),Inches(.72),Inches(1.85),width=Inches(8.0),height=Inches(4.2))
        rect(s,9.0,1.95,3.65,3.9,LIGHT,radius=True)
        text(s,9.22,2.2,3.2,.55,'Reference-window means',17,B,True)
        text(s,9.22,3.0,3.2,.6,'3.318% vs 4.763%',25,N,True)
        text(s,9.22,4.0,3.15,1.45,'Episode increases:\n+0.344 pp (higher CASA)\n+0.236 pp (lower CASA)',19)
        takeaway(s,'Lower observed levels do not imply a smaller subsequent increase.')
    elif kind=='main_results':
        card(s,.68,1.85,5.85,3.7,'H1: TTM COST, PER +10 PP CASA','+0.0881 pp','Wild p = 0.318\nExpected sign: negative',B)
        card(s,6.8,1.85,5.85,3.7,'H2: LOG NON-TERM BALANCE','+0.0250 log','About +2.53%; wild p = 0.424\nExpected sign: positive',T)
        takeaway(s,'The main specifications do not establish either protective relationship.')
    elif kind=='ratio':
        card(s,.68,1.85,4.1,3.9,'SECONDARY CASA-SHARE RESULT','-1.364 pp','Episode wild p = 0.057\nExploratory evidence',B)
        text(s,5.2,1.98,7.2,.7,'CASA share = non-term / total deposits',25,N,True)
        paras(s,5.2,3.05,7.1,['Both numerator and denominator can change.','A ratio decline need not mean a balance decline.','The ratio does not identify category repricing.'],22,.83)
        takeaway(s,'Use absolute balances for the retention test; keep the ratio result distinct.')
    elif kind=='quarterly':
        table(s,.68,1.95,11.96,['Episode outcome','Estimate','Wild p','Interpretation'],[
            ['Log expense + volume control','+0.0660','0.082','Conditional expense association'],
            ['Expense / average assets','-0.1075 pp','0.048','Annualized accounting burden'],
            ['Burden: omit 8 bank-years','-0.0779 pp','0.123','288 observations; less precise']],widths=[.38,.17,.12,.33],font=17)
        paras(s,.85,4.65,11.5,['Expense counterparty scope remains unresolved for 19 banks.','A different denominator changes the economic question.'],21,.6)
        takeaway(s,'Accounting measure and reconciliation choices change the apparent result.')
    elif kind=='diagnostics':
        s.shapes.add_picture(str(assets/'cost_event_study.png'),Inches(.72),Inches(1.85),width=Inches(8.0),height=Inches(4.2))
        rect(s,9.0,1.95,3.65,3.9,LIGHT,radius=True)
        text(s,9.22,2.2,3.1,.42,'TTM COST DIAGNOSTICS',15,RED,True)
        text(s,9.22,2.95,3.1,.55,'Pretrend p = 0.0078',22,N,True)
        text(s,9.22,3.8,3.1,.55,'Placebo p = 0.0275',22,N,True)
        text(s,9.22,4.7,3.1,.85,'95% intervals use conventional bank-clustered inference.',17,GRAY)
        takeaway(s,'Pre-existing cost dynamics and concurrent shocks prevent causal interpretation.')
    elif kind=='robustness':
        text(s,.68,1.9,5.6,.5,'Sensitivity checks',25,N,True)
        paras(s,.68,2.65,5.5,['2021 exposure and year-on-year changes','Lagged controls; leave one bank out','Definition and reconciliation exclusions'],21,.85)
        rect(s,6.75,1.9,5.9,3.95,LIGHT,radius=True)
        text(s,7.0,2.15,5.4,.5,'STB matched all-deposit example',23,B,True)
        table(s,7.0,3.0,5.35,['Period','Annualized 6M cost'],[['2022H1','3.6031%'],['2023H1','6.3710%'],['2024H2','3.7675%']],widths=[.4,.6],font=18)
        text(s,7.0,5.3,5.3,.35,'Single-bank accounting illustration',16,GRAY)
        takeaway(s,'A matched accounting scope improves interpretation; it does not identify causality.')
    elif kind=='limits':
        card(s,.68,1.85,3.83,3.9,'COMPARABILITY','Definitions','Non-term savings coverage and expense counterparty scope vary.',B)
        card(s,4.75,1.85,3.83,3.9,'IDENTIFICATION','Concurrent shocks','Pretrends, SCB, bond-market stress and depositor composition.',T)
        card(s,8.82,1.85,3.83,3.9,'UNIDENTIFIED MECHANISM','Category rates','Need realized category rates, average balances and corporate shares.',Y)
        takeaway(s,'Composition-versus-repricing decomposition and corporate-deposit controls remain unmet.')
    elif kind=='conclusion':
        for y,num,title,detail in [(1.95,'01','Cost-level advantage is visible','Higher-CASA banks have lower average observed funding costs.'),(3.3,'02','Protective changes are not robustly established','The main cost and balance interactions are statistically inconclusive.'),(4.65,'03','Measurement and identification govern the conclusion','Quarterly results depend on scope and normalization; pretrends remain.')]:
            rect(s,.68,y,.75,.75,B,radius=True);text(s,.68,y+.2,.75,.4,num,22,WHITE,True,PP_ALIGN.CENTER)
            text(s,1.7,y,10.9,.5,title,25,N,True);text(s,1.7,y+.58,10.9,.6,detail,20)
        takeaway(s,'Thank you. Questions on measurement, pretrends or numerical interpretation are welcome.')
    note(s,item)

prs.core_properties.title='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'
prs.core_properties.author='Vũ Đức Huy';prs.core_properties.subject='TCHE442 | Individual submission | 15-minute research presentation'
prs.core_properties.keywords='CASA; Vietnamese banks; funding cost; 20 banks; 320 observations'
for part in list(prs.part.package.iter_parts()):
    el=getattr(part,'_element',None)
    if el is not None:
        for node in list(el.xpath('.//p:tags')):node.getparent().remove(node)
    for rid,rel in list(part.rels.items()):
        if rel.reltype.endswith(('/tags','/oleObject')):part.drop_rel(rid)
prs.save(DEST)
assert sha(SOURCE)==original_hash
reopen=Presentation(DEST);assert len(reopen.slides)==16
assert all(len(slide.notes_slide.notes_text_frame.text)>250 for slide in reopen.slides)
manifest=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),template_sha256=original_hash,presentation_sha256=sha(DEST),
              slides=16,total_rehearsal_seconds=900,slide_language='English',notes_language='English',
              template_preserved=True,template_cover_background_preserved=True,content_layout='8_Title Only',
              removed_logo_image_hashes=sorted(logo_hashes),figures_replotted_from_actual_R_CSV=True,
              actual_inputs=['outputs/submission/20261207T212648Z/group_quarter_trends.csv','outputs/submission/20261207T212648Z/event_study_coefficients.csv'])
(OUT/f'presentation_build_v{args.version}.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2))
