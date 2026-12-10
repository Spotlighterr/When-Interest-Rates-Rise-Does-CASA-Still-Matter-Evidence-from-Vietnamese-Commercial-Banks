"""Independent pilot validation and explicitly incomplete Stata-schema export."""
from pathlib import Path
import csv
import hashlib
import json
from datetime import datetime, timezone
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows, fields):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    records = []
    derived = []
    for bank in ['TCB', 'VPB']:
        records.extend(read_csv(ROOT / f'data/processed/{bank}_pilot_values_v1.csv'))
        derived.extend(read_csv(ROOT / f'data/processed/{bank}_pilot_derived_flows_v1.csv'))
    keys = [(r['bank'], r['period'], r['variable']) for r in records]
    assert len(keys) == len(set(keys)), 'Duplicate raw field transcription'
    required = ['bank', 'period', 'source_id', 'report_title', 'report_scope',
                'raw_value', 'raw_unit', 'note', 'printed_page', 'pdf_page',
                'source_url', 'report_sha256', 'extraction_date_utc']
    source_cache = {}
    for row in records:
        assert all(row.get(k) for k in required), row
        assert row['report_scope'] == 'consolidated'
        assert int(row['value_vnd_mn']) >= 0
        sid = row['source_id']
        if sid not in source_cache:
            source_cache[sid] = hashlib.sha256((ROOT / f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()
        assert source_cache[sid] == row['report_sha256'], sid
        separator = ',' if row['bank'] == 'TCB' else '.'
        assert int(row['raw_value'].replace(separator, '')) == int(row['value_vnd_mn'])
        if row['variable'] == 'deposit_expense_ytd_mn':
            assert row['flow_basis'] == 'ytd' and row['expense_scope'] == 'unknown'
    by_key = {(r['bank'], r['period'], r['variable']): int(r['value_vnd_mn']) for r in records}
    for row in derived:
        bank = row['bank']
        assert row['period'] == '2022Q3'
        assert int(row['value_vnd_mn']) == (by_key[bank, '2022Q3', 'deposit_expense_ytd_mn']
                                          - by_key[bank, '2022Q2', 'deposit_expense_ytd_mn'])
        assert row['expense_scope'] == 'unknown'
    workbook = load_workbook(ROOT / '02_ACTIVE_WORK/data/CASA_Phase2_Data_Collection_Template_v4.xlsx', read_only=True, data_only=True)
    fields = [x for x in next(workbook['bank_quarter_input'].values) if x]
    assert len(fields) == 31
    dictionary = [dict(field=row[0], definition=row[1]) for row in list(workbook['data_dictionary'].values)[1:] if row[0]]
    workbook.close()
    panel = {}
    names = {'TCB': 'Techcombank', 'VPB': 'VPBank'}
    for row in records:
        bank, period = row['bank'], row['period']
        key = bank, period
        if key not in panel:
            panel[key] = dict.fromkeys(fields, '')
            panel[key].update(bank=names[bank], bank_code=bank, year=int(period[:4]), quarter=int(period[-1]),
                              report_scope='consolidated', deposit_expense_scope='unknown',
                              expense_period_basis='ytd', rate_measure_type='unknown',
                              source_url=row['source_url'], source_file_name=row['source_id'] + '.pdf',
                              source_notes='Pilot only; publication date and expense counterparty scope unresolved; see immutable line-level transcription.')
        if row['variable'] in fields:
            panel[key][row['variable']] = int(row['value_vnd_mn'])
        if row['variable'] == 'deposit_expense_ytd_mn':
            panel[key].update(expense_note_label=row.get('raw_source_label', 'Interest expenses for deposits'),
                              expense_note=row['note'], expense_page_printed=row['printed_page'],
                              expense_report_date=row['report_period_end'])
    for row in derived:
        target = panel[row['bank'], row['period']]
        target['deposit_expense_quarter_mn'] = int(row['value_vnd_mn'])
        target['source_notes'] += ' Quarter expense derived from matching Q2 and Q3 reported YTD, not reported standalone.'
    assert len(panel) == 4
    panel_rows = [panel[k] for k in sorted(panel)]
    for row in panel_rows:
        assert row['demand_deposits_mn'] <= row['customer_deposits_mn']
    write_csv(ROOT / 'data/processed/pilot_bank_quarter_input_v1.csv', panel_rows, fields)
    write_csv(ROOT / 'data/processed/data_dictionary_v1.csv', dictionary, ['field', 'definition'])
    coverage = [dict(field=field, observed_count=sum(r[field] != '' for r in panel_rows),
                     missing_count=sum(r[field] == '' for r in panel_rows), total_rows=len(panel_rows)) for field in fields]
    write_csv(ROOT / 'outputs/pilot_field_coverage_v1.csv', coverage,
              ['field', 'observed_count', 'missing_count', 'total_rows'])
    result = dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
                  raw_report_count=len(source_cache), raw_transcription_lines=len(records),
                  banks=len({r['bank_code'] for r in panel_rows}), bank_quarters=len(panel_rows),
                  raw_field_uniqueness=True, bank_quarter_uniqueness=True, original_report_hashes_match=True,
                  units_checked=True, nonnegative_values_checked=True, ytd_arithmetic_checked=True,
                  publication_date_missing_lines=sum(not r['publication_date'] for r in records),
                  confirmed_customer_only_expense_observations=0,
                  realized_component_rate_observations=0, model_ready=False,
                  stata_execution=False, synthetic_research_rows=0,
                  reason='Pilot has four bank-quarters, no 2020 exposure, incomplete controls, unresolved expense scope and no realized bucket rates.')
    (ROOT / 'outputs/pilot_validation_v1.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
