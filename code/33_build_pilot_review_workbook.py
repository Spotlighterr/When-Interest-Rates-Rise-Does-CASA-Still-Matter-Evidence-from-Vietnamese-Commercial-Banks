"""Create a review workbook from audited CSVs; never replace a prior workbook."""
from pathlib import Path
from datetime import datetime, timezone
import csv, hashlib, json, math, argparse
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--version',type=int,default=3)
    args=parser.parse_args()
    out = ROOT/'outputs/data'
    out.mkdir(parents=True, exist_ok=True)
    target = out/f'CASA_Public_Pilot_v{args.version}.xlsx'
    if target.exists():
        raise FileExistsError('Preserve prior review workbook; select a new version')
    source = ROOT/'data/processed/pilot_bank_quarter_input_v6.csv'
    panel = read(source)
    latest = max((ROOT/'outputs/R_analysis').glob('*/run_status.json'), key=lambda p:p.parent.name)
    status = json.loads(latest.read_text(encoding='utf-8'))
    digest = hashlib.md5(source.read_bytes()).hexdigest()
    assert status['input_md5'] == digest
    raw = [r for p in sorted((ROOT/'data/raw/extracts').glob('*.csv')) for r in read(p)]
    versions = [r for p in sorted((ROOT/'data/raw/version_checks').glob('*.csv')) for r in read(p)]
    annual = read(ROOT/'data/processed/annual_to_quarter_flow_audit_v2.csv')
    audit=json.loads((ROOT/'outputs/public_pilot_validation_v6.json').read_text(encoding='utf-8'))
    assert (len(panel), len(raw), len(annual)) == (audit['bank_quarters'],audit['raw_lines'],audit['q4_flows_derived'])
    assert not any(m['executed'] for m in status['models'].values())
    dictionary = read(ROOT/'data/processed/data_dictionary_v2.csv')
    for row in dictionary:
        if row['field']=='demand_deposits_mn':
            row['definition']='Explicitly labelled customer demand-account balances, VND million; sum reported VND and FX-equivalent components when split. ACB separately labelled nonterm savings excluded; optional alternative audited separately.'
        if row['field'] in ['margin_deposits_mn','special_deposits_mn']:
            row['definition']+=' Where split, sum separately reported VND and FX-equivalent balances; no imputation.'
    derived = read(ROOT/'data/processed/R_derived_data_dictionary_v2.csv')
    for name, rows in [('data_dictionary_v3.csv', dictionary)]:
        path = ROOT/'data/processed'/name
        if path.exists():assert read(path)==rows
        else:
            with path.open('x', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader(); writer.writerows(rows)
    wb = Workbook(); wb.remove(wb.active)

    def sheet(name, rows, numeric=False):
        ws = wb.create_sheet(name)
        fields = list(dict.fromkeys(k for r in rows for k in r))
        ws.append(fields)
        for row in rows:
            values = []
            for field in fields:
                val = row.get(field)
                if val in ('', None, 'NA'):
                    val = None
                elif numeric and isinstance(val, str):
                    try:
                        val = float(val) if '.' in val or 'e' in val.lower() else int(val)
                        if isinstance(val, float) and not math.isfinite(val): val = None
                    except ValueError:
                        pass
                values.append(val)
            ws.append(values)
        ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions
        ws.sheet_view.showGridLines = False
        for cell in ws[1]:
            cell.font = Font(name='Calibri', bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='17365D')
            cell.alignment = Alignment(wrap_text=True, vertical='top')
        ws.row_dimensions[1].height = 36
        for i, field in enumerate(fields, 1):
            ws.column_dimensions[get_column_letter(i)].width = min(54, max(16, len(field)+2))
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.font = Font(name='Calibri', size=11)
                cell.alignment = Alignment(vertical='top')
                if isinstance(cell.value, (int, float)) and not isinstance(cell.value, bool):
                    cell.number_format = '#,##0.########'
                if isinstance(cell.value, str) and cell.value.startswith(('https://', 'http://')):
                    cell.hyperlink = cell.value
                    cell.font = Font(name='Calibri', color='0563C1', underline='single', size=11)
        return ws

    sheet('READ_ME', [dict(item=k, value=v) for k,v in [
        ('Status', 'WORKING PILOT; not the intended 15-20-bank final sample'),
        ('Data', f"{audit['banks']} banks; {len(panel)} bank-quarters, 2020Q1-2024Q4; consolidated"),
        ('Main window', f"{status['models']['H2_demand']['complete_rows']} complete quantity/control rows, 2021Q1-2024Q4"),
        ('Expenses', '64 main-window quarter magnitudes; scope unknown; no funding-cost rates'),
        ('Q4 flows', f"{len(annual)} annual-minus-9M derivations, including ACB 2020 baseline; separately audited"),
        ('Missing', 'Blank cells are missing, never zero; no imputation'),
        ('Raw audit', f'{len(raw)} selected raw values; original strings retained'),
        ('Version checks', '21 matching MB checks; 3 conflicting VPB asset versions'),
        ('Inference', '0 main hypothesis-inference branches executed; 11 skipped. Six genuine-data exploratory point-estimate fits held separately; no p-values or confidence intervals.'),
        ('Source dates', 'Some issuer publication dates remain unresolved'),
        ('Input', source.relative_to(ROOT).as_posix()), ('Input MD5', digest),
        ('Analysis run', latest.parent.relative_to(ROOT).as_posix()),
        ('ACB definition', 'Demand-account line retained; nonterm savings separate. 2023 annual vs later comparative reconciled. Earlier savings split unavailable, never zero-filled.'),
        ('Review boundary', 'Structural reopen and CSV checks; no Excel visual review')]])
    sheet('Panel_input_v6', panel, numeric=True)
    sheet('R_transformed_panel', read(latest.parent/'transformed_panel.csv'), numeric=True)
    sheet('Raw_audit', raw)
    sheet('Version_checks', versions)
    sheet('Q4_flow_audit', annual, numeric=True)
    sheet('Coverage', read(latest.parent/'variable_coverage.csv'), numeric=True)
    sheet('Model_status', list(status['models'].values()))
    sheet('Source_queue', read(ROOT/'data/source_queue_v3.csv'))
    sheet('Input_dictionary', dictionary)
    sheet('R_dictionary', derived)
    sheet('ACB_definition',read(ROOT/'data/processed/ACB_numerator_definition_audit_v1.csv'),numeric=True)
    sheet('HDB_quarantined_notes',read(ROOT/'data/raw/feasibility/HDB_source_note_review_v1.csv'))
    exploratory_file=sorted((ROOT/'outputs/exploratory_public_pilot').glob('*/run_status.json'))[-1]
    exploratory=json.loads(exploratory_file.read_text(encoding='utf-8'))
    assert exploratory['input_md5']==digest and not exploratory['final_hypothesis_tests']
    sheet('Exploratory_coefficients',read(exploratory_file.parent/'point_estimates.csv'),numeric=True)
    sheet('Exploratory_sensitivity',read(exploratory_file.parent/'leave_one_bank_out_sensitivity.csv'),numeric=True)
    wb.save(target)
    check = load_workbook(target, data_only=False)
    assert check['Panel_input_v6'].max_row == len(panel)+1 and check['Raw_audit'].max_row == len(raw)+1
    assert check['Version_checks'].max_row == len(versions)+1 and check['Q4_flow_audit'].max_row == len(annual)+1
    ws = check['Panel_input_v6']
    for row_index, row in enumerate(panel, 2):
        for col_index, field in enumerate(panel[0], 1):
            if row[field] == '': assert ws.cell(row_index, col_index).value is None
    assert not any(c.data_type == 'f' for ws in check for row in ws for c in row)
    meta = dict(created_at_utc=datetime.now(timezone.utc).isoformat(),
                file=target.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                input_md5=digest, sheets={ws.title: ws.max_row-1 for ws in check},
                missing_cells_preserved=True, formula_cells=0, structural_reopen_passed=True,
                visual_review=False, final_submission=False)
    meta['exploratory_fits']=exploratory['fits']
    meta['quarantined_HDB_values']=57
    (out/f'workbook_build_v{args.version}.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    print(json.dumps(meta, indent=2))


if __name__ == '__main__':
    main()
