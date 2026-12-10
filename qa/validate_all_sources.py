"""Independent byte/image/lineage checks for every current raw report/extract."""
from pathlib import Path
import csv,hashlib,json,zipfile
import argparse
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]


def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',default='data/processed/pilot_bank_quarter_input_v6.csv')
    args=parser.parse_args()
    reports={}
    for path in sorted((ROOT/'data/raw/metadata').glob('*.json')):
        meta=json.loads(path.read_text(encoding='utf-8'))
        sid=meta['source_id'];assert digest(ROOT/f'data/raw/reports/{sid}.pdf')==meta['sha256']
        if meta.get('archive_file'):
            assert digest(ROOT/meta['archive_file'])==meta['archive_sha256']
            with zipfile.ZipFile(ROOT/meta['archive_file']) as archive:
                assert hashlib.sha256(archive.read(meta['archive_member'])).hexdigest()==meta['sha256']
        reports[sid]=meta
    raw=[]
    for path in sorted((ROOT/'data/raw/extracts').glob('*transcription_v1.csv')):
        rows=read(path)
        for r in rows:
            assert r['report_sha256']==reports[r['source_id']]['sha256']
            assert r['report_scope']=='consolidated'
            if r.get('source_column') in ('prior year-end comparative','prior-year annual comparative'):
                assert r['period'][-2:]=='Q4'
                assert int(r['period'][:4])+1==int(r['source_report_period'][:4])
                assert r['source_report_period']==reports[r['source_id']]['period']
            if r.get('reviewed_image'):
                assert digest(ROOT/r['reviewed_image'])==r['reviewed_image_sha256']
            if r.get('source_text_file'):
                assert digest(ROOT/r['source_text_file'])==r['source_text_sha256']
            for field in ['bank','period','raw_value','raw_unit','report_title','note','printed_page',
                          'pdf_page','source_url','extraction_date_utc','transformation']:
                assert r.get(field), (path,field)
        raw.extend(rows)
    keys=[(r['bank'],r['period'],r['variable']) for r in raw]
    assert len(keys)==len(set(keys))
    raw_values={key:int(r['raw_value'].replace(',','').replace('.','').strip('()')) for key,r in zip(keys,raw)}
    alternatives=[]
    for path in (ROOT/'data/raw/version_checks').glob('*.csv'):
        for r in read(path):
            assert digest(ROOT/f"data/raw/reports/{r['source_id']}.pdf")==r['report_sha256']
            assert digest(ROOT/r['reviewed_image'])==r['reviewed_image_sha256']
            assert raw_values[r['bank'],r['period'],r['variable']]==int(r['selected_value_vnd_mn'])
            chosen=[x for x in raw if (x['bank'],x['period'],x['variable'])==(r['bank'],r['period'],r['variable'])]
            assert chosen[0]['source_id']==r['selected_source_id']
            alternatives.append(r)
    normalized=[]
    for path in (ROOT/'data/processed').glob('*pilot_values_v1.csv'):
        normalized.extend(read(path))
    assert len(normalized)==len(raw)
    for r in normalized:
        assert int(r['value_vnd_mn'])==raw_values[r['bank'],r['period'],r['variable']]
    panel=read(ROOT/args.input)
    assert len({(r['bank_code'],r['year'],r['quarter']) for r in panel})==len(panel)
    for row in panel:
        bank=row['bank_code'];period=f"{row['year']}Q{row['quarter']}"
        assert row['deposit_expense_scope']=='unknown'
        for field in ['demand_deposits_mn','customer_deposits_mn','margin_deposits_mn','special_deposits_mn','total_assets_mn','gross_loans_mn','deposit_expense_ytd_mn']:
            if row[field]:
                if (bank,period,field) in raw_values:assert int(row[field])==raw_values[bank,period,field]
                else:
                    assert field in ['demand_deposits_mn','margin_deposits_mn','special_deposits_mn']
                    assert int(row[field])==sum(raw_values[bank,period,field.replace('_mn',suffix)] for suffix in ['_vnd_mn','_fx_mn'])
        if row['interbank_deposits_mn']:
            if (bank,period,'interbank_deposits_mn') in raw_values:
                assert int(row['interbank_deposits_mn'])==raw_values[bank,period,'interbank_deposits_mn']
            else:
                assert int(row['interbank_deposits_mn'])==sum(raw_values[bank,period,k] for k in ['interbank_demand_vnd_mn','interbank_demand_fx_mn','interbank_term_vnd_mn','interbank_term_fx_mn'])
        if row['deposit_expense_quarter_mn']:
            assert int(row['quarter'])>1
            previous=f"{row['year']}Q{int(row['quarter'])-1}"
            current_var='deposit_expense_annual_mn' if int(row['quarter'])==4 and row['expense_period_basis']=='annual' else 'deposit_expense_ytd_mn'
            assert int(row['deposit_expense_quarter_mn'])==raw_values[bank,period,current_var]-raw_values[bank,previous,'deposit_expense_ytd_mn']
        if (bank,period,'deposit_expense_annual_mn') in raw_values:
            assert row['expense_period_basis']=='annual'
            assert row['deposit_expense_ytd_mn']==''
            if 'deposit_expense_annual_mn' in row:
                assert int(row['deposit_expense_annual_mn'])==raw_values[bank,period,'deposit_expense_annual_mn']
                if row['deposit_expense_quarter_mn']:
                    assert row['expense_input_origin']=='derived_annual_minus_9m'
            else:assert row['deposit_expense_quarter_mn']==''
    result=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),reports=len(reports),
      raw_lines=len(raw),normalized_lines=len(normalized),bank_quarters=len(panel),banks=len({r['bank_code'] for r in panel}),
      report_hashes_match=True,reviewed_image_hashes_match=True,raw_keys_unique=True,
      raw_to_normalized_values_match=True,panel_lineage_matches=True,annual_flow_not_used_as_quarter=True,
      unresolved_publication_lines=sum(not r['publication_date'] for r in raw),models_ready=False,
      alternate_report_versions_checked=len(alternatives))
    result['panel_input']=args.input
    (ROOT/'qa/results/all_source_integrity_v2.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
