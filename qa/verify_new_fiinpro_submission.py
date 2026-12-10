"""Independent source-cell, normalization and dummy-OLS checks for the new exports."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import csv
import hashlib
import json
import numpy as np
import pandas as pd
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/submission/agy_new_fiinpro_20261208'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    execution=json.loads((OUT/'r_new_fiinpro_exit.json').read_text(encoding='utf-8-sig'))
    assert execution['exit_code']==0 and execution['bootstrap_draws']==9999
    source=ROOT/'data/raw/vendor/20261208_new_exports_v1/FiinProX_DE_Doanh_nghiep_20261208 (7).xlsx'
    digest=sha(source)
    book=openpyxl.load_workbook(source,data_only=True)
    raw_path=ROOT/'data/raw/extracts/fiinpro_new_intake_20261208_v1.csv'
    with raw_path.open(encoding='utf-8-sig',newline='') as f:raw=list(csv.DictReader(f))
    assert len(raw)==6600
    lookup={}
    for r in raw:
        assert r['source_sha256']==digest and r['raw_unit']=='VND' and r['report_scope']=='Hợp nhất'
        cell=book[r['sheet']][r['cell']]
        value=cell.value
        if value is None:
            assert r['raw_value_vnd']=='' and r['value_vnd_mn']==''
        else:
            assert abs(Decimal(str(value))-Decimal(r['raw_value_vnd']))<=Decimal('1')
            assert abs(Decimal(str(value))/Decimal(1000000)-Decimal(r['value_vnd_mn']))<=Decimal('0.000001')
        key=(r['bank'],r['period'],r['raw_field_label'].split()[0])
        assert key not in lookup
        lookup[key]=None if value is None else float(value)/1e6
    book.close()
    input_path=ROOT/execution['input_panel']
    d=pd.read_csv(input_path)
    assert len(d)==480 and not d.duplicated(['bank','period']).any()
    s=d[d.year.between(2021,2024)].copy()
    assert len(s)==320 and s.bank.nunique()==20 and (s.groupby('bank').size()==16).all()
    assert s.nb151_deposit_expense_mn.gt(0).all()
    assert s[['log_deposit_expense','log_avg_all_deposits','log_avg_customer_deposits','deposit_expense_assets_burden_pct']].notna().all().all()
    mapping={'nb151_deposit_expense_mn':'18.1.','BS178_customer_deposits_fiinpro_mn':'3.',
             'BS_interbank_deposits_fiinpro_mn':'2.1.','NB124_margin_deposits':'11.4.','NB125_special_purpose_deposits':'11.5.'}
    normalized_checks=0
    for r in d.to_dict('records'):
        for column,label in mapping.items():
            expected=lookup[(r['bank'],r['period'],label)]
            if expected is None:assert pd.isna(r[column])
            else:assert abs(r[column]-expected)<=1e-6
            normalized_checks+=1
    by_key={(r['bank'],int(r['year']*4+r['quarter']-1)):r for r in d.to_dict('records')}
    for r in s.to_dict('records'):
        prior=by_key[(r['bank'],int(r['year']*4+r['quarter']-2))]
        avg=sum(x[k] for x in [r,prior] for k in ['BS178_customer_deposits_fiinpro_mn','BS_interbank_deposits_fiinpro_mn'])/2
        assert abs(avg-r['avg_all_deposits_mn'])<=1e-6
        burden=400*r['nb151_deposit_expense_mn']/((r['total_assets_mn']+prior['total_assets_mn'])/2)
        assert abs(burden-r['deposit_expense_assets_burden_pct'])<1e-10
    rates=s[s.stb_verified_all_deposit_rate_pct.notna()]
    assert len(rates)==16 and set(rates.bank)=={'STB'}
    assert d.loc[d.year==2019,'stb_verified_all_deposit_rate_pct'].isna().all()
    for bank,z in d[d.year==2020].groupby('bank'):
        assert len(z)==4
        exposure=(100*z.NB121_demand_deposits/z.BS178_customer_deposits_fiinpro_mn).mean()
        assert np.max(np.abs(d.loc[d.bank==bank,'alt_reported_line_casa2020_pct']-exposure))<1e-9
    s['exp_tight']=s.pre_casa2020_pct/10*((s.year*4+s.quarter-1).between(2022*4+2,2023*4+1))
    s['exp_ease']=s.pre_casa2020_pct/10*((s.year*4+s.quarter-1).between(2023*4+2,2024*4+3))
    coefficients=pd.read_csv(OUT/'table_new_fiinpro_main_and_robustness.csv')
    fe=np.column_stack([np.ones(len(s)),pd.get_dummies(s.bank,drop_first=True,dtype=float),pd.get_dummies(s.period,drop_first=True,dtype=float)])
    checks=[]
    for model,y,controls in [('NEW_log_exp_alldep','log_deposit_expense',['log_avg_all_deposits']),
                             ('NEW_log_exp_custdep','log_deposit_expense',['log_avg_customer_deposits']),
                             ('NEW_exp_assets_burden','deposit_expense_assets_burden_pct',[])]:
        rhs=['exp_tight','exp_ease']+controls
        x=np.column_stack([s[rhs].to_numpy(dtype=float),fe])
        estimates=np.linalg.lstsq(x,s[y].to_numpy(dtype=float),rcond=None)[0]
        for i,term in enumerate(rhs[:2]):
            r=coefficients[(coefficients.model==model)&(coefficients.term==term)].iloc[0]
            delta=abs(estimates[i]-r.estimate)
            assert delta<1e-8 and r.n==320 and r.banks==20
            checks.append(dict(model=model,term=term,R_estimate=r.estimate,numpy_estimate=estimates[i],absolute_difference=delta))
    wild=pd.read_csv(OUT/'table_new_fiinpro_wild_bootstrap_9999.csv')
    assert wild.draws.eq(9999).all() and wild.p_value.between(0,1).all() and wild.null_imposed.all()
    report=dict(verified_at_utc=datetime.now(timezone.utc).isoformat(),checks_passed=True,
                source_sha256=digest,source_cells_checked=len(raw),normalized_cells_checked=normalized_checks,
                input_file=input_path.relative_to(ROOT).as_posix(),input_sha256=sha(input_path),
                main_banks=20,main_observations=320,scope_supported_rate_banks=['STB'],scope_supported_main_rate_rows=16,
                raw_missingness_preserved=True,correct_margin_special_purpose_mapping=True,
                independent_OLS_checks=checks,bootstrap_models_terms_checked=len(wild))
    target=OUT/'independent_verification.json'
    target.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
