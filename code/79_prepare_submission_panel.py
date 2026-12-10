"""Freeze available reported observations for the 7 December submission run.

Provider COF TTM is retained as a broad funding-cost proxy, never renamed a
customer-only quarterly deposit rate. NB121 is an operational reported series,
not proof of complete non-term savings coverage in every bank.
"""
from pathlib import Path
from datetime import datetime,timezone
import csv,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def number(x):return float(x) if x not in ('',None) else None
def main():
    source=max(ROOT.glob('outputs/vendor_intake/*/collected_21_bank_panel_v1.csv'),key=lambda p:p.stat().st_mtime)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=ROOT/'data/processed/vendor'/('submission_'+stamp);out.mkdir(parents=True)
    rows=read(source);records=[];eligibility=[]
    for bank in sorted({r['bank'] for r in rows}):
        rr=[r for r in rows if r['bank']==bank]
        base=[number(r['vendor_casa_ratio']) for r in rr if r['year']=='2020' and r['vendor_casa_ratio']!='']
        alt=[number(r['vendor_casa_ratio']) for r in rr if r['year']=='2021' and r['vendor_casa_ratio']!='']
        eligible=len(base)>=3
        eligibility.append(dict(bank=bank,baseline_2020_observed=len(base),eligible=eligible,reason='At least three nonquarantined 2020 CASA quarters' if eligible else 'Insufficient nonquarantined 2020 CASA quarters; no exposure imputed'))
        for r in rr:
            item=dict(bank=bank,year=int(r['year']),quarter=int(r['quarter']),period=r['period'],
                reported_nonterm_deposits_mn=r['reported_nonterm_deposits_mn'],
                reported_casa_pct=100*number(r['vendor_casa_ratio']) if r['vendor_casa_ratio'] else '',
                cof_ttm_pct=100*number(r['vendor_cof_ttm_ratio']) if r['vendor_cof_ttm_ratio'] else '',
                equity_assets_pct=100*number(r['vendor_equity_assets_ratio']) if r['vendor_equity_assets_ratio'] else '',
                pre_casa2020_pct=100*sum(base)/len(base) if eligible else '',
                exposure_2021_pct=100*sum(alt)/len(alt) if len(alt)>=3 else '',
                baseline_2020_n=len(base),eligible_main=eligible,
                deposit_expense_quarter_mn=r['deposit_expense_quarter_mn'],expense_scope=r['expense_scope'],
                nonterm_definition_status='PROVIDER_REPORTED_NB121; BROAD_SAVINGS_COVERAGE_NOT_UNIFORMLY_VERIFIED',
                cost_definition='PROVIDER_RT0287_TTM_AVERAGE_FUNDING_COST_PROXY; NOT_QUARTER_CUSTOMER_DEPOSIT_RATE')
            for v in ['customer_deposits_mn','total_assets_mn','gross_loans_mn','interbank_deposits_mn']:
                item[v]=r[v] or r['secondary_'+v]
                item[v+'_origin']=r[v+'_quality'] if r[v] else 'PUBLIC_AGGREGATOR_REPORTED_SCOPE_NOT_STATED; CONTROL_SENSITIVITY_ONLY'
                if 'SCOPE_EQUIVALENCE_PENDING' in item[v+'_origin']:
                    item[v]='';item[v+'_origin']+='; EXCLUDED_FROM_CONTROL_INPUT'
            records.append(item)
    assert len(records)==504 and len({(r['bank'],r['period']) for r in records})==504
    mainrows=[r for r in records if r['eligible_main'] and 2021<=r['year']<=2024]
    assert len(mainrows)==320
    assert all(r['cof_ttm_pct']!='' and r['reported_nonterm_deposits_mn']!='' and r['reported_casa_pct']!='' for r in mainrows)
    write(out/'analysis_input.csv',records);write(out/'sample_eligibility.csv',eligibility)
    dictionary=[
      dict(variable='cof_ttm_pct',definition='FiinPro RT0287 Chi phi tai chinh trung binh (TTM), broad provider funding-cost measure',unit='percentage points; 100 times original stored fraction',source='Workbook20; original_cell_audit.csv coordinates and hashes',limitation='Overlapping four-quarter measure; formula components not independently replicated; not a realized customer-only quarterly deposit rate'),
      dict(variable='reported_nonterm_deposits_mn',definition='Provider NB121 reported non-term customer deposit line',unit='VND million',source='Workbook14; duplicates15/16 not additional observations',limitation='Not universally identical to total non-term savings-inclusive CASA; known ACB split, other classification differences'),
      dict(variable='reported_casa_pct',definition='Provider RT0295 reported CASA ratio',unit='percentage points',source='Workbook19; zero CASA observations quarantined before eligibility',limitation='Bank/provider reporting definitions may differ; main exposure is a proxy for preferred broad concept'),
      dict(variable='pre_casa2020_pct',definition='Mean nonquarantined reported CASA in 2020; at least3 quarters',unit='percentage points',source='Computed from observed ratio cells',limitation='Fixed exposure associated with depositor composition; no causal assignment'),
      dict(variable='deposit_expense_quarter_mn',definition='Supplementary observed or sameyear adjacent-YTD-derived deposit expense',unit='VND million',source='Collected-cell provenance and immutable manual extracts',limitation='Unknown/customer/all-deposit scope kept separate; no pooled customer-only rate'),
      dict(variable='balance_controls',definition='Observed balance-sheet amounts used only in controlled sensitivity models',unit='VND million',source='Primary reviewed PDF or separately labelled public aggregator',limitation='Some secondary scope metadata incomplete; explicitly qualified bank-only cells excluded'),
    ]
    write(out/'data_dictionary.csv',dictionary)
    summary=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),input_source=source.relative_to(ROOT).as_posix(),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),output=out.relative_to(ROOT).as_posix(),collection_banks=21,main_banks=20,main_observations=320,main_years='2021-2024',baseline_year=2020,excluded_main_banks=[r['bank'] for r in eligibility if not r['eligible']],agribank_excluded_by_user=True,cost_proxy_explicit=True,preferred_broad_quantity_concept_not_uniformly_observed=True,no_imputation=True)
    (out/'freeze_manifest.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
