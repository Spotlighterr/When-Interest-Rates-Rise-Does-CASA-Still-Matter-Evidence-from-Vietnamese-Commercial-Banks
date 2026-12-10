"""Actual R checkpoint, ZIP presence proof, and bounded reference accessibility audit."""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import argparse,csv,hashlib,json,re,subprocess,time,zipfile
from urllib.parse import quote
import requests
from docx import Document

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/submission/inference_evidence_20261210_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_csv(p,rows):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def check_url(url):
    try:
        with requests.get(url,timeout=(8,16),allow_redirects=True,stream=True) as r:
            return dict(url=url,http_status=r.status_code,final_url=r.url,content_type=r.headers.get('Content-Type',''),
                        result='ACCESSIBLE' if r.status_code in (200,206) else 'ACCESS_NOT_CONFIRMED',error='')
    except requests.RequestException as e:
        return dict(url=url,http_status='',final_url='',content_type='',result='ACCESS_NOT_CONFIRMED',error=type(e).__name__)
def check_doi(doi):
    try:
        r=requests.get('https://api.crossref.org/works/'+quote(doi,safe=''),timeout=(8,16))
        r.raise_for_status();m=r.json()['message']
        return dict(doi=doi,result='REGISTRY_RECORD_FOUND',title='; '.join(m.get('title',[])),
                    journal='; '.join(m.get('container-title',[])),volume=m.get('volume',''),issue=m.get('issue',''),
                    pages=m.get('page',''),year=m.get('published',{}).get('date-parts',[['']])[0][0],error='')
    except (requests.RequestException,ValueError,KeyError) as e:
        return dict(doi=doi,result='REGISTRY_NOT_CONFIRMED',title='',journal='',volume='',issue='',pages='',year='',error=type(e).__name__)
def main():
    global OUT
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=2);args=parser.parse_args()
    OUT=ROOT/f'outputs/submission/inference_evidence_20261210_v{args.version}'
    OUT.mkdir(parents=True,exist_ok=False)
    cmd=[r'D:\Another\R-runtime\R-4.6.2\bin\Rscript.exe','code/R/13_export_inference_evidence_20261210.R',OUT.relative_to(ROOT).as_posix()]
    start=time.monotonic();run=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (OUT/'R_inference_stdout.log').write_text(run.stdout,encoding='utf-8')
    (OUT/'R_inference_stderr.log').write_text(run.stderr,encoding='utf-8')
    manifest=dict(executed_at_utc=datetime.now(timezone.utc).isoformat(),command=cmd,return_code=run.returncode,elapsed_seconds=time.monotonic()-start,
                  model_sha256=sha(ROOT/'outputs/submission/20261207T212648Z/cof_ttm_pct_event_study.rds'),
                  original_CSV_sha256=sha(ROOT/'outputs/submission/20261207T212648Z/event_study_coefficients.csv'),
                  R_script_sha256=sha(ROOT/'code/R/13_export_inference_evidence_20261210.R'),coefficients_reestimated=False)
    (OUT/'execution_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    if run.returncode:raise RuntimeError(run.stdout+'\n'+run.stderr)
    checks=[]
    for archive,suffixes in [
      ('outputs/submission/Claude_Review_20261209_v4.zip',['Result_Checks/baseline_pre_event_R_check.csv','Result_Checks/baseline_event_study_coefficients.csv']),
      ('outputs/submission/Group2_Phase2_Package_20261207_v10.zip',['outputs/drafts/2026-12-09_final_language_v1/baseline_pre_event_R_check.csv','results/event_study_coefficients.csv'])]:
        with zipfile.ZipFile(ROOT/archive) as z:
            for suffix in suffixes:
                found=[n for n in z.namelist() if n.endswith('/'+suffix)]
                assert len(found)==1,(archive,suffix,found)
                checks.append(dict(archive=archive,entry=found[0],bytes=z.getinfo(found[0]).file_size,sha256=hashlib.sha256(z.read(found[0])).hexdigest(),present=True))
    (OUT/'previous_ZIP_presence_proof.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    d=Document(ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v27.docx')
    ps=d.paragraphs;start=next(i for i,p in enumerate(ps) if p.text=='References');end=next(i for i,p in enumerate(ps) if p.text.startswith('Appendix A.'))
    refs=[p.text for p in ps[start+1:end] if p.text.strip()]
    urls=sorted(set(u for t in refs for u in re.findall(r'https?://\S+',t)))
    dois=sorted(set(u.split('doi.org/',1)[1] for u in urls if 'doi.org/' in u))
    with ThreadPoolExecutor(max_workers=6) as pool:
        accesses=list(pool.map(check_url,urls));registry=list(pool.map(check_doi,dois))
    write_csv(OUT/'reference_URL_accessibility.csv',accesses)
    write_csv(OUT/'DOI_registry_metadata.csv',registry)
    print(json.dumps(dict(return_code=run.returncode,previous_ZIP_entries_confirmed=len(checks),reference_URLs=len(urls),
                          accessible_URLs=sum(x['result']=='ACCESSIBLE' for x in accesses),DOI_records_found=sum(x['result']=='REGISTRY_RECORD_FOUND' for x in registry),
                          output=OUT.relative_to(ROOT).as_posix()),indent=2))
if __name__=='__main__':main()
