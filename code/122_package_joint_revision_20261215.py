"""Build a private, analysis-only joint-revision submission (v2) without altering earlier deliveries."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import time
from zipfile import ZIP_DEFLATED, ZipFile

import openpyxl
from openpyxl.styles import Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
NAME = 'When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks'
ANALYSIS = ROOT / 'outputs/revision/20261215_analysis_v2'
INPUT = ROOT / 'data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv'
MAIN_R = ROOT / 'code/R/15_casa_analysis_20261215.R'
KEY_CSV = [
    'model_coefficients.csv',
    'wild_bootstrap_pvalues.csv',
    'pretrend_tests.csv',
    'event_study_coefficients.csv',
    'primary_three_window_results.csv',
    'preperiod_placebo.csv',
    'robustness_all_windows.csv',
    'robustness_control_interactions.csv',
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def put_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2)


def copy_file(source: Path, target: Path) -> None:
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    assert sha(source) == sha(target)


def excel_value(value):
    if not isinstance(value, str):
        return value
    if value == '':
        return None
    if value in ('True', 'TRUE'):
        return True
    if value in ('False', 'FALSE'):
        return False
    if re.fullmatch(r'[-+]?\d+', value):
        return int(value)
    if re.fullmatch(r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?', value):
        number = float(value)
        return number if math.isfinite(number) else value
    return value


def make_workbook(source: Path, target: Path) -> dict:
    book = openpyxl.load_workbook(source)
    old_values = {s.title: list(s.values) for s in book}
    rename = {}
    for sheet in book:
        old = sheet.title
        new = 'Legacy_' + old
        if len(new) > 31:
            raise ValueError('Legacy worksheet title too long: ' + old)
        sheet.title = new
        rename[old] = new
    tables = {
        'Main_panel': 'VuDucHuy_Phase2_Main_Panel.csv',
        'Derived_fields': 'derived_analysis_fields.csv',
        'Main_coefficients': 'model_coefficients.csv',
        'Wild_bootstrap': 'wild_bootstrap_pvalues.csv',
        'Primary_3WindowsHolm': 'primary_three_window_results.csv',
        'Robustness_AllWindows': 'robustness_all_windows.csv',
        'Control_Interactions': 'robustness_control_interactions.csv',
        'Robustness_Hike': 'robustness_Hike_summary.csv',
        'Pretrend_tests': 'pretrend_tests.csv',
        'Preperiod_placebo': 'preperiod_placebo.csv',
        'Annual_CASA_check': 'annual_CASA_mean_reversion_check.csv',
        'Model_samples': 'model_sample_counts.csv',
        'Hike_Adjust_contrast': 'direct_Hike_minus_Adjust_contrast.csv',
        'Event_study': 'event_study_coefficients.csv',
        'Missingness': 'coverage_missingness.csv',
        'Bank_samples': 'sample_by_bank.csv',
        'Excluded_8bankyears': 'excluded_eight_bankyears.csv',
    }
    added = {}
    for title, source_csv in [(k, ANALYSIS / v) for k, v in tables.items()] + [('Frozen_input_480', INPUT)]:
        sheet = book.create_sheet(title)
        with source_csv.open(encoding='utf-8-sig', newline='') as handle:
            reader = csv.reader(handle)
            sheet.append(next(reader))
            for row in reader:
                sheet.append([excel_value(value) for value in row])
        sheet.freeze_panes = 'A2'
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='17365D')
            sheet.column_dimensions[cell.column_letter].width = min(42, max(18, len(str(cell.value)) + 2))
        added[title] = {'source': str(source_csv.relative_to(ROOT)), 'rows': sheet.max_row - 1,
                        'columns': sheet.max_column, 'source_sha256': sha(source_csv)}
    book.active = book.sheetnames.index('Main_panel')
    book.save(target)
    check = openpyxl.load_workbook(target, read_only=True)
    for old, new in rename.items():
        assert list(check[new].values) == old_values[old], ('Original cells changed', old)
    assert check['Main_panel'].max_row == 321
    assert check['Derived_fields'].max_row == 321
    assert check['Frozen_input_480'].max_row == 481
    assert check['Wild_bootstrap'].max_row == 27
    assert check['Preperiod_placebo'].max_row == 4
    header = [c.value for c in check['Wild_bootstrap'][1]]
    for row in check['Wild_bootstrap'].iter_rows(min_row=2, values_only=True):
        assert dict(zip(header, row))['draws'] == 9999
    check.close()
    return {'original_sheets_renamed': rename, 'original_cells_preserved': True,
            'added_sheets': added, 'sha256': sha(target)}


def legacy_selection(name: str) -> str | None:
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Unsafe archive member: ' + name)
    if name.endswith('/'):
        return None
    if name.startswith('provenance/') and not name.startswith('provenance/paper_sections_'):
        return name
    if name.startswith(('fiinpro/', 'data/raw/vendor/', 'data/raw/extracts/')):
        return name
    if name.startswith('supplementary/'):
        return 'results/legacy_quarterly/' + name.removeprefix('supplementary/')
    if name in {
        'data/analysis_input.csv', 'data/analysis_cell_lineage.csv', 'data/complete_data_dictionary.csv',
        'data/data_dictionary.csv', 'data/freeze_manifest.json', 'data/main_coverage.csv',
        'data/sample_eligibility.csv', 'data/required_packages.csv',
        'data/STB_six_month_all_deposit_cost_20261207_v1.csv',
        'data/STB_half_year_all_deposit_cost_2020_2024_20261208_v1.csv',
    }:
        return name
    if name.startswith('data/processed/STB_') or name.startswith('data/processed/VCB_'):
        return name
    legacy_result_names = {
        'pretrend_tests.csv', 'event_study_coefficients.csv', 'model_coefficients.csv',
        'wild_bootstrap_pvalues.csv', 'descriptive_statistics.csv', 'group_quarter_trends.csv',
        'group_regime_means.csv', 'bank_joint_changes_2021Q4_2023Q2.csv',
        'STB_matched_scope_six_month_cost.csv', 'sessionInfo.txt', 'run_manifest.json',
        'cof_ttm_pct_event_study.rds', 'log_nonterm_event_study.rds',
        'H1_placebo.rds', 'H2_placebo.rds', 'H1_placebo_sample.csv', 'H2_placebo_sample.csv',
    }
    if name.startswith('results/') and path.name in legacy_result_names:
        return 'results/legacy_baseline/' + path.name
    if name.startswith('logs/R_08_submission_analysis_20261207T165619620245Z'):
        return 'logs/legacy_baseline/' + path.name
    if name == 'code/10_supplementary_all_deposit_cost.R':
        return 'code/legacy/10_supplementary_all_deposit_cost.R'
    return None


def create_manifest(stage: Path) -> list[dict]:
    records = [{'path': p.relative_to(stage).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)}
               for p in sorted(stage.rglob('*')) if p.is_file() and p.name != 'MANIFEST_SHA256.csv']
    path = stage / 'MANIFEST_SHA256.csv'
    with path.open('x', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['path', 'bytes', 'sha256'])
        writer.writeheader()
        writer.writerows(records)
    return records


def write_zip(stage: Path, target: Path) -> dict:
    with ZipFile(target, 'x', ZIP_DEFLATED) as archive:
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(stage).as_posix())
    return verify_zip(target)


def verify_zip(path: Path) -> dict:
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(names) == len(set(names))
        manifest = list(csv.DictReader(io.StringIO(archive.read('MANIFEST_SHA256.csv').decode('utf-8-sig'))))
        assert set(names) == {r['path'] for r in manifest} | {'MANIFEST_SHA256.csv'}
        for row in manifest:
            content = archive.read(row['path'])
            assert len(content) == int(row['bytes'])
            assert hashlib.sha256(content).hexdigest() == row['sha256']
        assert 'data/VuDucHuy_Phase2_Main_Panel.csv' in names
        assert 'data/Group2_Phase2_Main_Panel.csv' not in names
        assert 'code/R/15_casa_analysis_20261215.R' in names
        assert 'code/R/14_teacher_revision_analysis_20261215.R' not in names
        assert not any(n.lower().endswith(('.pptx', '.ppt', '.tex', '.cls', '.sty', '.aux', '.toc'))
                       or any(word in n.lower() for word in ('latex/', 'thuyết trình', 'học bài', 'đọc trước')) for n in names)
    return {'path': str(path), 'sha256': sha(path), 'bytes': path.stat().st_size,
            'manifest_entries_verified': len(manifest), 'CRC_verified': True}


def extracted_replay(candidate: Path, output: Path, rscript: Path) -> dict:
    extracted = output / 'replay'
    extracted.mkdir()
    with ZipFile(candidate) as archive:
        for info in archive.infolist():
            rel = PurePosixPath(info.filename)
            assert not rel.is_absolute() and '..' not in rel.parts
        archive.extractall(extracted)
    frozen = extracted / INPUT.relative_to(ROOT)
    before = sha(frozen)
    environment = os.environ.copy()
    environment['R_LIBS_USER'] = str(ROOT / '.R-library/4.6')
    command = [str(rscript), 'code/R/15_casa_analysis_20261215.R', '9999', 'outputs/replay']
    start = time.monotonic()
    result = subprocess.run(command, cwd=extracted, env=environment, capture_output=True)
    (output / 'replay_stdout.log').write_bytes(result.stdout)
    (output / 'replay_stderr.log').write_bytes(result.stderr)
    (output / 'replay_exitcode.txt').write_text(str(result.returncode), encoding='utf-8')
    if result.returncode != 0:
        raise RuntimeError('Extracted-package R replay failed; inspect replay_stderr.log')
    matches = {}
    for name in KEY_CSV:
        current = extracted / 'results/current' / name
        replayed = extracted / 'outputs/replay' / name
        assert current.read_bytes() == replayed.read_bytes(), ('Replay differs', name)
        matches[name] = {'status': 'BYTE_IDENTICAL', 'sha256': sha(replayed)}
    assert sha(frozen) == before == sha(INPUT)
    return {'status': 'PASS', 'return_code': result.returncode,
            'candidate_zip_sha256': sha(candidate), 'elapsed_seconds': time.monotonic() - start,
            'input_sha256_before_after': before, 'comparison': matches,
            'local_runtime': str(rscript), 'local_library_via_environment_only': True,
            'independent_of_R09_archive': True,
            'command_arguments': command[1:]}


def prepare(args) -> dict:
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    delivery = out / 'delivery'
    delivery.mkdir()
    stage = out / 'replication_stage'
    stage.mkdir()
    source_hashes = {str(p): sha(p) for p in [args.workbook, args.legacy_zip, INPUT, MAIN_R, ROOT / '.Rprofile']}
    workbook = delivery / (NAME + ' - Dữ liệu.xlsx')
    workbook_check = make_workbook(args.workbook, workbook)
    retained = []
    with ZipFile(args.legacy_zip) as old:
        assert old.testzip() is None
        old_manifest = {r['path']: r for r in csv.DictReader(io.StringIO(old.read('MANIFEST_SHA256.csv').decode('utf-8-sig')))}
        for name in old.namelist():
            selected = legacy_selection(name)
            if selected is None:
                continue
            content = old.read(name)
            assert hashlib.sha256(content).hexdigest() == old_manifest[name]['sha256']
            target = stage / selected
            if target.exists():
                raise FileExistsError(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
            retained.append({'source_member': name, 'target_member': selected, 'sha256': sha(target)})
    for source, relative in [
        (INPUT, INPUT.relative_to(ROOT)),
        (MAIN_R, MAIN_R.relative_to(ROOT)),
        (ROOT / '.Rprofile', Path('.Rprofile')),
        (ROOT / 'code/R/package_versions.csv', Path('code/R/package_versions.csv')),
        (ANALYSIS / 'VuDucHuy_Phase2_Main_Panel.csv', Path('data/VuDucHuy_Phase2_Main_Panel.csv')),
        (ANALYSIS / 'derived_analysis_fields.csv', Path('data/derived_analysis_fields.csv')),
    ]:
        copy_file(source, stage / relative)
    for source in ANALYSIS.rglob('*'):
        relative = source.relative_to(ANALYSIS)
        if source.is_file() and relative.parts[0] != 'replay_cli_check':
            copy_file(source, stage / 'results/current' / relative)
    runner = '''param([string]$Rscript = 'Rscript.exe')
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    & $Rscript code/R/15_casa_analysis_20261215.R 9999 outputs/replay
    if ($LASTEXITCODE -ne 0) { throw "R analysis failed with exit code $LASTEXITCODE" }
} finally { Pop-Location }
'''
    (stage / 'Run_Replication.ps1').write_text(runner, encoding='utf-8-sig')
    dependencies = '''source('.Rprofile')
packages <- c('data.table', 'fixest', 'jsonlite', 'dqrng', 'fwildclusterboot')
missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing)) stop('Install required R packages before replication: ', paste(missing, collapse = ', '))
print(vapply(packages, function(x) as.character(packageVersion(x)), character(1)))
'''
    (stage / 'code/R/00_check_dependencies.R').write_text(dependencies, encoding='utf-8')
    spec = {
        'analysis': 'Post-review specification, not preregistered; individual submission by Vu Duc Huy',
        'current_entrypoint': 'code/R/15_casa_analysis_20261215.R',
        'command': 'Rscript code/R/15_casa_analysis_20261215.R 9999 outputs/replay',
        'runtime': 'R 4.6.2 used locally; dependency versions in results/current/sessionInfo.txt',
        'input': str(INPUT.relative_to(ROOT)).replace('\\', '/'),
        'input_sha256': sha(INPUT),
        'input_rows': 480,
        'main_panel_output': 'data/VuDucHuy_Phase2_Main_Panel.csv',
        'main_panel_rows': 320,
        'derived_fields': 'data/derived_analysis_fields.csv',
        'current_results': 'results/current',
        'historical_results': ['results/legacy_baseline', 'results/legacy_quarterly'],
        'historical_result_boundary': 'Historical two-window specifications are archived separately and are not runtime dependencies of R15.',
        'data_licensing': 'Private academic replication; FiinPro source materials are not for public redistribution.',
        'measurement': 'NB151 is reported quarterly deposit-interest expense with scope limitations, not a realized customer-only deposit rate.',
        'bootstrap': {'draws_each': 9999, 'weights': 'Webb six-point', 'null_imposed': True, 'tests': 26},
        'preperiod_placebos': 3,
        'workbook': workbook_check,
    }
    put_json(stage / 'REPLICATION_SPEC.json', spec)
    put_json(stage / 'qa/legacy_retention_sha256.json', retained)
    create_manifest(stage)
    candidate = out / 'replication_candidate.zip'
    candidate_check = write_zip(stage, candidate)
    replay_check = extracted_replay(candidate, out, args.rscript)
    put_json(stage / 'qa/extracted_package_replay_check.json', replay_check)
    for name in ['replay_stdout.log', 'replay_stderr.log', 'replay_exitcode.txt']:
        copy_file(out / name, stage / 'qa' / name)
    old_manifest_path = stage / 'MANIFEST_SHA256.csv'
    old_manifest_path.rename(out / 'candidate_MANIFEST_SHA256.csv')
    create_manifest(stage)
    replication = delivery / (NAME + ' - Tái lập.zip')
    final_check = write_zip(stage, replication)
    with ZipFile(candidate) as before, ZipFile(replication) as after:
        for member in ['code/R/15_casa_analysis_20261215.R', str(INPUT.relative_to(ROOT)).replace('\\', '/'), '.Rprofile']:
            assert before.read(member) == after.read(member)
    for path, expected in source_hashes.items():
        assert sha(Path(path)) == expected, ('Source modified', path)
    record = {'status': 'PREPARED', 'output': str(out), 'delivery': str(delivery),
              'workbook': {'path': str(workbook), **workbook_check},
              'replication': final_check, 'candidate': candidate_check, 'extracted_replay': replay_check,
              'source_sha256_unchanged': source_hashes, 'legacy_payloads_retained': len(retained),
              'excluded_nested_duplicate': 'replay_cli_check', 'no_Group2_current_alias': True}
    put_json(out / 'prepared_check.json', record)
    return record


def finalize(args, prepared: dict) -> dict:
    out = args.output.resolve()
    delivery = Path(prepared['delivery'])
    report_pdf = args.report_dir / 'VuDucHuy_Phase2.pdf'
    report_docx = args.report_dir / (NAME + '.docx')
    pdf_hash, docx_hash = sha(report_pdf), sha(report_docx)
    copy_file(report_pdf, delivery / (NAME + '.pdf'))
    copy_file(report_docx, delivery / (NAME + '.docx'))
    for path in args.metadata:
        if path.suffix.lower() != '.json':
            raise ValueError('Only JSON report metadata is accepted')
        copy_file(path, out / 'report_metadata' / path.name)
    files = sorted(delivery.iterdir())
    assert len(files) == 4 and all(p.is_file() for p in files)
    assert {p.suffix for p in files} == {'.pdf', '.docx', '.xlsx', '.zip'}
    outer = out / (NAME + ' - Bộ nộp 20261215 v2.zip')
    with ZipFile(outer, 'x', ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.name)
    with ZipFile(outer) as archive:
        assert archive.testzip() is None and len(archive.namelist()) == 4
        for path in files:
            assert archive.read(path.name) == path.read_bytes()
    assert sha(report_pdf) == pdf_hash and sha(report_docx) == docx_hash
    record = {'status': 'COMPLETED', 'outer_zip': str(outer), 'outer_zip_sha256': sha(outer),
              'outer_zip_bytes': outer.stat().st_size,
              'root_files': [{'name': p.name, 'sha256': sha(p), 'bytes': p.stat().st_size} for p in files],
              'replication': prepared['replication'], 'extracted_replay': prepared['extracted_replay'],
              'source_files_untouched': True, 'Downloads_written': False, 'Git_modified': False,
              'excluded': ['slides', 'LaTeX', 'study guide', 'outer README'],
              'report_source': {'directory': str(args.report_dir), 'pdf_sha256': pdf_hash, 'docx_sha256': docx_hash}}
    put_json(out / 'submission_check.json', record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/revision/20261215_submission_v2')
    parser.add_argument('--report-dir', type=Path, default=ROOT / 'outputs/revision/20261215_report_v7')
    parser.add_argument('--workbook', type=Path, default=Path.home() / 'Downloads' / (NAME + ' - Vũ Đức Huy') / (NAME + ' - Dữ liệu.xlsx'))
    parser.add_argument('--legacy-zip', type=Path, default=ROOT / 'outputs/handoff/20261214_submission_v1' / (NAME + ' - Tái lập.zip'))
    parser.add_argument('--rscript', type=Path, default=Path('D:/Another/R-runtime/R-4.6.2/bin/Rscript.exe'))
    parser.add_argument('--metadata', type=Path, action='append', default=[])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare-only', action='store_true')
    mode.add_argument('--finalize-only', action='store_true')
    args = parser.parse_args()
    if args.finalize_only:
        prepared = json.loads((args.output / 'prepared_check.json').read_text(encoding='utf-8'))
    else:
        prepared = prepare(args)
    result = prepared if args.prepare_only else finalize(args, prepared)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
