"""Verify quarantined HDB source-note values and keep them out of the main panel."""
from pathlib import Path
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inventory=read(ROOT/'data/HDB_selected_reports_v1.csv')
assert len(inventory)==20 and len({r['period'] for r in inventory})==20
for r in inventory:
    meta=json.loads((ROOT/f"data/raw/metadata/{r['source_id']}.json").read_text(encoding='utf-8'))
    assert meta['source_url'].startswith('https://cdn.hdbank.com.vn/')
    assert digest(ROOT/f"data/raw/reports/{r['source_id']}.pdf")==meta['sha256']
    pages=json.loads((ROOT/f"outputs/source_text/{r['source_id']}_ocr_pages.json").read_text(encoding='utf-8'))
    assert len(pages)==meta['pdf_pages']
rows=read(ROOT/'data/raw/feasibility/HDB_source_note_review_v1.csv')
assert len(rows)==57 and len({(r['source_id'],r['period'],r['variable']) for r in rows})==len(rows)
for r in rows:
    assert digest(ROOT/r['reviewed_image'])==r['reviewed_image_sha256']
    assert digest(ROOT/f"data/raw/reports/{r['source_id']}.pdf")==r['report_sha256']
    assert r['report_scope']=='consolidated' and r['transformation']=='none'
    for key in ['raw_value','raw_unit','note','printed_page','pdf_page','source_url','extraction_date_utc']:
        assert r[key]
groups={}
for r in rows:groups.setdefault((r['source_id'],r['period']),{})[r['variable']]=int(r['raw_value'])
for values in groups.values():
    if 'reported_demand_aggregate_mn' in values:
        assert sum(values[k] for k in ['reported_demand_aggregate_mn','reported_term_aggregate_mn','special_mn','margin_mn'])==values['customer_total_mn']
    if 'demand_account_vnd_mn' in values:
        components=['demand_account_vnd_mn','demand_account_fx_mn','term_account_vnd_mn','term_account_fx_mn',
            'savings_vnd_mn','savings_fx_mn','margin_vnd_mn','margin_fx_mn','special_vnd_mn','special_fx_mn']
        assert sum(values[k] for k in components)==values['customer_total_mn']
panel=ROOT/'data/processed/pilot_bank_quarter_input_v6.csv'
assert hashlib.md5(panel.read_bytes()).hexdigest()=='759b8705b0e2000149f8e1a4242d05c6'
assert all(r['bank_code']!='HDB' for r in read(panel))
result=dict(official_reports=20,ocr_page_counts_verified=True,image_checked_values=57,
    component_sums_pass=True,quarantined_from_main_panel=True,check_passed=True)
(ROOT/'qa/results/HDB_feasibility_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
