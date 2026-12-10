"""Synthetic format checks using already-reported public values, never FiinPro data."""
from pathlib import Path
import csv, hashlib, importlib.util, json, tempfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('intake', ROOT/'code/40_import_vendor_panel.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
panel = ROOT/'data/processed/pilot_bank_quarter_input_v6.csv'
before = hashlib.sha256(panel.read_bytes()).hexdigest()
with panel.open(encoding='utf-8-sig', newline='') as f:
    first = next(csv.DictReader(f))
with tempfile.TemporaryDirectory(prefix='casa_intake_') as temp:
    temp = Path(temp)
    source, mapping = temp/'mock.csv', temp/'map.json'
    config = dict(report_scope='consolidated', scope_evidence='TEST FORMAT ONLY',
        columns=dict(bank_code='Bank', year='Year', quarter='Q'),
        stocks=dict(demand_deposits_mn=dict(column='Demand', unit='VND_million',
            basis='quarter_end_stock', definition_evidence='TEST: public narrow demand line')))
    mapping.write_text(json.dumps(config), encoding='utf-8')
    def make(value, duplicate=False):
        with source.open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Bank','Year','Q','Demand'])
            row = [first['bank_code'], first['year'], first['quarter'], value]
            writer.writerow(row)
            if duplicate: writer.writerow(row)
    def check(value, state):
        make(value)
        out = module.intake(source, mapping, temp/'out')
        with (out/'public_crosscheck.csv').open(encoding='utf-8-sig') as f:
            assert next(csv.DictReader(f))['status'] == state
    check(first['demand_deposits_mn'], 'EXACT_VALUE_DEFINITION_REVIEW_PENDING')
    check('', 'MISSING_VENDOR')
    check('0', 'MISMATCH_REVIEW_REQUIRED')
    for value, duplicate in [('1,234',False), ('NaN',False), ('-1',False), ('10',True)]:
        make(value, duplicate)
        try: module.intake(source,mapping,temp/'out')
        except ValueError: pass
        else: raise AssertionError('Invalid input accepted')
    from openpyxl import Workbook
    book = Workbook(); book.active.title = 'Export'
    book.active.append(['Bank','Year','Q','Demand'])
    book.active.append([first['bank_code'], int(first['year']), int(first['quarter']), int(first['demand_deposits_mn'])])
    book.save(temp/'mock.xlsx')
    config['sheet'] = 'Export'; mapping.write_text(json.dumps(config),encoding='utf-8')
    module.intake(temp/'mock.xlsx', mapping, temp/'out')
assert hashlib.sha256(panel.read_bytes()).hexdigest() == before
result = 'PASS: CSV/XLSX, exact/missing/zero mismatch, duplicates, locale/nonfinite/negative rejection; public panel unchanged. MOCK FORMAT ONLY.'
(ROOT/'qa/results/vendor_intake_v1.txt').write_text(result,encoding='utf-8')
print(result)
