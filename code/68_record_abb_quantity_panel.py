"""Transcribe all 20 ABB customer-deposit notes actually reviewed as images.

Raw aggregates and components stay separate. Sum only explicit components when
the 2024 reports omit a subtotal. Preserve rounding residuals instead of fixing.
"""
from pathlib import Path
import csv
import json
from transcription import record_images

ROOT=Path(__file__).resolve().parents[1]
# Period, PDF page, printed page, note, nonterm, customer total, term, special, margin.
DATA=[
('2020Q1',19,'18','9',7934900,66429209,58176690,21603,296015),
('2020Q2',55,'53','18',8889696,69903886,60699529,22887,291774),
('2020Q3',20,'NOT_VISIBLE_IN_REVIEW','9',9283760,72280303,62617856,22587,356100),
('2020Q4',54,'52','19',12498186,72508223,59138174,484192,387671),
('2021Q1',20,'19','9',10820767,71999837,59956223,896413,326433),
('2021Q2',55,'53','19',11363432,67136580,54580336,868716,324096),
('2021Q3',20,'NOT_VISIBLE_IN_REVIEW','9',12730638,67053917,53111643,846480,365156),
('2021Q4',54,'52','19',11075462,67839732,56251538,71657,441075),
('2022Q1',20,'NOT_VISIBLE_IN_REVIEW','9',12825274,71321893,58014850,107306,374464),
('2022Q2',54,'52','19',12238589,73707270,61044219,51894,372568),
('2022Q3',20,'NOT_VISIBLE_IN_REVIEW','9',12705249,74747519,61631785,12059,398425),
('2022Q4',54,'52','19',9991258,84124615,73430177,232062,471118),
('2023Q1',20,'NOT_VISIBLE_IN_REVIEW','9',6948846,75429560,68123013,10302,347400),
('2023Q2',52,'50','19',8760452,87481537,78412232,9370,299483),
('2023Q3',20,'NOT_VISIBLE_IN_REVIEW','9',7986963,92839194,84532949,43267,276015),
('2023Q4',52,'50','19',11237895,100034291,88433155,11845,351396),
('2024Q1',20,'NOT_VISIBLE_IN_REVIEW','9',10557174,83524474,72654511,9258,303531),
('2024Q2',52,'51','8',None,85515818,None,None,None),
('2024Q3',20,'NOT_VISIBLE_IN_REVIEW','9',10035530,91089556,80700530,32312,321184),
('2024Q4',56,'55','NUMBER_REVIEW_PENDING: customer-deposit note',None,90719121,None,None,None),
]
NARROW={
'2020Q2':[8374325,514117,151,1103], '2020Q4':[11911176,585699,193,1118],
'2021Q2':[10723457,638635,164,1176], '2021Q4':[10598128,476030,159,1145],
'2022Q2':[11552861,684404,156,1168], '2022Q4':[8981363,1008404,85,1406],
'2023Q2':[7936444,822493,85,1430], '2023Q4':[10532468,704952,85,390],
'2024Q2':[8137056,1065985,85,68], '2024Q4':[10118614,877295,23,68],
}
COMPONENTS={
'2024Q2':dict(term_account_vnd_mn=33737340,term_account_fx_mn=1263,term_savings_vnd_mn=42094777,term_savings_fx_mn=162084,special_vnd_mn=8054,special_fx_mn=789,margin_vnd_mn=307972,margin_fx_mn=345),
'2024Q4':dict(term_account_vnd_mn=42627743,term_account_fx_mn=2096,term_savings_vnd_mn=36519286,term_savings_fx_mn=144748,special_vnd_mn=12579,special_fx_mn=154,margin_vnd_mn=416501,margin_fx_mn=14),
}


