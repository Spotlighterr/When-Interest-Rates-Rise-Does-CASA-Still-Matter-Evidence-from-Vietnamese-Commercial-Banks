"""Recover weak OCR labels, then cross-check actual extracted stock amounts.

No amount is reconstructed from a ratio. Wider label matching creates candidates
only. Acceptance requires agreement of two independently supplied vendor ratios
with the actual PDF cells and the vendor's reported nonterm balance. Gross loans
must also reconcile to net loans plus the explicitly reported loss allowance.
Numeric cross-checks are distinct from manual page review or CASA-scope approval.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
import importlib.util
import json

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('local',ROOT/'code/67_extract_local_table_columns.py')
local=importlib.util.module_from_spec(spec);spec.loader.exec_module(local)
original_classify=local.locate.classify


def broad_classify(label):
    # Broaden text-label recognition only, never numeric strings.
    if len(label)>95:return original_classify(label)
    if local.locate.score(label,['du phong rui ro cho vay khach hang'])>=.70:return 'loan_loss_allowance'
    if local.locate.score(label,['tong tai san','tong tai san co','tong cong tai san'])>=.64:return 'total_assets'
    if local.locate.score(label,['tien gui cua khach hang','tien gui khach hang'])>=.65:return 'customer_deposits'
    if local.locate.score(label,['cho vay khach hang'])>=.70:return 'loan_balance_requires_gross_net_review'
    return original_classify(label)


def worker(source):
    local.locate.classify=broad_classify
    local.collect.locate.classify=broad_classify
    return local.worker(source)


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'outputs/public_gap_collection'/stamp;out.mkdir(parents=True)
    sources=[r for r in local.collect.read(ROOT/'data/processed/public_native_source_coverage_v1.csv') if r['bank'] in local.collect.BANKS]
    vendor_path=max((ROOT/'outputs/vendor_intake').glob('*/staged_21_bank_panel.csv'),key=lambda p:p.stat().st_mtime)
    vendor={(r['bank'],r['period']):r for r in local.collect.read(vendor_path)}
    results=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(worker,s) for s in sources]):
            results.append(f.result())
            if len(results)%50==0:print(f'{len(results)}/{len(sources)} cross-source stock checks',flush=True)
    accepted=[];checks=[];allfacts=[];loans=[]
    for r in results:
        v=vendor.get((r['bank'],r['period']),{})
        facts=r['facts'];allfacts.extend(facts)
        assets=[f for f in facts if f['variable']=='total_assets' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        deps=[f for f in facts if f['variable']=='customer_deposits' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        dd=float(v['reported_nonterm_deposits_mn']) if v.get('reported_nonterm_deposits_mn') else None
        casa=float(v['vendor_casa_ratio']) if v.get('vendor_casa_ratio') else None
        da=float(v['vendor_deposits_assets_ratio']) if v.get('vendor_deposits_assets_ratio') else None
        matched=[]
        for a in assets:
            for d in deps:
                ratio=d['candidate_value_mn']/a['candidate_value_mn']
                pass_da=da is not None and abs(ratio-da)<=.000055
                pass_casa=dd is not None and casa is not None and abs(dd/d['candidate_value_mn']-casa)<=.000055
                identity=any(f['variable']=='total_liabilities_equity' and f['candidate_value_mn'] and abs(f['candidate_value_mn']-a['candidate_value_mn'])<=2 for f in facts)
                checks.append(dict(bank=r['bank'],period=r['period'],source_id=r['source_id'],asset_page=a['pdf_page'],deposits_page=d['pdf_page'],assets_mn=a['candidate_value_mn'],customer_deposits_mn=d['candidate_value_mn'],calculated_deposit_asset_ratio=ratio,vendor_ratio=da,ratio_agrees_with_rounding=pass_da,nonterm_casa_check_passes=pass_casa,asset_liability_identity_passes=identity,status='TWO_VENDOR_RELATIONSHIPS_MATCH' if pass_da and pass_casa else 'REVIEW_PENDING'))
                if pass_da and pass_casa:matched.append((a,d,identity))
        distinct={(a['candidate_value_mn'],d['candidate_value_mn']) for a,d,i in matched}
        if len(distinct)==1:
            a,d,identity=matched[0]
            for f,var in [(a,'total_assets_mn'),(d,'customer_deposits_mn')]:
                accepted.append(dict(f,variable=var,numeric_verification='TWO_CROSS_SOURCE_RELATIONSHIPS_PASSED',asset_liability_identity_passes=identity,manually_reviewed=False,main_casa_definition_approved=False,status='NUMERIC_CROSSCHECK_PASSED_SCOPE_AND_PAGE_REVIEW_SEPARATE'))
        gross=[f for f in facts if f['variable']=='loan_balance_requires_gross_net_review' and f['candidate_value_mn'] and f['candidate_value_mn']>0]
        allowances=[f for f in facts if f['variable']=='loan_loss_allowance' and f['candidate_value_mn'] and f['candidate_value_mn']<0]
        matches=[]
        for g in gross:
            for n in gross:
                for a in allowances:
                    if g['pdf_page']==n['pdf_page']==a['pdf_page'] and g['unit']==n['unit']==a['unit'] and g['candidate_value_mn']>n['candidate_value_mn']>0 and abs(g['candidate_value_mn']+a['candidate_value_mn']-n['candidate_value_mn'])<=2:
                        matches.append((g,n,a))
        if len({g['candidate_value_mn'] for g,n,a in matches})==1:
            g,n,a=matches[0]
            loans.append(dict(g,variable='gross_loans_mn',net_loans_mn=n['candidate_value_mn'],loan_allowance_mn=a['candidate_value_mn'],reconciliation_residual_mn=g['candidate_value_mn']+a['candidate_value_mn']-n['candidate_value_mn'],status='GROSS_NET_ALLOWANCE_IDENTITY_PASSED_PAGE_REVIEW_PENDING'))
    local.collect.write(out/'public_statement_cell_candidates.csv',allfacts)
    local.collect.write(out/'independent_ratio_checks.csv',checks)
    local.collect.write(out/'cross_source_numeric_stock_checks.csv',accepted)
    local.collect.write(out/'gross_net_loan_checks.csv',loans)
    summary=dict(output=out.relative_to(ROOT).as_posix(),reports_inspected=len(results),candidate_cells=len(allfacts),two_relation_stock_pairs=len(accepted)//2,stock_pairs_with_additional_balance_identity=sum(bool(f['asset_liability_identity_passes']) for f in accepted)//2,gross_net_loan_pairs=len(loans),inferred_amounts=0,manually_verified_new_values=0,main_panel_automatically_changed=False)
    (out/'collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
