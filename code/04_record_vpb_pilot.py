"""Record image-reviewed VPB Q2/Q3 2022 transcriptions, separately from OCR.

The exact page images named below were visually checked in this session. OCR is
discovery only. Re-running checks the immutable transcription and source hashes.
"""
from pathlib import Path
import csv
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def main():
    entries = {
        '2022Q2': [
            ('demand_deposits_mn', '53.390.541', 'Tiền gửi không kỳ hạn', 50, 48, '20'),
            ('term_deposits_mn', '239.279.290', 'Tiền gửi có kỳ hạn', 50, 48, '20'),
            ('special_deposits_mn', '77.498', 'Tiền gửi vốn chuyên dùng', 50, 48, '20'),
            ('margin_deposits_mn', '2.672.242', 'Tiền ký quỹ', 50, 48, '20'),
            ('customer_deposits_mn', '295.419.571', 'Tổng tiền gửi của khách hàng', 50, 48, '20'),
            ('household_individual_deposits_mn', '133.212.971', 'Hộ kinh doanh, cá nhân', 50, 48, '20'),
            ('deposit_expense_ytd_mn', '5.732.302', 'Trả lãi tiền gửi', 57, 55, '28'),
        ],
        '2022Q3': [
            ('demand_deposits_mn', '50.476.267', 'Tiền gửi không kỳ hạn', 51, 49, '20'),
            ('term_deposits_mn', '223.700.475', 'Tiền gửi có kỳ hạn', 51, 49, '20'),
            ('special_deposits_mn', '109.793', 'Tiền gửi vốn chuyên dùng', 51, 49, '20'),
            ('margin_deposits_mn', '3.135.797', 'Tiền ký quỹ', 51, 49, '20'),
            ('customer_deposits_mn', '277.422.332', 'Tổng tiền gửi của khách hàng', 51, 49, '20'),
            ('household_individual_deposits_mn', '130.512.796', 'Hộ kinh doanh, cá nhân', 51, 49, '20'),
            ('deposit_expense_ytd_mn', '9.260.797', 'Trả lãi tiền gửi', 58, 56, '28'),
        ],
    }
    rows = []
    now = datetime.now(timezone.utc).isoformat()
    for period, specs in entries.items():
        sid = 'VPB_' + period + '_CONSOLIDATED'
        meta = json.loads((ROOT / 'data/raw/metadata' / (sid + '.json')).read_text(encoding='utf-8'))
        report = ROOT / 'data/raw/reports' / (sid + '.pdf')
        assert hashlib.sha256(report.read_bytes()).hexdigest() == meta['sha256']
        for variable, value, label, pdf_page, printed_page, note in specs:
            image = ROOT / 'outputs/source_pages' / f'VPB_{period}_pdf_page_{pdf_page}.png'
            assert image.exists(), image
            is_expense = variable == 'deposit_expense_ytd_mn'
            rows.append(dict(bank='VPB', period=period, variable=variable,
                             raw_value=value, raw_unit='Triệu đồng (VND million)',
                             report_scope='consolidated',
                             flow_basis='ytd' if is_expense else 'quarter_end_stock',
                             expense_scope='unknown' if is_expense else '',
                             source_id=sid, report_title=meta['report_title'],
                             report_period_end='2022-06-30' if period.endswith('Q2') else '2022-09-30',
                             publication_date='', publication_date_status='UNVERIFIED',
                             note=note, printed_page=printed_page, pdf_page=pdf_page,
                             source_url=meta['source_url'], report_sha256=meta['sha256'],
                             reviewed_image=str(image.relative_to(ROOT)).replace('\\', '/'),
                             reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
                             extraction_date_utc=now, raw_source_label=label,
                             extraction_method='visual transcription from original PDF page image; OCR discovery only',
                             transformation='none',
                             verification_status='VALUE_AND_IMAGE_VERIFIED_PUBLICATION_DATE_AND_EXPENSE_SCOPE_PENDING'))
    target = ROOT / 'data/raw/extracts/VPB_2022Q2_Q3_transcription_v1.csv'
    if target.exists():
        with target.open(encoding='utf-8-sig', newline='') as stream:
            old = list(csv.DictReader(stream))
        keys = ['period', 'variable', 'raw_value', 'pdf_page', 'printed_page', 'report_sha256', 'reviewed_image_sha256']
        assert [[str(row[k]) for k in keys] for row in rows] == [[row[k] for k in keys] for row in old]
        rows = old
    else:
        with target.open('x', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        target.chmod(0o444)
    normalized = [dict(row, value_vnd_mn=int(row['raw_value'].replace('.', '')),
                       transformation='remove Vietnamese thousands separators; source already VND million') for row in rows]
    with (ROOT / 'data/processed/VPB_pilot_values_v1.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=normalized[0].keys())
        writer.writeheader()
        writer.writerows(normalized)
    by_period = {}
    for row in normalized:
        by_period.setdefault(row['period'], {})[row['variable']] = row['value_vnd_mn']
    for values in by_period.values():
        assert sum(values[k] for k in ['demand_deposits_mn', 'term_deposits_mn',
                                      'special_deposits_mn', 'margin_deposits_mn']) == values['customer_deposits_mn']
    quarter_expense = by_period['2022Q3']['deposit_expense_ytd_mn'] - by_period['2022Q2']['deposit_expense_ytd_mn']
    assert quarter_expense == 3528495
    derived = dict(bank='VPB', period='2022Q3', variable='deposit_expense_quarter_mn',
                   value_vnd_mn=quarter_expense, expense_scope='unknown',
                   transformation='2022Q3 9M YTD minus adjacent 2022Q2 6M YTD',
                   source_ids='VPB_2022Q3_CONSOLIDATED;VPB_2022Q2_CONSOLIDATED',
                   status='DERIVED_FLOW_VERIFIED_CUSTOMER_ONLY_SCOPE_UNRESOLVED')
    with (ROOT / 'data/processed/VPB_pilot_derived_flows_v1.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=derived.keys())
        writer.writeheader()
        writer.writerow(derived)
    print(json.dumps(dict(raw_lines=len(rows), bank_quarters=2,
                          quarter_flow_vnd_mn=quarter_expense,
                          customer_only_cost_eligible=False,
                          full_panel_ready=False), indent=2))


if __name__ == '__main__':
    main()
