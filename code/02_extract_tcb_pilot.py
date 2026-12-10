"""Strict source-specific transcription for the audited TCB Q2/Q3 2022 pilot.

Each configured match is tied to an exact PDF page, note, original unit and raw
report hash. Unexpected page layout or values cause failure; no interpolation.
Raw reported YTD flows and derived quarterly flows are kept in different files.
"""
from pathlib import Path
import csv
import hashlib
import json
import re
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def write_csv(path, rows, fields):
    with path.open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    specs = {
        'TCB_2022Q2_CONSOLIDATED': [
            ('demand_deposits_mn', 55, 53, '19.1', 'Current accounts', '139,521,206'),
            ('customer_deposits_mn', 55, 53, '19.1', '', '321,633,599'),
            ('margin_deposits_mn', 55, 53, '19.1', 'Margin deposits', '13,137,410'),
            ('corporate_deposits_mn', 55, 53, '19.2', 'Deposits from organizations', '106,340,623'),
            ('individual_deposits_mn', 55, 53, '19.2', 'Deposits from individuals', '215,292,976'),
            ('interbank_deposits_mn', 54, 52, '18.1', '', '57,307,332'),
            ('deposit_expense_ytd_mn', 63, 61, '26', 'Interest expenses for deposits', '3,553,426'),
        ],
        'TCB_2022Q3_CONSOLIDATED': [
            ('demand_deposits_mn', 49, 47, '19', 'Current accounts', '135,429,844'),
            ('customer_deposits_mn', 49, 47, '19', '', '318,918,817'),
            ('margin_deposits_mn', 49, 47, '19', 'Margin deposits', '12,747,874'),
            ('interbank_deposits_mn', 48, 46, '18.1', '', '68,284,029'),
            ('deposit_expense_ytd_mn', 55, 53, '26', 'Interest expenses for deposits', '5,757,423'),
            ('total_assets_mn', 5, 3, 'Statement of financial position', 'TOTAL ASSETS', '671,353,524'),
            ('gross_loans_mn', 5, 3, '9', 'Loans to customers 9', '410,545,854'),
        ],
    }
    records = []
    now = datetime.now(timezone.utc).isoformat()
    for source_id, fields in specs.items():
        metadata = json.loads((ROOT / 'data/raw/metadata' / (source_id + '.json')).read_text(encoding='utf-8'))
        report = ROOT / 'data/raw/reports' / (source_id + '.pdf')
        assert hashlib.sha256(report.read_bytes()).hexdigest() == metadata['sha256']
        pages = json.loads((ROOT / 'outputs/source_text' / (source_id + '_pages.json')).read_text(encoding='utf-8'))
        for variable, pdf_page, printed_page, note, label, expected in fields:
            text = pages[pdf_page - 1]['text']
            assert 'VND million' in text and 'CONSOLIDATED' in text
            matches = [line.strip() for line in text.splitlines()
                       if expected in line and (not label or label in line)]
            if not label:
                matches = [line for line in matches if re.fullmatch(r'[\d,\s]+', line)]
            assert len(matches) == 1, (source_id, variable, matches)
            raw_line = matches[0]
            values = re.findall(r'(?<![\d,])\d{1,3}(?:,\d{3})+(?![\d,])', raw_line)
            assert values and values[0] == expected, (source_id, variable, values)
            is_expense = variable == 'deposit_expense_ytd_mn'
            records.append(dict(
                bank='TCB', period=metadata['period'], variable=variable,
                raw_value=expected, raw_unit='VND million', report_scope='consolidated',
                flow_basis='ytd' if is_expense else 'quarter_end_stock',
                expense_scope='unknown' if is_expense else '',
                source_id=source_id, report_title=metadata['report_title'],
                report_period_end='2022-06-30' if 'Q2' in source_id else '2022-09-30',
                publication_date='', publication_date_status='UNVERIFIED',
                note=note, printed_page=printed_page, pdf_page=pdf_page,
                source_url=metadata['source_url'], report_sha256=metadata['sha256'],
                extraction_date_utc=now, extraction_method='exact page text with reviewed label and amount',
                raw_source_line=raw_line, transformation='none',
                verification_status='VALUE_AND_PAGE_VERIFIED_SCOPE_PENDING' if is_expense
                else 'VALUE_AND_PAGE_VERIFIED_PUBLICATION_DATE_PENDING'))
    raw_dir = ROOT / 'data/raw/extracts'
    raw_dir.mkdir(exist_ok=True)
    path = raw_dir / 'TCB_2022Q2_Q3_transcription_v1.csv'
    if path.exists():
        with path.open(encoding='utf-8-sig', newline='') as stream:
            existing = list(csv.DictReader(stream))
        keys = ['bank', 'period', 'variable', 'raw_value', 'note', 'printed_page', 'pdf_page', 'report_sha256', 'raw_source_line']
        assert [[str(row[k]) for k in keys] for row in records] == [[row[k] for k in keys] for row in existing]
        records = existing
    else:
        with path.open('x', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)
        path.chmod(0o444)
    normalized = []
    for record in records:
        row = dict(record)
        row['value_vnd_mn'] = int(row['raw_value'].replace(',', ''))
        row['transformation'] = 'remove thousands separators; source already VND million'
        normalized.append(row)
    processed = ROOT / 'data/processed'
    write_csv(processed / 'TCB_pilot_values_v1.csv', normalized, normalized[0].keys())
    by_period = {}
    for row in normalized:
        by_period.setdefault(row['period'], {})[row['variable']] = row['value_vnd_mn']
    for period, values in by_period.items():
        assert 0 <= values['demand_deposits_mn'] <= values['customer_deposits_mn']
        if 'corporate_deposits_mn' in values:
            assert values['corporate_deposits_mn'] + values['individual_deposits_mn'] == values['customer_deposits_mn']
    q2, q3 = by_period['2022Q2'], by_period['2022Q3']
    expense = q3['deposit_expense_ytd_mn'] - q2['deposit_expense_ytd_mn']
    assert expense == 2203997
    derived = [dict(bank='TCB', period='2022Q3', variable='deposit_expense_quarter_mn',
                    value_vnd_mn=expense, report_scope='consolidated', expense_scope='unknown',
                    transformation='2022Q3 9M YTD minus adjacent 2022Q2 6M YTD',
                    source_ids='TCB_2022Q3_CONSOLIDATED;TCB_2022Q2_CONSOLIDATED',
                    status='DERIVED_FLOW_VERIFIED_CUSTOMER_ONLY_SCOPE_UNRESOLVED')]
    write_csv(processed / 'TCB_pilot_derived_flows_v1.csv', derived, derived[0].keys())
    summary = dict(raw_lines=len(records), bank_quarters=len(by_period),
                   quarter_flow_vnd_mn=expense, customer_only_cost_eligible=False,
                   full_panel_ready=False, checks='source hash; exact label/value/page; balance inequalities; depositor split sum; YTD arithmetic')
    (ROOT / 'outputs/TCB_pilot_validation_v1.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
