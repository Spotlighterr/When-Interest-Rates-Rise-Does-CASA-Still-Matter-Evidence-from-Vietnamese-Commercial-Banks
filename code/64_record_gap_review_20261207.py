"""Record values actually read from retained original PDF page images.

Unknown expense counterparties stay unknown. Derive Q3 only from immediately
preceding 6M and 9M cumulative values in the same year, keeping raw YTD intact.
"""
from pathlib import Path
import csv
import json
from transcription import record_images

ROOT=Path(__file__).resolve().parents[1]


def record(sid, page, printed, note, values, stem, publication=''):
    specs=[(var,value,label,page,printed,note) for var,value,label in values]
    return record_images(sid,specs,stem,publication_date=publication,
        publication_status='VERIFIED_FROM_DISCLOSURE_COVER' if publication else 'UNVERIFIED')


def main():
    rows=[]
    definitions=[
      ('VCB_2022Q2_MIRROR_6474cd42c7ab',47,'45','18','VCB_gap_review_2022Q2',[
        ('deposit_expense_ytd_mn','14.507.925','Chi phí lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','183.382','Chi phí lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','525.845','Chi phí lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','18.974','Chi phí khác cho hoạt động tín dụng'),
        ('total_interest_expense_ytd_mn','15.236.126','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('VCB_2022Q3_MIRROR_ac575918ee87',38,'37','17','VCB_gap_review_2022Q3',[
        ('deposit_expense_ytd_mn','(23.008.100)','Trả lãi tiền gửi'),
        ('interbank_deposit_borrowing_expense_ytd_mn','(321.516)','Trả lãi tiền gửi và vay các tổ chức tín dụng khác'),
        ('issued_paper_interest_expense_ytd_mn','(775.621)','Trả lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','(36.366)','Chi phí khác cho hoạt động tín dụng'),
        ('total_interest_expense_ytd_mn','(24.141.603)','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('CTG_2022Q2_MIRROR_dca7634916f7',42,'39','21','CTG_gap_review_2022Q2',[
        ('deposit_expense_ytd_mn','21.739.446','Trả lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','984.135','Trả lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','1.664.096','Trả lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','644.848','Chi phí hoạt động tín dụng khác'),
        ('total_interest_expense_ytd_mn','25.032.525','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('CTG_2022Q3_MIRROR_1a01abd6c70a',50,'48','15','CTG_gap_review_2022Q3',[
        ('deposit_expense_ytd_mn','33.551.300','Trả lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','1.994.704','Trả lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','2.650.366','Trả lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','1.010.498','Chi phí hoạt động tín dụng khác'),
        ('total_interest_expense_ytd_mn','39.206.868','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('SSB_2022Q2_MIRROR_e03531f888c6',51,'49','27','SSB_gap_review_2022Q2',[
        ('deposit_expense_ytd_mn','2.822.782','Chi phí lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','217.250','Chi phí lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','423.036','Chi phí lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','62.549','Chi phí khác cho hoạt động tín dụng'),
        ('total_interest_expense_ytd_mn','3.525.617','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('SSB_2022Q3_MIRROR_a1ee0e310d89',53,'50','22','SSB_gap_review_2022Q3',[
        ('deposit_expense_ytd_mn','4.567.742','Trả lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','333.774','Trả lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','687.924','Trả lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','97.477','Chi phí khác cho hoạt động tín dụng'),
        ('total_interest_expense_ytd_mn','5.686.917','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('ABB_2022Q2_MIRROR_ee60d9419e00',61,'59','27','ABB_gap_review_2022Q2',[
        ('deposit_expense_ytd_mn','1.564.188','Trả lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','43.864','Trả lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','208.723','Trả lãi phát hành giấy tờ có giá'),
        ('total_interest_expense_ytd_mn','1.816.775','Chi phí lãi và các chi phí tương tự: tổng')]),
      ('ABB_2022Q3_MIRROR_f91ecc7090f9',24,'23','15','ABB_gap_review_2022Q3',[
        ('deposit_expense_ytd_mn','2.542.335','Trả lãi tiền gửi'),
        ('loan_interest_expense_ytd_mn','86.249','Trả lãi tiền vay'),
        ('issued_paper_interest_expense_ytd_mn','317.951','Trả lãi phát hành giấy tờ có giá'),
        ('other_interest_expense_ytd_mn','2','Chi phí hoạt động tín dụng khác'),
        ('total_interest_expense_ytd_mn','2.946.537','Chi phí lãi và các chi phí tương tự: tổng')]),
    ]
    for sid,page,printed,note,stem,values in definitions:
        group=record(sid,page,printed,note,values,stem,'2022-08-16' if stem=='CTG_gap_review_2022Q2' else '')
        amounts={r['variable']:int(r['value_vnd_mn']) for r in group}
        assert amounts['total_interest_expense_ytd_mn']==sum(v for k,v in amounts.items() if k!='total_interest_expense_ytd_mn'),stem
        rows.extend(group)
    vab='VAB_2021Q1_MIRROR_14874b9e6017'
    rows+=record(vab,1,'NOT_VISIBLE','Balance sheet',[
        ('total_assets_mn','77,024,981','Tổng tài sản Có'),
        ('gross_loans_mn','50,509,689','Cho vay khách hàng: trước dự phòng'),
        ('net_loans_mn','49,939,151','Cho vay khách hàng: sau dự phòng')],'VAB_gap_review_2021Q1_assets')
    rows+=record(vab,2,'NOT_VISIBLE','Balance sheet V.18 / V.17',[
        ('customer_deposits_mn','63,000,381','Tiền gửi của khách hàng'),
        ('interbank_deposits_mn','4,972,156','Tiền gửi của các TCTD khác')],'VAB_gap_review_2021Q1_liabilities')
    rows+=record(vab,23,'13','16',[
        ('demand_account_vnd_mn','2,921,074','Tiền gửi không kỳ hạn bằng VND'),
        ('demand_account_fx_mn','128,224','Tiền gửi không kỳ hạn bằng vàng, ngoại tệ'),
        ('term_deposits_vnd_mn','59,703,602','Tiền gửi có kỳ hạn bằng VND'),
        ('term_deposits_fx_mn','232,490','Tiền gửi có kỳ hạn bằng vàng, ngoại tệ'),
        ('special_deposits_mn','6','Tiền gửi vốn chuyên dùng'),
        ('margin_deposits_mn','14,985','Tiền gửi ký quỹ'),
        ('customer_deposits_note_total_mn','63,001,381','Tiền gửi của khách hàng: tổng in trong thuyết minh')],'VAB_gap_review_2021Q1_note')
    derived=[]
    for bank in ('ABB','CTG','SSB','VCB'):
        inputs=[r for r in rows if r['bank']==bank and r['variable']=='deposit_expense_ytd_mn']
        by={r['period']:r for r in inputs}
        q2,q3=by['2022Q2'],by['2022Q3']
        assert q2['flow_basis']==q3['flow_basis']=='ytd'
        assert q2['report_scope']==q3['report_scope']=='consolidated'
        value=int(q3['value_vnd_mn'])-int(q2['value_vnd_mn'])
        assert value>0
        derived.append(dict(bank=bank,period='2022Q3',variable='deposit_expense_quarter_mn',
            value_vnd_mn=value,expense_scope='unknown',report_scope='consolidated',
            transformation='9M YTD minus immediately preceding 6M YTD in the same fiscal year',
            source_ids=q3['source_id']+';'+q2['source_id'],
            input_9m_mn=q3['value_vnd_mn'],input_6m_mn=q2['value_vnd_mn'],
            status='VERIFIED_INPUT_VALUES_QUARTER_FLOW_DERIVED_COUNTERPARTY_SCOPE_UNRESOLVED'))
    amounts={r['variable']:int(r['value_vnd_mn']) for r in rows if r['bank']=='VAB'}
    demand=amounts['demand_account_vnd_mn']+amounts['demand_account_fx_mn']
    components=demand+amounts['term_deposits_vnd_mn']+amounts['term_deposits_fx_mn']+amounts['special_deposits_mn']+amounts['margin_deposits_mn']
    assert demand==3049298 and components==amounts['customer_deposits_mn']
    assert amounts['customer_deposits_note_total_mn']-components==1000
    audit=dict(bank='VAB',period='2021Q1',nonterm_component_sum_mn=demand,
        customer_deposits_balance_sheet_mn=amounts['customer_deposits_mn'],
        customer_deposits_note_printed_total_mn=amounts['customer_deposits_note_total_mn'],
        note_total_minus_components_mn=1000,component_sum_agrees_with_balance_sheet=True,
        vendor_zero_casa_rejected=True,recomputed_casa_using_balance_sheet=demand/amounts['customer_deposits_mn'],
        main_panel_admission='REVIEW_REQUIRED_REPORT_INTERNAL_DISCREPANCY',
        raw_values_corrected=False,scope_header_discrepancy='Notes title says consolidated; template code includes RL. Preserve both; no silent resolution.',
        expense_scope_note='VCB 9M note separately labels deposits/borrowing from other credit institutions; other periods require further scope confirmation.',
        basis_evidence='ABB 9M note total 2946537 matches YTD, not standalone-quarter 1129763 on PDF p6; CTG 6M disclosure cover PDF p1 states six months and publication 2022-08-16.')
    target=ROOT/'data/processed/public_gap_verified_flows_20261207_v1.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(derived[0]));w.writeheader();w.writerows(derived)
    (ROOT/'data/processed/public_gap_visual_review_audit_20261207_v1.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print(json.dumps(dict(verified_raw_values=len(rows),derived_quarter_flows=derived,VAB_internal_note_discrepancy_mn=1000),indent=2))


if __name__=='__main__':
    main()
