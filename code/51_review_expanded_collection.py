"""Hash-check the expanded source collection and build an honest review workbook."""
from collections import Counter
from pathlib import Path
import hashlib
import importlib.util
import json

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('expanded', ROOT / 'code/49_collect_expanded_sample.py')
expanded = importlib.util.module_from_spec(spec)
spec.loader.exec_module(expanded)


def main():
    registry = expanded.read_csv(ROOT / 'data/bank_collection_registry_v4.csv')
    assert len(registry) == 22 and len({r['bank_code'] for r in registry}) == 22
    assert next(r for r in registry if r['bank_code'] == 'AGRB')['ticker'] == ''
    assert next(r for r in registry if r['bank_code'] == 'ABB')['ticker'] == 'ABB'
    assert 'BVBank' in next(r for r in registry if r['bank_code'] == 'BVB')['bank_name']
    selected = expanded.read_csv(ROOT / 'data/public_22_selected_reports_v1.csv')
    selected += expanded.read_csv(ROOT / 'data/AGRB_selected_reports_v1.csv')
    assert len({(r['bank'], r['period']) for r in selected}) == len(selected)
    checked = []
    missing = []
    for source in selected:
        sid = source['source_id']
        path = ROOT / f'data/raw/reports/{sid}.pdf'
        if not path.exists():
            missing.append(sid)
            continue
        meta = json.loads((ROOT / f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        content = path.read_bytes()
        assert content.startswith(b'%PDF-') and hashlib.sha256(content).hexdigest() == meta['sha256'], sid
        assert meta['pdf_pages'] > 0 and meta['bank'] == source['bank'], sid
        checked.append(source | {'pdf_pages': meta['pdf_pages'], 'bytes': len(content),
                                 'sha256': meta['sha256'], 'values_verified_in_this_batch': 0})
    panel = ROOT / 'data/processed/pilot_bank_quarter_input_v6.csv'
    assert hashlib.md5(panel.read_bytes()).hexdigest() == '759b8705b0e2000149f8e1a4242d05c6'
    expanded.coverage(selected)
    coverage = expanded.read_csv(ROOT / 'data/processed/public_22_report_coverage_v1.csv')
    assert len(coverage) == 528 and len({(r['bank'], r['period']) for r in coverage}) == 528
    summary = []
    for bank in registry:
        code = bank['bank_code']
        reports = [r for r in checked if r['bank'] == code]
        summary.append(dict(bank=code, bank_name=bank['bank_name'], target_periods=24,
                            acquired_selected_reports=len(reports),
                            periods_without_acquired_selected_report=24-len(reports),
                            official_bank_reports=sum(r['source_host_class'] == 'official_bank' for r in reports),
                            disclosure_mirror_reports=sum(r['source_host_class'] == 'issuer_disclosure_mirror' for r in reports),
                            consolidated_title_candidates=sum(r['report_scope'] == 'consolidated' for r in reports),
                            scope_still_unspecified=sum(r['report_scope'] != 'consolidated' for r in reports),
                            values_verified_in_this_batch=0))
    expanded.write_csv(ROOT / 'data/processed/public_22_bank_summary_v1.csv', summary)
    audit = dict(registry_banks=22, target_bank_quarter_slots=528,
                 selected_source_links=len(selected), hash_verified_acquired_selected_reports=len(checked),
                 missing_selected_pdfs=missing,
                 coverage_status_counts=dict(Counter(r['status'] for r in coverage)),
                 total_raw_financial_pdfs=len(list((ROOT / 'data/raw/reports').glob('*.pdf'))),
                 main_panel_md5_unchanged='759b8705b0e2000149f8e1a4242d05c6',
                 added_verified_panel_observations=0,
                 warning='Report title scope/assurance and publication dates require document verification; annual flows are not Q4 flows')
    output = ROOT / 'outputs/data/CASA_22_Bank_Source_Collection_v1.xlsx'
    wb = Workbook()
    wb.remove(wb.active)
    notes = [dict(item='Collection scope', description='22 commercial banks; original 20 plus ABBank and Agribank; digital-only brands excluded.'),
             dict(item='Report coverage', description='24 report periods per bank, 2019Q1 to 2024Q4. Downloaded PDFs are not verified bank-quarter data.'),
             dict(item='Definition', description='Scope and assurance are archive-title candidates pending PDF review. Unspecified scope remains unresolved.'),
             dict(item='Flows', description='Annual reports are indexed at Q4 for period-end stocks; annual expenses must not be used as standalone Q4 expenses.'),
             dict(item='Agribank', description='AGRB is an internal identifier with no equity ticker; AGR is not Agribank. Preserve missing quarters.'),
             dict(item='Source host', description='Official bank acquisitions preferred when already available. CafeF-hosted reports are issuer-disclosure mirrors, pending official equivalence review.'),
             dict(item='Main panel', description='80 rows / 4 banks unchanged. No new verified observations or model outputs in this collection batch.')]
    for name, rows in [('README', notes), ('Banks', registry), ('Summary', summary),
                       ('Coverage', coverage), ('Acquired reports', checked),
                       ('Agribank variants', expanded.read_csv(ROOT / 'data/AGRB_official_archive_inventory_v1.csv'))]:
        ws = wb.create_sheet(name)
        columns = list(dict.fromkeys(key for row in rows for key in row))
        ws.append(columns)
        for row in rows:
            # All remote strings are text, never Excel formulas.
            ws.append([None if row.get(key, '') == '' else row[key] for key in columns])
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = 's'
        for cell in ws[1]:
            cell.font = Font(color='FFFFFF', bold=True)
            cell.fill = PatternFill('solid', fgColor='17365D')
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(65, max(16, len(str(col[0].value)) + 3))
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(vertical='top', wrap_text=True)
    wb.save(output)
    reopened = load_workbook(output, data_only=False)
    assert reopened['Banks'].max_row == 23 and reopened['Coverage'].max_row == 529
    assert not any(c.data_type == 'f' for ws in reopened for row in ws for c in row)
    audit['workbook_roundtrip_passed'] = True
    (ROOT / 'qa/results/public_22_source_collection_v1.json').write_text(json.dumps(audit, indent=2), encoding='utf-8')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
