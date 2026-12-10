"""Combine a review package without promoting machine candidates to main data."""
from pathlib import Path
from datetime import datetime,timezone
import csv
import hashlib
import json
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
BANKS='ABB ACB BID BVB CTG EIB HDB LPB MBB MSB NAB OCB SHB SSB STB TCB TPB VAB VCB VIB VPB'.split()
STOCKS=['customer_deposits_mn','total_assets_mn','gross_loans_mn','interbank_deposits_mn']


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def write(path,rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'outputs/vendor_intake'/stamp;out.mkdir(parents=True)
    vendor_file=max((ROOT/'outputs/vendor_intake').glob('*/staged_21_bank_panel.csv'),key=lambda p:p.stat().st_mtime)
    public_file=max((ROOT/'outputs/public_gap_collection').glob('*/public_statement_cell_candidates.csv'),key=lambda p:p.stat().st_mtime)
    checks=read(public_file.parent/'independent_ratio_checks.csv')
    cells=read(public_file)
    panel=read(vendor_file)
    by={(r['bank'],r['period']):r for r in panel}
    for r in panel:
        for v in STOCKS:r['public_verified_'+v]=''
        for v in ('assets','customer_deposits'):r['machine_candidate_'+v+'_mn']=''
        r['public_verified_q3_expense_mn']=''
    pilot=read(ROOT/'data/processed/pilot_bank_quarter_input_v6.csv')
    for r in pilot:
        key=(r['bank_code'],f'{r["year"]}Q{r["quarter"]}')
        if key in by:
            for v in STOCKS:by[key]['public_verified_'+v]=r.get(v,'')
    verified=[]
    for file in sorted((ROOT/'data/processed').glob('*gap_review*pilot_values_v1.csv')):
        for r in read(file):
            verified.append(r)
            key=(r['bank'],r['period'])
            if key in by and r['variable'] in STOCKS:
                # Keep VAB source contradiction explicit; do not overwrite old observations.
                assert not by[key]['public_verified_'+r['variable']]
                by[key]['public_verified_'+r['variable']]=r['value_vnd_mn']
    flows=read(ROOT/'data/processed/public_gap_verified_flows_20261207_v1.csv')
    for r in flows:by[r['bank'],r['period']]['public_verified_q3_expense_mn']=r['value_vnd_mn']
    pairs={}
    for r in checks:
        if r['ratio_agrees_with_rounding']=='True':pairs.setdefault((r['bank'],r['period']),[]).append(r)
    ambiguous=[]
    for key,group in pairs.items():
        distinct={(r['assets_mn'],r['customer_deposits_mn']) for r in group}
        if len(distinct)!=1:
            ambiguous.append(dict(bank=key[0],period=key[1],pairs=len(distinct)));continue
        assets,deposits=next(iter(distinct))
        by[key]['machine_candidate_assets_mn']=assets
        by[key]['machine_candidate_customer_deposits_mn']=deposits
    coverage=[]
    for bank in BANKS:
        rr=[r for r in panel if r['bank']==bank]
        baseline=sum(bool(r['vendor_casa_ratio']) for r in rr if r['year']=='2020')
        coverage.append(dict(bank=bank,quarter_slots=24,
            nonterm_vendor=sum(bool(r['reported_nonterm_deposits_mn']) for r in rr),
            casa_vendor_after_zero_quarantine=sum(bool(r['vendor_casa_ratio']) for r in rr),
            cof_vendor_ttm=sum(bool(r['vendor_cof_ttm_ratio']) for r in rr),
            vendor_2020_casa_quarters=baseline,
            minimum_baseline_count_met=baseline>=3,
            public_verified_assets=sum(bool(r['public_verified_total_assets_mn']) for r in rr),
            public_verified_customer_deposits=sum(bool(r['public_verified_customer_deposits_mn']) for r in rr),
            machine_balance_pair_candidates=sum(bool(r['machine_candidate_assets_mn']) for r in rr),
            final_main_panel_status='NOT_APPROVED_DEFINITION_SCOPE_AND_COVERAGE_REVIEW'))
    queue=[]
    for r in panel:
        for v in STOCKS:
            if not r['public_verified_'+v]:
                queue.append(dict(bank=r['bank'],period=r['period'],variable=v,
                    status='MACHINE_RATIO_MATCH_AWAITING_PAGE_REVIEW' if v in ('customer_deposits_mn','total_assets_mn') and r['machine_candidate_assets_mn'] else 'SOURCE_TABLE_REVIEW_PENDING',
                    missing_is_zero=False))
        if not r['public_verified_q3_expense_mn']:
            queue.append(dict(bank=r['bank'],period=r['period'],variable='deposit_expense_quarter_mn',
                status='PRIOR_PILOT_OR_SOURCE_NOTE_SCOPE_FLOW_REVIEW_PENDING',missing_is_zero=False))
    assert len(panel)==504 and len(by)==504 and set(r['bank'] for r in panel)==set(BANKS)
    for inv in (ROOT/'outputs/vendor_intake').glob('*/file_inventory.csv'):
        for r in read(inv):assert hashlib.sha256((ROOT/'fiinpro'/r['file']).read_bytes()).hexdigest()==r['sha256']
    write(out/'combined_review_panel_21_banks.csv',panel)
    write(out/'coverage_21_banks.csv',coverage)
    write(out/'remaining_public_verification_queue.csv',queue)
    write(out/'new_visually_verified_public_values.csv',verified)
    registry=read(ROOT/'data/bank_collection_registry_v4.csv')
    for r in registry:
        if r['bank_code']=='AGRB':
            r['collection_included']='no';r['final_panel_inclusion']='EXCLUDED_USER_DECISION_2026-12-07'
            r['notes']+='; User explicitly excluded Agribank on 2026-12-07; preserve historical raw files.'
    registry_path=ROOT/'data/bank_collection_registry_v5.csv'
    if not registry_path.exists():write(registry_path,registry)
    else:assert read(registry_path)==registry
    assert sum(r['collection_included']=='yes' for r in registry)==21
    summary=dict(output=out.relative_to(ROOT).as_posix(),sample_banks=21,excluded_by_user=['AGRB'],
        bank_quarter_slots=504,new_visually_verified_raw_values=len(verified),
        new_derived_quarter_expenses=len(flows),
        public_balance_pairs_independently_matched=len(pairs),ambiguous_pair_keys=ambiguous,
        machine_pairs_not_promoted_to_verified=True,
        verified_control_counts={v:sum(bool(r['public_verified_'+v]) for r in panel) for v in STOCKS},
        vendor_baseline_count_gate_banks=sum(r['minimum_baseline_count_met'] for r in coverage),
        model_run=False,original_fiinpro_files_unchanged=True,
        source_candidate_file=public_file.relative_to(ROOT).as_posix())
    book=openpyxl.Workbook();book.remove(book.active)
    overview=[dict(item=k,value=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in summary.items()]
    notes=[dict(item='Main dataset',value='Review staging only. Vendor CASA definition and expense scope remain unresolved.'),
        dict(item='Machine cells',value='OCR/native candidates may include unrelated tables, comparative columns or related-party subcategories. No automatic promotion.'),
        dict(item='VAB 2021Q1',value='Vendor CASA zero contradicted by reported nonterm components. Note printed total differs from balance sheet/component sum by VND 1000 million. Preserve both.'),
        dict(item='Units',value='Amounts in panel monetary columns: VND million. Ratios: fractions, not percentage points.'),
        dict(item='Expense queue',value='This queue also contains prior pilot periods; consult existing verified extracts before collecting again.'),
        dict(item='Publication dates',value='Missing dates remain unknown; do not substitute report dates or download dates.'),
        dict(item='CASA',value='Bank-export nonterm balances are not automatically certified as the approved broad nonterm numerator.'),
        dict(item='Licensed files',value='Local licensed vendor inputs and combined output excluded from Git.')]
    for title,rows in [('Read_me',notes),('Summary',overview),('Coverage',coverage),('Panel_staging',panel),('Verified_public',verified),('Derived_Q3',flows),('Public_candidates',cells),('Verification_queue',queue)]:
        sheet=book.create_sheet(title);keys=list(dict.fromkeys(k for r in rows for k in r));sheet.append(keys)
        for r in rows:sheet.append([r.get(k) for k in keys])
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for col in sheet.iter_cols(min_row=1,max_row=1):sheet.column_dimensions[col[0].column_letter].width=25
    book.save(out/'CASA_21_Bank_Data_Review_2026-12-07.xlsx')
    check=openpyxl.load_workbook(out/'CASA_21_Bank_Data_Review_2026-12-07.xlsx',read_only=True)
    assert check['Panel_staging'].max_row==505 and check['Coverage'].max_row==22
    (out/'collection_review_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
