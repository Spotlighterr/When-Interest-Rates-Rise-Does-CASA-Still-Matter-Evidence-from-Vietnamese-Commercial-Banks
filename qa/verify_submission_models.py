"""Minimal independent numerical and measurement checks for actual submission fits."""
from pathlib import Path
import csv,json,hashlib,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    out=max(ROOT.glob('outputs/submission/*/run_manifest.json'),key=lambda p:p.stat().st_mtime).parent
    manifest=json.loads((out/'run_manifest.json').read_text(encoding='utf-8'))
    source=ROOT/manifest['input'];assert hashlib.md5(source.read_bytes()).hexdigest()==manifest['input_md5']
    panel=read(out/'transformed_panel.csv');rows=[r for r in panel if r['eligible_main']=='TRUE' and 2021<=int(r['year'])<=2024]
    assert len(rows)==320 and len({r['bank'] for r in rows})==20
    assert len({(r['bank'],r['period']) for r in rows})==320
    assert 'VAB' not in {r['bank'] for r in rows} and 'AGRB' not in {r['bank'] for r in rows}
    assert all(int(r['baseline_2020_n'])>=3 for r in rows)
    banks=sorted({r['bank'] for r in rows});periods=sorted({r['period'] for r in rows})
    design=np.array([[1,float(r['exp_tight']),float(r['exp_ease']),*[int(r['bank']==b) for b in banks[1:]],*[int(r['period']==p) for p in periods[1:]]] for r in rows])
    assert np.linalg.matrix_rank(design)==design.shape[1]
    estimates=read(out/'model_coefficients.csv');checks=[]
    for model,outcome in [('H1_cof_ttm','cof_ttm_pct'),('H2_reported_nonterm','log_nonterm'),('CASA_share','reported_casa_pct')]:
        y=np.array([float(r[outcome]) for r in rows]);beta=np.linalg.lstsq(design,y,rcond=None)[0]
        for i,term in [(1,'exp_tight'),(2,'exp_ease')]:
            actual=float(next(r['estimate'] for r in estimates if r['model']==model and r['term']==term))
            assert abs(beta[i]-actual)<1e-9,(model,term,beta[i],actual)
            checks.append(dict(model=model,term=term,R_estimate=actual,numpy_estimate=float(beta[i]),absolute_difference=abs(float(beta[i])-actual)))
    wild=read(out/'wild_bootstrap_pvalues.csv');assert len(wild)==6
    assert all(int(r['draws'])==9999 and 0<=float(r['p_value'])<=1 for r in wild)
    assert all('NOT_QUARTER_CUSTOMER_DEPOSIT_RATE' in r['cost_definition'] for r in rows)
    full_by={(r['bank'],r['period']):r for r in panel}
    assert float(full_by['NAB','2022Q3']['total_assets_mn'])==173970650
    assert float(full_by['NAB','2021Q2']['gross_loans_mn'])==95890673
    for r in panel:
        if r['eligible_main']=='TRUE' and int(r['year'])>=2020:
            for var in ['total_assets_mn','customer_deposits_mn','gross_loans_mn']:
                if r[var]:assert float(r[var])>=1_000_000,(r['bank'],r['period'],var)
    assert manifest['balanced_main'] and len(manifest['models'])==60
    summary=dict(actual_analysis_run=out.relative_to(ROOT).as_posix(),check_passed=True,main_observations=320,main_banks=20,independent_dummy_OLS_coefficient_checks=checks,bootstrap_draws=9999,cost_proxy_not_customer_quarterly=True,causality_claim_supported=False)
    target=out/'independent_verification.json';target.write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
