"""Stage mapped CSV/XLSX exports and compare public stocks. Never merge automatically."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import argparse, csv, hashlib, json, shutil

ROOT = Path(__file__).resolve().parents[1]
STOCKS = {'demand_deposits_mn', 'customer_deposits_mn', 'interbank_deposits_mn',
          'margin_deposits_mn', 'special_deposits_mn', 'total_assets_mn', 'gross_loans_mn'}
SCALES = {'VND': Decimal('0.000001'), 'VND_thousand': Decimal('0.001'),
          'VND_million': Decimal(1), 'VND_billion': Decimal(1000), 'VND_trillion': Decimal(1000000)}


def number(value):
    if value is None or str(value).strip() == '':
        return None
    try:
        result = Decimal(str(value).strip())
    except InvalidOperation as exc:
        raise ValueError('Numeric format ambiguous; explicitly adapt export locale before intake') from exc
    if not result.is_finite():
        raise ValueError('Nonfinite number')
    return result


def write_csv(path, rows, fields):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def intake(source, mapping, out_root=None):
    source = Path(source).resolve()
    config = json.loads(Path(mapping).read_text(encoding='utf-8-sig'))
    if config.get('report_scope') != 'consolidated' or not config.get('scope_evidence') or 'REPLACE' in config['scope_evidence']:
        raise ValueError('Explicit consolidated scope and evidence required')
    columns = config['columns']
    if not {'bank_code', 'year', 'quarter'} <= columns.keys():
        raise ValueError('Explicit bank/year/quarter mappings required')
    fields = config['stocks']
    if not fields or not set(fields) <= STOCKS:
        raise ValueError('Only explicitly defined balance-sheet stocks supported by this importer')
    for spec in fields.values():
        if spec['unit'] not in SCALES or spec.get('basis') != 'quarter_end_stock' or not spec.get('definition_evidence') or 'REPLACE' in spec['definition_evidence']:
            raise ValueError('Stock unit, quarter-end basis and definition evidence required')
    if source.suffix.lower() == '.csv':
        with source.open(encoding=config.get('encoding', 'utf-8-sig'), newline='') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            records = list(reader)
        sheet = 'CSV'
        first_row = 2
    elif source.suffix.lower() == '.xlsx':
        from openpyxl import load_workbook
        book = load_workbook(source, read_only=True, data_only=False)
        sheet = config['sheet']
        header_row = int(config.get('header_row', 1))
        values = book[sheet].iter_rows(min_row=header_row, values_only=True)
        headers = list(next(values))
        records = [dict(zip(headers, row)) for row in values]
        book.close()
        first_row = header_row + 1
    else:
        raise ValueError('Supported files: CSV or XLSX; do not silently reinterpret another format')
    required_columns = list(columns.values()) + [s['column'] for s in fields.values()]
    if len(headers) != len(set(headers)) or not set(required_columns) <= set(headers):
        raise ValueError('Missing or duplicate source headers')
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    normalized, audit, keys = [], [], set()
    for index, row in enumerate(records, first_row):
        if all(v is None or str(v).strip() == '' for v in row.values()):
            continue
        if config.get('scope_column') and row.get(config['scope_column']) != 'consolidated':
            raise ValueError(f'Nonconsolidated or missing scope at row {index}')
        bank = str(row[columns['bank_code']]).strip().upper()
        year, quarter = number(row[columns['year']]), number(row[columns['quarter']])
        if not bank or bank == 'NONE' or year is None or quarter is None or year != int(year) or quarter not in (1, 2, 3, 4):
            raise ValueError(f'Invalid panel key at source row {index}')
        if not 1900 <= year <= 2100:
            raise ValueError('Year outside supported range')
        key = (bank, int(year), int(quarter))
        if key in keys:
            raise ValueError(f'Duplicate bank-quarter {key}')
        keys.add(key)
        result = dict(zip(('bank_code', 'year', 'quarter'), key), report_scope='consolidated')
        for field, spec in fields.items():
            raw_value = row[spec['column']]
            value = number(raw_value)
            if value is not None and value < 0:
                raise ValueError(f'Negative stock: row {index}, {field}')
            result[field] = '' if value is None else str(value * SCALES[spec['unit']])
            audit.append(dict(bank_code=bank, year=int(year), quarter=int(quarter), field=field,
                sheet=sheet, row=index, column=spec['column'], raw_value='' if raw_value is None else raw_value,
                unit=spec['unit'], normalized_mn=result[field], definition_evidence=spec['definition_evidence'],
                scope_evidence=config['scope_evidence'], source_sha256=digest))
        normalized.append(result)
    if not normalized:
        raise ValueError('No bank-quarter rows in export')
    with (ROOT/'data/processed/pilot_bank_quarter_input_v6.csv').open(encoding='utf-8-sig', newline='') as f:
        public = {(r['bank_code'], int(r['year']), int(r['quarter'])): r for r in csv.DictReader(f)}
    comparisons = []
    for row in normalized:
        key = row['bank_code'], row['year'], row['quarter']
        reference = public.get(key)
        for field in fields:
            candidate = number(row[field])
            old = number(reference[field]) if reference else None
            state = 'OUTSIDE_PUBLIC_COVERAGE' if reference is None else (
                'MISSING_VENDOR' if candidate is None else ('PUBLIC_MISSING' if old is None else
                ('EXACT_VALUE_DEFINITION_REVIEW_PENDING' if candidate == old else 'MISMATCH_REVIEW_REQUIRED')))
            comparisons.append(dict(bank_code=key[0], year=key[1], quarter=key[2], field=field,
                vendor_value=row[field], public_value='' if old is None else str(old), status=state))
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    target = Path(out_root) if out_root else ROOT/'outputs/vendor_intake'
    out = target/stamp
    out.mkdir(parents=True, exist_ok=False)
    # Archive only after all schema/value checks pass. Research panel is never written.
    raw_dir = ROOT/'data/raw/vendor'/stamp if out_root is None else target/'raw'/stamp
    raw_dir.mkdir(parents=True, exist_ok=False)
    archived = raw_dir/f'original_{digest[:16]}{source.suffix.lower()}'
    shutil.copyfile(source, archived)
    archived.chmod(0o444)
    shutil.copyfile(mapping, out/'mapping.json')
    write_csv(out/'candidate_stocks.csv', normalized, ['bank_code', 'year', 'quarter', 'report_scope', *fields])
    write_csv(out/'cell_audit.csv', audit, list(audit[0]) if audit else ['field'])
    write_csv(out/'public_crosscheck.csv', comparisons, ['bank_code','year','quarter','field','vendor_value','public_value','status'])
    (out/'status.json').write_text(json.dumps(dict(status='UNVERIFIED_VENDOR_CANDIDATE',
        source_sha256=digest, archived_original=str(archived), rows=len(normalized), columns=headers, sheet=sheet,
        automatic_merge=False, expense_or_rate_import_supported=False,
        warning='Exact values do not establish definition equivalence; licensed data remain ignored by Git'), indent=2), encoding='utf-8')
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('mapping')
    args = parser.parse_args()
    print(intake(args.source, args.mapping))
