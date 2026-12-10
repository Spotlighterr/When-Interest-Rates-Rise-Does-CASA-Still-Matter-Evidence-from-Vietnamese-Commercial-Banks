"""Record visually checked MB Q3 pages; mirror provenance remains unresolved.

Expense is printed negative; preserve that raw sign, normalize the cost magnitude
separately. Interbank *borrowings* are explicitly excluded from deposit balances.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
SID = 'MBB_2022Q3_CONSOLIDATED_MIRROR'


def main():
    meta = json.loads((ROOT / f'data/raw/metadata/{SID}.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT / f'data/raw/reports/{SID}.pdf').read_bytes()).hexdigest() == meta['sha256']
    specs = [
        ('demand_deposits_mn', '147.648.566', 'Tiền, vàng gửi không kỳ hạn', 41, '33', 'III.17'),
        ('term_deposits_mn', '217.182.319', 'Tiền, vàng gửi có kỳ hạn', 41, '33', 'III.17'),
        ('special_deposits_mn', '3.217.076', 'Tiền gửi vốn chuyên dùng', 41, '33', 'III.17'),
        ('margin_deposits_mn', '9.097.273', 'Tiền ký quỹ', 41, '33', 'III.17'),
        ('customer_deposits_mn', '377.145.234', 'Tổng tiền gửi của khách hàng', 41, '33', 'III.17'),
        ('corporate_deposits_mn', '168.628.592', 'Tiền gửi của TCKT', 41, '33', 'III.17'),
        ('individual_deposits_mn', '208.516.642', 'Tiền gửi của cá nhân', 41, '33', 'III.17'),
        ('interbank_demand_vnd_mn', '486.183', 'Tiền gửi không kỳ hạn các TCTD khác bằng VND', 40, '32', 'III.16'),
        ('interbank_demand_fx_mn', '67.937', 'Tiền gửi không kỳ hạn các TCTD khác bằng vàng và ngoại tệ', 40, '32', 'III.16'),
        ('interbank_term_vnd_mn', '27.880.000', 'Tiền gửi có kỳ hạn các TCTD khác bằng VND', 40, '32', 'III.16'),
        ('interbank_term_fx_mn', '232.550', 'Tiền gửi có kỳ hạn các TCTD khác bằng vàng và ngoại tệ', 40, '32', 'III.16'),
        ('deposit_expense_ytd_mn', '(7.277.413)', 'Chi lãi tiền gửi', 44, '36', 'IV.1'),
        ('total_assets_mn', '656.804.225', 'TỔNG TÀI SẢN CÓ', 3, 'unnumbered balance-sheet first page', 'B02a/TCTD-HN'),
        ('gross_loans_mn', '426.232.638', 'Cho vay khách hàng trước dự phòng', 3, 'unnumbered balance-sheet first page', 'III.5'),
    ]
    rows = []
    for variable, raw, label, page, printed, note in specs:
        image = ROOT / f'outputs/source_pages/MBB_2022Q3_pdf_page_{page}.png'
        assert image.exists()
        expense = variable == 'deposit_expense_ytd_mn'
        rows.append(dict(bank='MBB', period='2022Q3', variable=variable, raw_value=raw,
            raw_unit='Triệu đồng (VND million)', raw_source_label=label,
            report_scope='consolidated', flow_basis='ytd' if expense else 'quarter_end_stock',
            expense_scope='unknown' if expense else '', source_id=SID,
            report_title=meta['report_title'], report_period_end='2022-09-30',
            publication_date='', publication_date_status='UNVERIFIED',
            disclosure_letter_date='2022-10-27', disclosure_letter_pdf_page=1,
            note=note, printed_page=printed, pdf_page=page, source_url=meta['source_url'],
            source_host_class='publisher_statement_mirror', report_sha256=meta['sha256'],
            reviewed_image=image.relative_to(ROOT).as_posix(),
            reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
            extraction_date_utc=datetime.now(timezone.utc).isoformat(),
            extraction_method='visual review of original page image; OCR discovery only',
            transformation='none', verification_status='VALUE_VERIFIED_OFFICIAL_HOST_EQUIVALENCE_PUBLICATION_AND_EXPENSE_SCOPE_PENDING'))
    target = ROOT / 'data/raw/extracts/MBB_2022Q3_transcription_v1.csv'
    if target.exists():
        with target.open(encoding='utf-8-sig', newline='') as stream:
            old = list(csv.DictReader(stream))
        fields = ['variable', 'raw_value', 'report_sha256', 'reviewed_image_sha256']
        assert [[r[k] for k in fields] for r in rows] == [[r[k] for k in fields] for r in old]
        rows = old
    else:
        with target.open('x', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
        target.chmod(0o444)
    normalized = [dict(r, value_vnd_mn=int(r['raw_value'].replace('.', '').strip('()')),
        transformation='remove dot thousands separators; expense parentheses converted to positive cost magnitude' if r['variable']=='deposit_expense_ytd_mn' else 'remove dot thousands separators') for r in rows]
    values = {r['variable']: r['value_vnd_mn'] for r in normalized}
    assert sum(values[x] for x in ['demand_deposits_mn','term_deposits_mn','special_deposits_mn','margin_deposits_mn']) == values['customer_deposits_mn']
    assert values['corporate_deposits_mn'] + values['individual_deposits_mn'] == values['customer_deposits_mn']
    with (ROOT / 'data/processed/MBB_pilot_values_v1.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer=csv.DictWriter(stream, fieldnames=normalized[0]); writer.writeheader(); writer.writerows(normalized)
    print(json.dumps(dict(raw_lines=len(rows), quarters=1, quarterly_expense_derivable=False, mirror_equivalence_verified=False)))


if __name__ == '__main__':
    main()
