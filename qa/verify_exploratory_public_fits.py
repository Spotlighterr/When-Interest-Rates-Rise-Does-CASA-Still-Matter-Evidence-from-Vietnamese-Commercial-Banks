"""Independently reproduce all real-pilot FE point estimates with NumPy dummies."""
from pathlib import Path
import csv, hashlib, json
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
statuses=sorted((ROOT/'outputs/exploratory_public_pilot').glob('*/run_status.json'))
assert statuses
status_file=statuses[-1];out=status_file.parent
status=json.loads(status_file.read_text(encoding='utf-8'))
assert status['real_data'] and not status['final_hypothesis_tests'] and status['primary_pipeline_gates_unchanged']
assert hashlib.md5((ROOT/status['input']).read_bytes()).hexdigest()==status['input_md5']
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
rows=read(out/'estimation_sample.csv');estimates=read(out/'point_estimates.csv')
groups=sorted({(r['specification'],r['excluded_bank']) for r in estimates})
assert len(groups)==6 and len(rows)==64 and len({r['bank_code'] for r in rows})==4
max_error=0
for specification,omitted in groups:
    sample=[r for r in rows if omitted=='NONE' or r['bank_code']!=omitted]
    terms=['exp_tight','exp_ease']+(['lag_log_assets','lag_ldr'] if 'lagged_controls' in specification else [])
    banks=sorted({r['bank_code'] for r in sample})
    quarters=sorted({(int(r['year']),int(r['quarter'])) for r in sample})
    matrix=np.array([[1,*[float(r[t]) for t in terms],*[float(r['bank_code']==b) for b in banks[1:]],
        *[float((int(r['year']),int(r['quarter']))==q) for q in quarters[1:]]] for r in sample])
    target=np.array([float(r['ln_demand']) for r in sample])
    beta,_,rank,_=np.linalg.lstsq(matrix,target,rcond=None)
    assert rank==matrix.shape[1]
    for result in [r for r in estimates if (r['specification'],r['excluded_bank'])==(specification,omitted)]:
        error=abs(beta[terms.index(result['term'])+1]-float(result['estimate']))
        max_error=max(max_error,error);assert error<1e-8,(specification,omitted,result,error)
        assert int(result['observations'])==len(sample)
assert all('p.value' not in r and 'Pr(>|t|)' not in r for r in estimates)
result=dict(real_input=True,fits_checked=len(groups),observations=64,
    source_run=str(out.relative_to(ROOT)),max_coefficient_error=max_error,
    no_final_inference=True,check_passed=True)
(ROOT/'qa/results/exploratory_public_fits_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
