"""Read original exports, preserve originals and stage a traceable 21-bank panel.

No ratio is inverted to invent a reported balance. Zero CASA ratios are quarantined.
Vendor inputs/outputs stay in the existing ignored directories. No model is run.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import re
import shutil
import unicodedata
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
BANKS = 'ABB ACB BID BVB CTG EIB HDB LPB MBB MSB NAB OCB SHB SSB STB TCB TPB VAB VCB VIB VPB'.split()


def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').replace('đ', 'd').strip()


def write_csv(path, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def main():
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out = ROOT / 'outputs/vendor_intake' / stamp
    raw = ROOT / 'data/raw/vendor' / stamp
    out.mkdir(parents=True)
    raw.mkdir(parents=True)
    records, inventory, signatures = [], [], {}
    mapping = {
        '11.1. tien gui khong ky han': 'reported_nonterm_deposits_mn',
        'ty suat casa': 'vendor_casa_ratio',
        'tien gui khach hang/ tong tai san': 'vendor_deposits_assets_ratio',
        'tang truong tien gui': 'vendor_deposit_growth',
        'von chu so huu/ tong tai san': 'vendor_equity_assets_ratio',
        'chi phi tai chinh trung binh': 'vendor_cof_ttm_ratio',
        'cho vay khach hang/ tong tien gui khach hang': 'vendor_ldr_ratio',
    }
    staged = {}
    conflicts, flags = [], []
    for path in sorted((ROOT / 'fiinpro').glob('*.xlsx')):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        copy = raw / path.name
        shutil.copyfile(path, copy)
        assert hashlib.sha256(copy.read_bytes()).hexdigest() == digest
        copy.chmod(0o444)
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for sheet in book:
            rows = list(sheet.values)
            hi = next(i for i, r in enumerate(rows) if r[0] == 'STT')
            headers = rows[hi]
            data = [(i, r) for i, r in enumerate(rows[hi+1:], hi+2) if isinstance(r[0], (int, float)) and r[1]]
            signature = hashlib.sha256(json.dumps([headers, [r for _, r in data]], ensure_ascii=False).encode()).hexdigest()
            duplicate = signatures.get(signature, '')
            signatures.setdefault(signature, path.name)
            inventory.append(dict(file=path.name, sha256=digest, sheet=sheet.title,
                bank_rows=len(data), field_period_columns=sum(bool(v) for v in headers[4:]),
                duplicate_table_of=duplicate, extraction_timestamp=str(rows[5][1]),
                original_copy=copy.relative_to(ROOT).as_posix()))
            for ri, row in data:
                for ci, h in enumerate(headers):
                    if ci < 4 or not h:
                        continue
                    raw_value = row[ci]
                    assert raw_value is None or isinstance(raw_value, (int, float, str))
                    label = h.splitlines()[0].strip()
                    year = re.search(r'(?:Năm: |Q[1-4]\.)(\d{4})', h)
                    quarter = re.search(r'Quý: Q([1-4])', h)
                    period = f'{year[1]}Q{quarter[1]}' if year and quarter else (f'{year[1]}FY' if year else '')
                    unit = h.split('Đơn vị: ')[-1].strip() if 'Đơn vị: ' in h else ''
                    variable = mapping.get(fold(label), '')
                    normalized = raw_value / 1e6 if variable.endswith('_mn') and isinstance(raw_value, (int, float)) and unit == 'VND' else raw_value
                    status = 'MISSING' if raw_value is None else 'VENDOR_REPORTED_UNRECONCILED'
                    if variable == 'vendor_casa_ratio' and raw_value == 0:
                        status = 'QUARANTINE_ZERO_CASA_REQUIRES_SOURCE_CHECK'
                    rec = dict(bank=row[1], period=period, label=label, variable=variable,
                        raw_value=raw_value, raw_unit=unit, normalized_value=normalized,
                        scope='consolidated' if 'Hợp nhất' in h else 'NOT_STATED_IN_EXPORT',
                        basis='VENDOR_TTM_LABEL' if 'TTM' in h else ('ANNUAL' if period.endswith('FY') else 'QUARTER_END_STOCK' if variable.endswith('_mn') else 'UNRESOLVED'),
                        file=path.name, file_sha256=digest, sheet=sheet.title,
                        excel_cell=f'{openpyxl.utils.get_column_letter(ci+1)}{ri}', header=h,
                        extraction_date_utc=datetime.now(timezone.utc).isoformat(),
                        status=status, in_sample=row[1] in BANKS,
                        transformation='VND divided by 1000000' if variable.endswith('_mn') and unit == 'VND' else 'none; percentage-formatted cells already store fractions')
                    records.append(rec)
                    if not variable or row[1] not in BANKS or not re.fullmatch(r'20(?:19|2[0-4])Q[1-4]', period):
                        continue
                    key = (row[1], period, variable)
                    if status.startswith('QUARANTINE'):
                        flags.append({k: rec[k] for k in ('bank','period','variable','raw_value','file','excel_cell','status')})
                    if key in staged and staged[key]['raw_value'] != raw_value:
                        conflicts.append(dict(key=key, first=staged[key], second=rec))
                    else:
                        staged.setdefault(key, rec)
        book.close()
    assert not conflicts, 'Conflicting exports; review before staging'
    panel = []
    variables = list(mapping.values())
    coverage = []
    for bank in BANKS:
        for year in range(2019, 2025):
            for quarter in range(1, 5):
                period = f'{year}Q{quarter}'
                row = dict(bank=bank, year=year, quarter=quarter, period=period)
                for v in variables:
                    rec = staged.get((bank, period, v))
                    row[v] = rec['normalized_value'] if rec and not rec['status'].startswith('QUARANTINE') else None
                row['analysis_status'] = 'STAGED_NOT_APPROVED_MAIN_CASA_DEFINITION'
                panel.append(row)
        for v in variables:
            coverage.append(dict(bank=bank, variable=v, observed=sum(r[v] is not None for r in panel if r['bank']==bank), expected=24))
    assert len(panel)==504 and len({(r['bank'],r['period']) for r in panel})==504
    assert all(r['bank'] != 'AGRB' for r in panel)
    write_csv(out/'original_cell_audit.csv', records)
    write_csv(out/'file_inventory.csv', inventory)
    write_csv(out/'zero_casa_quarantine.csv', flags)
    write_csv(out/'staged_21_bank_panel.csv', panel)
    write_csv(out/'coverage.csv', coverage)
    summary = dict(output=out.relative_to(ROOT).as_posix(), files=len(inventory),
        distinct_tables=len(signatures), original_cell_records=len(records),
        sample_banks=len(BANKS), staged_bank_quarter_slots=len(panel),
        zero_casa_quarantined=len({(f['bank'], f['period']) for f in flags}),
        nonmissing={v:sum(r[v] is not None for r in panel) for v in variables},
        conflicts=len(conflicts), inferred_reported_balances=0, main_model_run=False)
    (out/'intake_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
