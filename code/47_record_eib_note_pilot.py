"""Retain image-checked Eximbank pilot values and an observed classification bridge.

The broader quarterly nonterm category is not silently substituted for the main
demand-account definition. Standalone quarter expense is not treated as 9M YTD.
"""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]


def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    rows=[]
    def add(sid,period,page,printed,note,values,basis='quarter_end_stock'):
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png'
        assert image.exists()
        assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
        for variable,value,label in values:
            rows.append(dict(bank='EIB',period=period,source_report_period=meta['period'],report_scope='consolidated',
                variable=variable,raw_value=str(value),raw_unit='VND million',raw_source_label=label,flow_basis=basis,
                expense_scope='unknown' if 'expense' in variable else '',source_id=sid,report_title=meta['report_title'],
                source_column='current' if period==meta['period'] else 'prior-year comparative',
                publication_date=meta['publication_date'],publication_date_status='OFFICIAL_CMS_CANDIDATE_NOT_INDEPENDENTLY_VERIFIED',
                publication_date_evidence=meta['publication_date_evidence'],note=note,printed_page=printed,pdf_page=page,
                source_url=meta['source_url'],report_sha256=meta['sha256'],reviewed_image=image.relative_to(ROOT).as_posix(),
                reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
                extraction_date_utc=datetime.now(timezone.utc).isoformat(),extraction_method='manual visual check of original PDF page image',
                transformation='none',verification_status='VALUE_VERIFIED_NUMERATOR_AND_EXPENSE_SCOPE_REVIEW_PENDING'))
    def aggregate(sid,period,page,printed,values):
        fields=['reported_nonterm_total_mn','reported_nonterm_vnd_mn','reported_nonterm_fx_mn','reported_term_total_mn',
                'special_mn','margin_mn','customer_total_mn']
        labels=['Tien gui khong ky han - quarterly aggregate','Tien gui khong ky han bang VND - quarterly aggregate',
                'Tien gui khong ky han bang ngoai te - quarterly aggregate','Tien gui co ky han - quarterly aggregate',
                'Tien gui von chuyen dung','Tien gui ky quy','Tong tien gui cua khach hang']
        add(sid,period,page,printed,'9',list(zip(fields,values,labels)))
    aggregate('EIB_2020Q1_OFFICIAL_QUARTER','2020Q1',24,17,
              [14985886,12140676,2845210,113300907,363857,457403,129108053])
    add('EIB_2020Q1_OFFICIAL_QUARTER','2020Q1',28,21,'15',
        [('deposit_expense_quarter_mn',2085272,'Tra lai tien gui; column Quy I/2020')],'standalone_quarter')
    reviewed_fields=['reported_nonterm_total_mn','demand_account_vnd_mn','demand_account_fx_mn',
        'nonterm_savings_vnd_mn','nonterm_savings_fx_mn','reported_term_total_mn','term_account_vnd_mn','term_account_fx_mn',
        'term_savings_vnd_mn','term_savings_fx_mn','special_mn','special_vnd_mn','special_fx_mn',
        'margin_mn','margin_vnd_mn','margin_fx_mn','customer_total_mn']
    reviewed_values=[21574018,17013406,4280172,6846,273594,119001984,44367605,335871,71972169,2326339,
        329849,316133,13716,588909,543094,45815,141494760]
    add('EIB_2022Q2_OFFICIAL_HALFYEAR','2022Q2',49,46,'16.1',
        [(k,v,k+'; separately disclosed nonterm savings retained') for k,v in zip(reviewed_fields,reviewed_values)])
    add('EIB_2022Q2_OFFICIAL_HALFYEAR','2022Q2',49,46,'16.2',[
        ('organization_customer_deposits_mn',50371670,'Tien gui cua to chuc kinh te; bank-defined group'),
        ('individual_customer_deposits_mn',91123090,'Tien gui cua ca nhan')])
    add('EIB_2022Q2_OFFICIAL_HALFYEAR','2022Q2',56,53,'22',
        [('deposit_expense_ytd_mn',2956678,'Tra lai tien gui; six-month column')],'ytd_6m')
    bridge_fields=['reported_nonterm_total_mn','demand_account_vnd_mn','demand_account_fx_mn',
        'nonterm_savings_vnd_mn','nonterm_savings_fx_mn','reported_term_total_mn','special_mn','margin_mn','customer_total_mn']
    bridge_values=[20526786,16883587,3394503,4829,243867,115677221,540906,628878,137373791]
    add('EIB_2022Q2_OFFICIAL_HALFYEAR','2021Q4',49,46,'16.1',[(k,v,k+'; prior-year comparative') for k,v in zip(bridge_fields,bridge_values)])
    aggregate('EIB_2022Q3_OFFICIAL_QUARTER','2022Q3',25,18,
              [21976131,17197204,4778927,121938420,823465,522749,145260765])
    aggregate('EIB_2022Q3_OFFICIAL_QUARTER','2021Q4',25,18,
              [20526786,16888416,3638370,115677221,540906,628878,137373791])
    add('EIB_2022Q3_OFFICIAL_QUARTER','2022Q3',29,22,'15',
        [('deposit_expense_quarter_mn',1645146,'Tra lai tien gui; column Quy III/2022, NOT 9M YTD')],'standalone_quarter')
    fields=['demand_account_vnd_mn','demand_account_fx_mn','term_account_vnd_mn','term_account_fx_mn',
        'all_savings_vnd_mn','all_savings_fx_mn','margin_vnd_mn','margin_fx_mn','special_vnd_mn','special_fx_mn','customer_total_mn']
    add('EIB_2024Q4_OFFICIAL_ANNUAL','2024Q4',50,47,'15.1',[(k,v,k+'; savings not split into term/nonterm here') for k,v in zip(fields,
        [18619471,4080000,59271830,259138,76796639,6400654,1322675,30067,654731,12439,167447644])])
    add('EIB_2024Q4_OFFICIAL_ANNUAL','2024Q4',50,47,'15.2',[
        ('individual_customer_deposits_mn',113519746,'Tien gui cua ca nhan')])
    add('EIB_2024Q4_OFFICIAL_ANNUAL','2024Q4',56,53,'21',
        [('deposit_expense_annual_mn',6973403,'Chi phi lai tien gui; annual 2024')],'annual_total')
    add('EIB_2024Q4_OFFICIAL_ANNUAL','2023Q4',50,47,'15.1',[(k,v,k+'; prior-year comparative') for k,v in zip(fields,
        [19149283,4398601,51365544,257111,76722739,3319497,485459,4274,611599,15061,156329168])])
    add('EIB_2024Q4_OFFICIAL_ANNUAL','2023Q4',56,53,'21',
        [('deposit_expense_annual_mn',10045815,'Chi phi lai tien gui; annual 2023 comparative')],'annual_total')
    folder=ROOT/'data/raw/feasibility';folder.mkdir(exist_ok=True)
    target=folder/'EIB_source_note_review_v1.csv'
    if target.exists():
        old=read(target);keys=['source_id','period','variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[str(r[k]) for k in keys] for r in rows]==[[r[k] for k in keys] for r in old];rows=old
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        target.chmod(0o444)
    result=dict(bank='EIB',image_verified_raw_values=len(rows),merged_into_main_panel=False,
        bridge_period='2021Q4',current_account_only_mn=16883587+3394503,
        nonterm_savings_mn=4829+243867,reported_nonterm_aggregate_mn=20526786,
        observed_bridge_exact=(16883587+3394503+4829+243867==20526786),
        currency_bridges_exact=(16883587+4829==16888416 and 3394503+243867==3638370),
        quarter_2022Q3_deposit_expense_mn=1645146,expense_flow_basis='reported standalone quarter',
        expense_counterparty_scope='unknown',
        main_panel_blocker='Quarterly aggregate includes nonterm savings; current-period split missing for the Q3 note. Do not impute or substitute narrow definition.')
    (ROOT/'data/processed/EIB_feasibility_audit_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
