"""Package article, frozen reported inputs, executed R code and runtime evidence."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,csv,json,hashlib,shutil,zipfile,re
import openpyxl
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def excel_value(value):
    if not isinstance(value,str):return value
    if value in ('True','TRUE'):return True
    if value in ('False','FALSE'):return False
    if re.fullmatch(r'[-+]?\d+',value):return int(value)
    if re.fullmatch(r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?',value):return float(value)
    return value
def main():
    a=argparse.ArgumentParser();a.add_argument('--article-version',type=int,default=10);a.add_argument('--package-version',type=int,default=1)
    a.add_argument('--agy-output',help='Dated AGY supplementary output directory to include with its scripts and runtime evidence')
    args=a.parse_args()
    article=ROOT/f'outputs/drafts/2026-12-07/Group2_Phase2_v{args.article_version}.docx'
    build=json.loads((article.parent/f'article_build_v{args.article_version}.json').read_text(encoding='utf-8'))
    quarterly=json.loads((ROOT/build['quarterly_integration']).read_text(encoding='utf-8-sig')) if build.get('quarterly_integration') else None
    run=ROOT/build['analysis_run'];meta=json.loads((run/'run_manifest.json').read_text(encoding='utf-8'))
    inputpath=ROOT/meta['input'];freeze=inputpath.parent
    dest=ROOT/f'outputs/submission/Group2_Phase2_Package_20261207_v{args.package_version}'
    if dest.exists():raise FileExistsError('Preserve prior package version')
    dest.mkdir(parents=True)
    copy(article,dest/'Group2_Phase2.docx')
    pdf=article.with_suffix('.pdf')
    if not pdf.exists():raise FileNotFoundError('Export and inspect PDF before packaging')
    copy(pdf,dest/'Group2_Phase2.pdf')
    copy(inputpath,dest/'data/analysis_input.csv')
    full=read(inputpath);mainrows=[r for r in full if r['eligible_main']=='True' and 2021<=int(r['year'])<=2024]
    assert len(mainrows)==320
    write(dest/'data/Group2_Phase2_Main_Panel.csv',mainrows)
    for name in ['data_dictionary.csv','sample_eligibility.csv','freeze_manifest.json']:copy(freeze/name,dest/'data'/name)
    for name in ['complete_data_dictionary.csv','main_coverage.csv','analysis_cell_lineage.csv','required_packages.csv']:
        copy(freeze/name,dest/'data'/name)
    copy(ROOT/'code/R/09_submission_dependencies.R',dest/'code/00_check_environment.R')
    copy(ROOT/'code/R/10_supplementary_all_deposit_cost.R',dest/'code/10_supplementary_all_deposit_cost.R')
    base_case=ROOT/'data/processed/STB_six_month_all_deposit_cost_20261207_v1.csv'
    case=ROOT/build.get('matched_scope_case_file','data/processed/STB_six_month_all_deposit_cost_20261207_v1.csv')
    if base_case.exists():copy(base_case,dest/'data'/base_case.name)
    if case.exists() and case!=base_case:copy(case,dest/'data'/case.name)
    for path in (ROOT/'data/processed').glob('STB_six_month_all_deposit_audit*.csv'):copy(path,dest/'provenance'/path.name)
    copy(ROOT/'code/Run-Submission-Replication.ps1',dest/'Run_Replication.ps1')
    for path in [ROOT/'code/R/08_submission_analysis.R',ROOT/'.Rprofile',ROOT/'renv.lock']:
        copy(path,dest/('code/08_submission_analysis.R' if path.name=='08_submission_analysis.R' else path.name))
    for path in run.iterdir():
        if path.is_file():copy(path,dest/'results'/path.name)
    book=openpyxl.Workbook();book.remove(book.active)
    for title,rows in [('Main_panel',mainrows),('Full_input',full),('Data_dictionary',read(freeze/'data_dictionary.csv')),('All_fields',read(freeze/'complete_data_dictionary.csv')),('Cell_lineage',read(freeze/'analysis_cell_lineage.csv')),('Coverage',read(freeze/'main_coverage.csv')),('Eligibility',read(freeze/'sample_eligibility.csv')),('Main_coefficients',[r for r in read(run/'model_coefficients.csv') if r['model'] in ['H1_cof_ttm','H2_reported_nonterm','CASA_share']]),('Wild_bootstrap',read(run/'wild_bootstrap_pvalues.csv')),('Descriptives',read(run/'descriptive_statistics.csv'))]:
        sheet=book.create_sheet(title);keys=list(rows[0]);sheet.append(keys)
        for r in rows:sheet.append([excel_value(r.get(k,'')) for k in keys])
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
        for cell in sheet[1]:sheet.column_dimensions[cell.column_letter].width=24
    if case.exists():
        case_data=read(case);sheet=book.create_sheet('Matched_scope_6M');keys=list(case_data[0]);sheet.append(keys)
        for r in case_data:sheet.append([excel_value(r.get(k,'')) for k in keys])
        sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
    if quarterly:
        for entry in quarterly['excel_tables']:
            rows=read(ROOT/entry['path']);sheet=book.create_sheet(entry['sheet'])
            keys=list(rows[0]);sheet.append(keys)
            for r in rows:sheet.append([excel_value(r.get(k,'')) for k in keys])
            sheet.freeze_panes='A2';sheet.auto_filter.ref=sheet.dimensions
            for cell in sheet[1]:sheet.column_dimensions[cell.column_letter].width=24
    book.save(dest/'Group2_Phase2_Data.xlsx')
    inventory=ROOT/'outputs/vendor_intake/20261207T081524074007Z/file_inventory.csv'
    for row in read(inventory):
        source=ROOT/row['original_copy'];assert sha(source)==row['sha256']
        copy(source,dest/'provenance/original_provider_workbooks'/source.name)
    copy(inventory,dest/'provenance/provider_file_inventory.csv')
    copy(inventory.parent/'original_cell_audit.csv',dest/'provenance/provider_original_cell_audit.csv')
    sourcecollection=ROOT/json.loads((freeze/'freeze_manifest.json').read_text(encoding='utf-8'))['input_source']
    for name in ['collected_cell_provenance.csv','expense_completion_queue.csv','secondary_value_quarantine.csv','primary_value_conflicts.csv']:
        p=sourcecollection.parent/name
        if p.exists():copy(p,dest/'provenance'/name)
    for name in ['data/source_exclusions_20261207_v1.csv','data/processed/ABB_2024Q2_extract_supersession_v1.json','docs/literature_source_manifest_v2.csv','docs/paper_sections_20261207_front.json','docs/paper_sections_20261207_results.json','docs/paper_sections_20261207_results_v2.json','logs/NAB_balance_unit_corrections_20261207_v1.json']:
        p=ROOT/name
        if p.exists():copy(p,dest/'provenance'/p.name)
    sourceindex=[]
    for path in sorted((ROOT/'data/raw/metadata').glob('*.json')):
        r=json.loads(path.read_text(encoding='utf-8-sig'))
        if 'source_id' not in r:continue
        sourceindex.append({k:r.get(k,'') for k in ['source_id','bank','period','report_scope','report_title','publication_date','source_url','sha256','pdf_pages']})
    write(dest/'provenance/source_pdf_index.csv',sourceindex)
    for path in (ROOT/'data/raw/extracts').glob('*.csv'):copy(path,dest/'provenance/immutable_extracts'/path.name)
    for path in (ROOT/'data/processed').glob('agent_*expense*'):
        if path.is_file():copy(path,dest/'provenance/supplementary_expense_reviews'/path.name)
    for path in (ROOT/'logs').glob('R_08_submission_analysis_*'):
        copy(path,dest/'logs'/path.name)
    for name in ['antigravity_dispatch_ack_20261207.json','antigravity_cli_dispatch_20261207.json','antigravity_cli_status_20261207.json','antigravity_data_intake_20261207.json','antigravity_BID_text_report_20261207.txt']:
        path=ROOT/'logs'/name
        if path.exists():copy(path,dest/'logs'/name)
    for path in (ROOT/'logs').glob('antigravity_scope*'):
        if path.is_file():copy(path,dest/'logs'/path.name)
    if args.agy_output:
        supplement=ROOT/args.agy_output
        if not supplement.is_dir():raise FileNotFoundError(supplement)
        for path in supplement.rglob('*'):
            if path.is_file():copy(path,dest/'supplementary/agy_neon_20261208'/path.relative_to(supplement))
        ack=ROOT/'logs/antigravity_neon_ack_20261208.json'
        if ack.exists():copy(ack,dest/'logs'/ack.name)
        for name in ['agent_stb_vcb_matched_scope_20261208.py','run_supplementary_stb_vcb_20261208.R']:
            copy(ROOT/'code'/name,dest/'code'/name)
        for name in ['STB_half_year_all_deposit_cost_2020_2024_20261208_v1.csv','STB_annual_all_deposit_cost_2020_2024_20261208_v1.csv','VCB_2022Q2_Q3_scope_resolution_20261208_v1.csv']:
            copy(ROOT/'data/processed'/name,dest/'data/processed'/name)
        # The supplementary script compares the accounting series with this
        # frozen helper panel; preserve its original relative input location.
        comparison=Path('outputs/submission/20261207T165620Z/transformed_panel.csv')
        copy(ROOT/comparison,dest/comparison)
        (dest/'supplementary/agy_neon_20261208/REPLICATION.txt').write_text(
            'From the package root, run:\nRscript code/run_supplementary_stb_vcb_20261208.R\n'
            'Inputs are in data/processed/ and the supplied frozen helper panel.\n'
            'Outputs go to outputs/submission/agy_neon_20261208/.\n'
            'The Python source-extraction script requires the original PDFs and source-page images indexed in provenance/.\n'
            'H2 expenses are derived as audited FY minus reviewed H1 of the same year and stated scope.\n'
            'The status ZERO_RESTATEMENT_VERIFIED refers to observed stock continuity; it does not prove that interim expense flows were never restated.\n',encoding='utf-8')
    copy(ROOT/'data/expense_scope_exclusions_20261207_v1.csv',dest/'provenance/expense_scope_exclusions_20261207_v1.csv')
    if quarterly:
        extra=ROOT/quarterly['directory']
        for path in extra.rglob('*'):
            if path.is_file():copy(path,dest/'supplementary/agy_new_fiinpro_20261208'/path.relative_to(extra))
        for relative in quarterly['package_files']:
            source=(ROOT/relative).resolve()
            assert source.is_relative_to(ROOT.resolve()) and source.is_file(),relative
            copy(source,dest/relative)
        inventory=json.loads((extra/'original_export_inventory.json').read_text(encoding='utf-8'))
        for entry in inventory:
            source=ROOT/entry['raw_copy'];assert sha(source)==entry['sha256']
            copy(source,dest/entry['raw_copy']);copy(source,dest/entry['original'])
        copy(ROOT/build['quarterly_integration'],dest/'provenance/quarterly_integration.json')
        copy(ROOT/'logs/antigravity_neon_new_fiinpro_ack_20261208.json',dest/'logs/antigravity_neon_new_fiinpro_ack_20261208.json')
    copy(article.parent/f'article_build_v{args.article_version}.json',dest/'logs/article_build.json')
    review=article.parent/f'article_review_v{args.article_version}.json'
    if review.exists():copy(review,dest/'logs/article_review.json')
    pdf_audit=article.with_suffix('.pdf_export.json')
    if pdf_audit.exists():copy(pdf_audit,dest/'logs/pdf_export.json')
    readme='''GROUP 2 — PHASE 2 RESEARCH PAPER
Prepared 7 December 2026. Student: Vũ Đức Huy, 2412340057.

FILES TO SUBMIT
1. Group2_Phase2.pdf or Group2_Phase2.docx — completed English article.
2. Group2_Phase2_Data.xlsx and data/Group2_Phase2_Main_Panel.csv — 320 estimation observations.
3. code/08_submission_analysis.R, data/analysis_input.csv, .Rprofile and results/ — replication.

INTERPRETATION
The article estimates associations for 20 banks during 2021–2024 with observed 2020 exposure.
COF TTM is a provider-reported broad average funding-cost proxy; it is NOT a customer-only quarterly deposit rate.
NB121 is the reported non-term line; savings-inclusive coverage is not uniform across banks.
The preferred broad CASA concept and the available operational measure are distinguished in the article.
No causal effect, identified composition/repricing decomposition, or statistically established funding protection is claimed.
VAB fails the prespecified baseline-coverage rule. Agribank was excluded by the researcher.

REPLICATION
Open a terminal in this folder. With R and required packages installed, run:
Rscript code/00_check_environment.R
Rscript code/08_submission_analysis.R data/analysis_input.csv 9999
Windows users can also run Run_Replication.ps1 with the installed Rscript path.
If packages are missing, the explicit setup command is:
Rscript code/00_check_environment.R --install
Required packages: data.table, fixest, jsonlite, dqrng, fwildclusterboot.
Recorded versions are in data/required_packages.csv; the helper reports version differences.
The recorded R session and package versions are in results/sessionInfo.txt.
Install missing packages using CRAN and, if necessary for fwildclusterboot, https://s3alfisc.r-universe.dev.
The program creates a fresh outputs/submission/<timestamp>/ directory; earlier results are preserved.
The full input also contains baseline/helper years and the excluded collection bank. Do not mistake its 504 rows for the 320-row estimation sample.
The executed software is R, not Stata. Real stdout/stderr and return codes are in logs/.

SOURCE EVIDENCE AND PRIVACY
The supplied licensed workbook snapshots are for the researcher's course submission and verification, not public redistribution.
Workbook hashes and original Excel-cell coordinates are in provenance/.
data/analysis_cell_lineage.csv links 1600 actual provider cells for the 20 eligible banks in 2020–2024.
data/complete_data_dictionary.csv documents every input field; main_coverage.csv counts observed/missing values.
Source PDFs remain in the working project's data/raw/reports directory. They are not all zipped because of size;
provenance/source_pdf_index.csv records their URLs and hashes. Model replication uses the supplied frozen inputs and does not require downloading all PDFs.
Immutable extracts can contain superseded drafts; use the correction/supersession records and the supplied frozen input, never pool every raw CSV automatically.
No passwords, OTPs, cookies or login tokens are included.
The student remains responsible for the interpretation and submission. This package has not been uploaded to an LMS.
'''
    if quarterly:
        readme+='\nNEW QUARTERLY FIINPRO EVIDENCE (8 December 2026)\n'+quarterly['package_readme']+'\n'
    if build.get('layout_readme'):readme+='\n'+build['layout_readme']+'\n'
    (dest/'READ_ME_FIRST.txt').write_text(readme,encoding='utf-8-sig')
    guide='''BỘ NỘP BÀI NHÓM 2 — 07/12/2026

Nộp báo cáo Group2_Phase2.pdf (hoặc Word), file dữ liệu Group2_Phase2_Data.xlsx, và code R kèm data/analysis_input.csv.
Có thể gửi toàn bộ ZIP để giữ đủ code, bảng kết quả và nguồn đối soát. Chưa có thao tác nộp LMS/email nào.

Bài có kết quả thực trên 20 ngân hàng, 320 quan sát; không phải bản đề cương chờ dữ liệu.
Kết quả không chứng minh CASA ban đầu cao giúp chi phí vốn tăng ít hơn hoặc giữ tiền gửi tốt hơn.
Chi phí vốn dùng chỉ tiêu TTM của FiinPro, không gọi là lãi tiền gửi khách hàng riêng từng quý.
Phần định nghĩa CASA và thiếu dữ liệu phân rã được trình bày rõ trong bài.

Trước khi nộp, đọc Abstract và Conclusion để nắm kết luận; kiểm tra tên/mã sinh viên và đúng nơi nộp theo hướng dẫn của thầy.
Không cần tự chạy lại nếu chỉ nộp. Hướng dẫn chạy để giảng viên kiểm chứng ở READ_ME_FIRST.txt.
'''
    (dest/'HUONG_DAN_NOP_BAI.txt').write_text(guide,encoding='utf-8-sig')
    for entry in build.get('reviewer_evidence',[]):
        source=(ROOT/entry['source']).resolve()
        target=(dest/entry['destination']).resolve()
        assert source.is_relative_to(ROOT.resolve()) and source.is_file()
        assert target.is_relative_to(dest.resolve()) and not target.exists()
        copy(source,target)
    manifest=[]
    for path in sorted(dest.rglob('*')):
        if path.is_file():manifest.append(dict(path=path.relative_to(dest).as_posix(),bytes=path.stat().st_size,sha256=sha(path)))
    write(dest/'MANIFEST_SHA256.csv',manifest)
    zip_path=dest.with_suffix('.zip')
    if zip_path.exists():raise FileExistsError(zip_path)
    with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for path in sorted(dest.rglob('*')):
            if path.is_file():z.write(path,arcname=path.relative_to(dest.parent))
    with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
    result=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),package=dest.relative_to(ROOT).as_posix(),zip=zip_path.relative_to(ROOT).as_posix(),zip_bytes=zip_path.stat().st_size,zip_sha256=sha(zip_path),files=len(manifest)+1,main_observations=320,main_banks=20,submitted_to_lms=False)
    (dest.parent/f'package_build_v{args.package_version}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
