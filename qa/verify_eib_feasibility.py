"""Independent checks for Eximbank's quarantined source-note pilot."""
from pathlib import Path
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inventory=read(ROOT/'data/EIB_selected_reports_v1.csv')
assert len(inventory)==20 and len({r['period'] for r in inventory})==20
ocr_complete=0
for r in inventory:
    meta=json.loads((ROOT/f"data/raw/metadata/{r['source_id']}.json").read_text(encoding='utf-8'))
    assert meta['source_host_class']=='official_bank'
    assert sha(ROOT/f"data/raw/reports/{r['source_id']}.pdf")==meta['sha256']
    p=ROOT/f"outputs/source_text/{r['source_id']}_ocr_pages.json"
    if p.exists():
        pages=json.loads(p.read_text(encoding='utf-8'));assert len(pages)==meta['pdf_pages'];ocr_complete+=1
raw=read(ROOT/'data/raw/feasibility/EIB_source_note_review_v1.csv')
assert len(raw)==77 and len({(r['source_id'],r['period'],r['variable']) for r in raw})==77
groups={}
for r in raw:
    assert sha(ROOT/r['reviewed_image'])==r['reviewed_image_sha256']
    assert sha(ROOT/f"data/raw/reports/{r['source_id']}.pdf")==r['report_sha256']
    assert r['report_scope']=='consolidated' and r['transformation']=='none'
    for field in ['raw_value','raw_unit','source_url','printed_page','note','extraction_date_utc']:
        assert r[field]
    groups.setdefault((r['source_id'],r['period']),{})[r['variable']]=int(r['raw_value'])
for values in groups.values():
    if 'reported_nonterm_total_mn' in values:
        assert sum(values[k] for k in ['reported_nonterm_total_mn','reported_term_total_mn','special_mn','margin_mn'])==values['customer_total_mn']
    if 'nonterm_savings_vnd_mn' in values:
        assert sum(values[k] for k in ['demand_account_vnd_mn','demand_account_fx_mn','nonterm_savings_vnd_mn','nonterm_savings_fx_mn'])==values['reported_nonterm_total_mn']
    if 'all_savings_vnd_mn' in values:
        keys=['demand_account_vnd_mn','demand_account_fx_mn','term_account_vnd_mn','term_account_fx_mn',
            'all_savings_vnd_mn','all_savings_fx_mn','margin_vnd_mn','margin_fx_mn','special_vnd_mn','special_fx_mn']
        assert sum(values[k] for k in keys)==values['customer_total_mn']
reviewed=groups['EIB_2022Q2_OFFICIAL_HALFYEAR','2021Q4']
quarterly=groups['EIB_2022Q3_OFFICIAL_QUARTER','2021Q4']
assert reviewed['demand_account_vnd_mn']+reviewed['nonterm_savings_vnd_mn']==quarterly['reported_nonterm_vnd_mn']
assert reviewed['demand_account_fx_mn']+reviewed['nonterm_savings_fx_mn']==quarterly['reported_nonterm_fx_mn']
q3=[r for r in raw if r['period']=='2022Q3' and 'expense' in r['variable']]
assert len(q3)==1 and q3[0]['flow_basis']=='standalone_quarter' and q3[0]['raw_value']=='1645146'
panel=ROOT/'data/processed/pilot_bank_quarter_input_v6.csv'
assert hashlib.md5(panel.read_bytes()).hexdigest()=='759b8705b0e2000149f8e1a4242d05c6'
assert not any(r['bank_code']=='EIB' for r in read(panel))
result=dict(official_reports=20,ocr_complete_reports=ocr_complete,image_verified_raw_values=77,
    component_sums_pass=True,nonterm_savings_bridge_exact=True,standalone_quarter_kept_distinct=True,
    research_panel_unchanged=True,check_passed=True)
(ROOT/'qa/results/EIB_feasibility_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
