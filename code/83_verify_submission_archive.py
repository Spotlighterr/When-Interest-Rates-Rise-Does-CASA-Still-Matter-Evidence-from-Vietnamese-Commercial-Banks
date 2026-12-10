"""Execute the actual zipped program and frozen inputs from a separate extraction."""
from pathlib import Path
from datetime import datetime,timezone
import csv,json,hashlib,zipfile,subprocess,os,argparse
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=1);args=parser.parse_args()
    archive=ROOT/f'outputs/submission/Group2_Phase2_Package_20261207_v{args.version}.zip'
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    work=ROOT/'outputs/submission'/('verification_'+stamp);work.mkdir()
    with zipfile.ZipFile(archive) as z:
        for entry in z.namelist():
            target=(work/entry).resolve();assert target.is_relative_to(work.resolve())
        z.extractall(work)
    package=work/f'Group2_Phase2_Package_20261207_v{args.version}'
    with (package/'MANIFEST_SHA256.csv').open(encoding='utf-8-sig',newline='') as f:records=list(csv.DictReader(f))
    for r in records:assert sha(package/r['path'])==r['sha256']
    env=dict(os.environ,LC_ALL='C',R_LIBS_USER=str(ROOT/'.R-library/4.6'))
    command=['D:/Another/R-runtime/R-4.6.2/bin/Rscript.exe','code/08_submission_analysis.R','data/analysis_input.csv','9999']
    if (package/'Run_Replication.ps1').exists():
        command=['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File','Run_Replication.ps1','-RscriptPath','D:/Another/R-runtime/R-4.6.2/bin/Rscript.exe']
    result=subprocess.run(command,cwd=package,env=env,capture_output=True)
    (work/'replication_stdout.log').write_bytes(result.stdout);(work/'replication_stderr.log').write_bytes(result.stderr)
    if result.returncode:raise RuntimeError(result.stderr.decode('utf-8',errors='replace'))
    produced=next((package/'outputs/submission').glob('*/run_manifest.json')).parent
    comparisons={}
    check_files=['model_coefficients.csv','wild_bootstrap_pvalues.csv','pretrend_tests.csv','descriptive_statistics.csv','group_regime_means.csv','bank_joint_changes_2021Q4_2023Q2.csv']
    if (package/'results/STB_matched_scope_six_month_cost.csv').exists():check_files.append('STB_matched_scope_six_month_cost.csv')
    for name in check_files:
        same=sha(produced/name)==sha(package/'results'/name);comparisons[name]=same;assert same,name
    supplementary=None
    if (package/'code/run_supplementary_stb_vcb_20261208.R').exists():
        supplement_command=['D:/Another/R-runtime/R-4.6.2/bin/Rscript.exe','code/run_supplementary_stb_vcb_20261208.R']
        supplement_result=subprocess.run(supplement_command,cwd=package,env=env,capture_output=True)
        (work/'supplementary_stdout.log').write_bytes(supplement_result.stdout)
        (work/'supplementary_stderr.log').write_bytes(supplement_result.stderr)
        if supplement_result.returncode:raise RuntimeError(supplement_result.stderr.decode('utf-8',errors='replace'))
        checks={}
        for name in ['table1_stb_half_year_all_deposit_cost_2020_2024.csv','table2_stb_regime_summary_2020_2024.csv','table2b_stb_annual_all_deposit_vs_cofttm_2020_2024.csv','table3_vcb_2022q2_q3_scope_audit.csv','stb_vcb_supplementary_metrics.json']:
            same=sha(package/'outputs/submission/agy_neon_20261208'/name)==sha(package/'supplementary/agy_neon_20261208'/name)
            checks[name]=same;assert same,name
        supplementary=dict(command=supplement_command,return_code=supplement_result.returncode,result_comparisons=checks)
    quarterly=None
    integration=package/'provenance/quarterly_integration.json'
    if integration.exists():
        q=json.loads(integration.read_text(encoding='utf-8-sig'))
        script=(package/q['r_script']).resolve();assert script.is_relative_to(package.resolve()) and script.is_file()
        q_command=['D:/Another/R-runtime/R-4.6.2/bin/Rscript.exe',q['r_script'],'9999']
        q_result=subprocess.run(q_command,cwd=package,env=env,capture_output=True)
        (work/'quarterly_stdout.log').write_bytes(q_result.stdout);(work/'quarterly_stderr.log').write_bytes(q_result.stderr)
        if q_result.returncode:raise RuntimeError(q_result.stderr.decode('utf-8',errors='replace'))
        q_checks={}
        for name in q['replication_outputs']:
            same=sha(package/q['directory']/name)==sha(package/'supplementary/agy_new_fiinpro_20261208'/name)
            q_checks[name]=same;assert same,name
        quarterly=dict(command=q_command,return_code=q_result.returncode,result_comparisons=q_checks)
    report=dict(verified_at_utc=datetime.now(timezone.utc).isoformat(),archive=archive.relative_to(ROOT).as_posix(),archive_sha256=sha(archive),manifest_files_verified=len(records),executed_from_separately_extracted_archive=True,command=command,return_code=result.returncode,dependency_library='Existing installed project R package library supplied through R_LIBS_USER; no source files used outside archive',all_result_files_byte_identical=True,result_comparisons=comparisons,logs_directory=work.relative_to(ROOT).as_posix(),clean_machine_dependency_installation_tested=False)
    report['supplementary_replication']=supplementary
    report['quarterly_replication']=quarterly
    (ROOT/f'outputs/submission/archive_replication_check_20261207_v{args.version}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
