"""Create local review attachments and verify unchanged empirical package files."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, csv, hashlib, json, shutil, zipfile
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--package-version',type=int,default=7)
    parser.add_argument('--review-version',type=int,default=1);args=parser.parse_args()
    dest=ROOT/f'outputs/submission/Claude_Review_20261209_v{args.review_version}'
    if dest.exists():raise FileExistsError(dest)
    dest.mkdir(parents=True)
    current=ROOT/f'outputs/submission/Group2_Phase2_Package_20261207_v{args.package_version}'
    previous=current.with_name('Group2_Phase2_Package_20261207_v6')
    compared={}
    for sub in ['data','code','results','supplementary']:
        files=[p for p in (previous/sub).rglob('*') if p.is_file()]
        for p in files:
            rel=p.relative_to(previous)
            assert (current/rel).is_file(),str(rel)
            assert sha(p)==sha(current/rel),str(rel)
        compared[sub]=len(files)
    manifest=list(csv.DictReader((current/'MANIFEST_SHA256.csv').open(encoding='utf-8-sig')))
    for row in manifest:assert sha(current/row['path'])==row['sha256'],row['path']
    with zipfile.ZipFile(current.with_suffix('.zip')) as z:assert z.testzip() is None
    for name in ['Group2_Phase2.docx','Group2_Phase2.pdf','Group2_Phase2_Data.xlsx']:
        shutil.copy2(current/name,dest/name)
    sources={
      'Course_Rubric.pdf':'01_PRIMARY_SOURCES/course/Midterm_Assignment_Research_Project.pdf',
      'Instructor_Feedback.docx':'01_PRIMARY_SOURCES/instructor/Nhan_xet_Proposal_Nhom_2.docx',
      'Claude_Review_Prompt.txt':'docs/claude_review_prompt_20261209.txt',
    }
    for name,source in sources.items():shutil.copy2(ROOT/source,dest/name)
    if args.review_version>=3:
        (dest/'Figures').mkdir()
        figure_doc=Document(current/'Group2_Phase2.docx')
        shapes=list(figure_doc.inline_shapes)
        if args.review_version>=8 and len(shapes)==5:shapes=shapes[1:]
        for i,shape in enumerate(shapes,1):
            rid=shape._inline.graphic.graphicData.pic.blipFill.blip.embed
            (dest/'Figures'/f'Figure_{i}.png').write_bytes(figure_doc.part.related_parts[rid].blob)
        (dest/'Sources').mkdir()
        for name in ['DSSW_2026_author_proof.pdf','DSSW_2026_author_proof.json','SBV_Annual_Report_2023_interest_rates_20261209.pdf','VGP_SBV_hikes_source_record_20261209.json']:
            shutil.copy2(ROOT/'data/raw/literature'/name,dest/'Sources'/name)
    model_files={
      'Baseline_Model_Results.csv':'outputs/submission/20261207T212648Z/model_coefficients.csv',
      'Baseline_Wild_Bootstrap.csv':'outputs/submission/20261207T212648Z/wild_bootstrap_pvalues.csv',
      'Quarterly_Expense_Results.csv':'outputs/submission/agy_new_fiinpro_20261208/table_new_fiinpro_main_and_robustness.csv',
      'Quarterly_Wild_Bootstrap.csv':'outputs/submission/agy_new_fiinpro_20261208/table_new_fiinpro_wild_bootstrap_9999.csv',
    }
    (dest/'Result_Checks').mkdir()
    for name,source in model_files.items():shutil.copy2(ROOT/source,dest/'Result_Checks'/name)
    if args.review_version>=2:
        # Include actual runnable code/data, which the earlier review bundle lacked.
        replication=dest/'Replication'
        for sub in ['code','data']:
            shutil.copytree(current/sub,replication/sub)
        for name in ['.Rprofile','renv.lock','Run_Replication.ps1']:
            shutil.copy2(current/name,replication/name)
        helper=Path('outputs/submission/20261207T165620Z/transformed_panel.csv')
        (replication/helper).parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(current/helper,replication/helper)
        for name in ['descriptive_statistics.csv','pretrend_tests.csv','group_quarter_trends.csv','group_regime_means.csv']:
            p=current/'results'/name
            if p.exists():shutil.copy2(p,dest/'Result_Checks'/name)
        for p in (current/'supplementary/agy_new_fiinpro_20261208').glob('*.csv'):
            shutil.copy2(p,dest/'Result_Checks'/p.name)
        if args.review_version>=4:
            evidence=current/'outputs/drafts/2026-12-09_final_language_v1/baseline_pre_event_R_check.csv'
            shutil.copy2(evidence,dest/'Result_Checks'/evidence.name)
            baseline_event=current/'results/event_study_coefficients.csv'
            shutil.copy2(baseline_event,dest/'Result_Checks/baseline_event_study_coefficients.csv')
            (replication/'results').mkdir()
            for name in ['cof_ttm_pct_event_study.rds','event_study_coefficients.csv']:
                shutil.copy2(current/'results'/name,replication/'results'/name)
    if args.review_version>=5:
        for name in ['READ_ME_PVALUES.txt','VERIFY_THREE_PVALUES.csv']:
            shutil.copy2(current/name,dest/name)
        shutil.copytree(current/'Inference_Evidence',dest/'Inference_Evidence')
    if args.review_version>=8:
        shutil.copytree(current/'LaTeX',dest/'LaTeX')
    doc=Document(current/'Group2_Phase2.docx')
    blocks=[]
    for child in doc.element.body:
        if child.tag.endswith('}p'):
            blocks.append(Paragraph(child,doc).text)
        elif child.tag.endswith('}tbl'):
            blocks.extend(' | '.join(c.text for c in row.cells) for row in Table(child,doc).rows)
    (dest/'Article_Text_With_Tables.txt').write_text('\n\n'.join(blocks),encoding='utf-8')
    (dest/'Instructor_Feedback.txt').write_text('\n\n'.join(p.text for p in Document(dest/'Instructor_Feedback.docx').paragraphs),encoding='utf-8')
    notes='''Cach gui Claude de danh gia doc lap

1. Tai len Group2_Phase2.docx va Course_Rubric.pdf.
2. Them Instructor_Feedback.docx neu con cho dinh kem.
3. Mo Claude_Review_Prompt.txt, copy toan bo noi dung lam loi nhac.
4. Neu Claude khong doc duoc bang trong Word, gui Article_Text_With_Tables.txt; de xem hinh va bo cuc, gui PDF.
5. Neu can doi chieu so lieu, them Excel va cac CSV trong Result_Checks.

Ban nop chinh thuc la goi v7 o thu muc ben canh. Day la bo tai lieu de review, khong phai bai moi hay bang diem cua giang vien.
Chua gui bat ky tep nao den Claude, LMS hoac email. Ban tu chon tep de tai len.
Nhan xet AGY duoc giu rieng de Claude danh gia truoc ma khong bi dinh huong boi diem co san.
'''
    notes=notes.replace('v7',f'v{args.package_version}')
    (dest/'HUONG_DAN_GUI_CLAUDE.txt').write_text(notes,encoding='utf-8')
    check=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),
               archive_sha256=sha(current.with_suffix('.zip')),
               preserved_v6_data_code_results_files=compared,
               manifest_files_verified=len(manifest),zip_integrity_passed=True,
               new_model_execution_required=False,
               reason=('Native LaTeX layout and editable Word companion follow the user reference; frozen data, empirical code and numerical outputs byte-identical to replicated v6.' if args.review_version>=8 else 'Editorial text, formatting and plain-font figure rendering only; frozen data, empirical code and numerical outputs byte-identical to replicated v6.'),
               previous_actual_replication='outputs/submission/archive_replication_check_20261207_v6.json')
    (dest.parent/f'editorial_delivery_check_20261209_v{args.package_version}.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
    with zipfile.ZipFile(dest.with_suffix('.zip'),'x',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(dest.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(dest.parent))
    print(json.dumps(check,indent=2))
if __name__=='__main__':main()