def main():
    with (ROOT/'data/processed/public_native_source_coverage_v1.csv').open(encoding='utf-8-sig') as f:
        sources={r['period']:r for r in csv.DictReader(f) if r['bank']=='ABB'}
    panel=[];raw=[]
    for period,page,printed,note,nonterm,total,term,special,margin in DATA:
        source=sources[period];sid=source['source_id']
        amounts=dict(customer_deposits_mn=total)
        if nonterm is not None:
            amounts.update(reported_nonterm_deposits_mn=nonterm,term_deposits_mn=term,special_deposits_mn=special,margin_deposits_mn=margin)
        if period in NARROW:
            amounts.update(zip(['demand_account_vnd_mn','demand_account_fx_mn','nonterm_savings_vnd_mn','nonterm_savings_fx_mn'],NARROW[period]))
        amounts.update(COMPONENTS.get(period,{}))
        labels={
          'customer_deposits_mn':'Tiền gửi của khách hàng: tổng',
          'reported_nonterm_deposits_mn':'Tiền gửi không kỳ hạn: tổng được báo cáo',
          'term_deposits_mn':'Tiền gửi có kỳ hạn: tổng được báo cáo',
          'special_deposits_mn':'Tiền gửi vốn chuyên dùng', 'margin_deposits_mn':'Tiền gửi ký quỹ',
          'demand_account_vnd_mn':'Tiền gửi không kỳ hạn bằng VND',
          'demand_account_fx_mn':'Tiền gửi không kỳ hạn bằng ngoại tệ',
          'nonterm_savings_vnd_mn':'Tiền gửi tiết kiệm không kỳ hạn bằng VND',
          'nonterm_savings_fx_mn':'Tiền gửi tiết kiệm không kỳ hạn bằng ngoại tệ',
          'term_account_vnd_mn':'Tiền gửi có kỳ hạn bằng VND',
          'term_account_fx_mn':'Tiền gửi có kỳ hạn bằng ngoại tệ',
          'term_savings_vnd_mn':'Tiền gửi tiết kiệm có kỳ hạn bằng VND',
          'term_savings_fx_mn':'Tiền gửi tiết kiệm có kỳ hạn bằng ngoại tệ',
          'special_vnd_mn':'Tiền gửi vốn chuyên dùng bằng VND','special_fx_mn':'Tiền gửi vốn chuyên dùng bằng ngoại tệ',
          'margin_vnd_mn':'Tiền gửi ký quỹ bằng VND','margin_fx_mn':'Tiền gửi ký quỹ bằng ngoại tệ'}
        specs=[(k,f'{v:,}',labels[k],page,printed,note) for k,v in amounts.items()]
        stem=f'ABB_full_quantity_{period}'+('_corrected_v2' if period=='2024Q2' else '')
        rr=record_images(sid,specs,stem)
        raw.extend(rr)
        narrow=sum(NARROW[period][:2]) if period in NARROW else None
        savings=sum(NARROW[period][2:]) if period in NARROW else None
        if nonterm is None:
            nonterm=narrow+savings
            c=COMPONENTS[period]
            term=sum(c[k] for k in c if k.startswith('term_'))
            special=c['special_vnd_mn']+c['special_fx_mn'];margin=c['margin_vnd_mn']+c['margin_fx_mn']
            transform='sum four explicitly reported nonterm components; no imputation'
        else:
            transform='use reported aggregate; no transformation'
            if period in NARROW:assert abs(nonterm-narrow-savings)<=1
        residual=total-(nonterm+term+special+margin)
        assert abs(residual)<=2,(period,residual)
        panel.append(dict(bank='ABB',period=period,year=int(period[:4]),quarter=int(period[-1]),
            report_scope='consolidated',broad_nonterm_deposits_mn=nonterm,customer_deposits_mn=total,
            term_deposits_mn=term,special_deposits_mn=special,margin_deposits_mn=margin,
            narrow_demand_account_mn=narrow,nonterm_savings_mn=savings,
            broad_casa_ratio=nonterm/total,reported_component_rounding_residual_mn=residual,
            transformation=transform,source_id=sid,source_url=source['source_url'],report_sha256=source['report_sha256'],
            pdf_page=page,printed_page=printed,note=note,unit='VND million',
            status='AMOUNTS_VISUALLY_VERIFIED_REPORTED_AGGREGATE_OR_EXPLICIT_COMPONENT_SUM',
            scope_definition_note='Reported nonterm aggregate retained where savings not separately disclosed; narrow/savings distinction retained when explicit. Publication-date gaps remain in raw audit.'))
    assert len(panel)==20 and len({r['period'] for r in panel})==20
    target=ROOT/'data/processed/ABB_broad_quantity_panel_2020_2024_v1.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(panel[0]));w.writeheader();w.writerows(panel)
    baseline=sum(r['broad_casa_ratio'] for r in panel if r['year']==2020)/4
    supersession=dict(rejected_extract='data/raw/extracts/ABB_full_quantity_2024Q2_transcription_v1.csv',replacement_extract='data/raw/extracts/ABB_full_quantity_2024Q2_corrected_v2_transcription_v1.csv',variable='term_account_vnd_mn',rejected_value_mn=33377340,correct_source_value_mn=33737340,reason='Human transcription digit-order error caught by component-total assertion; re-read original page in enlarged image. Neither source PDF nor vendor data was wrong.',evidence='outputs/source_review/ABB/ABB_2024Q2_numbers_zoom.png',main_panel_ever_used_rejected_extract=False)
    (ROOT/'data/processed/ABB_2024Q2_extract_supersession_v1.json').write_text(json.dumps(supersession,indent=2),encoding='utf-8')
    summary=dict(bank='ABB',observed_quarters=20,visually_verified_raw_values=len(raw),baseline_2020_quarters=4,baseline_2020_broad_casa=baseline,derived_subtotals_only_for=['2024Q2','2024Q4'],zero_imputed_values=0,max_abs_component_rounding_residual_mn=max(abs(r['reported_component_rounding_residual_mn']) for r in panel),retracted_draft_extract=supersession['rejected_extract'])
    (ROOT/'data/processed/ABB_broad_quantity_audit_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
