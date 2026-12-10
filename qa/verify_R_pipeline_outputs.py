"""Verify both sufficient-data TEST ONLY and insufficient-data real branches."""
from pathlib import Path
import json,csv,hashlib

ROOT=Path(__file__).resolve().parents[1]


def latest(base):
    return sorted(base.glob('*/run_status.json'))[-1]


def main():
    real_path=latest(ROOT/'outputs/R_analysis')
    fixture_path=latest(ROOT/'qa/results/pipeline_fixture')
    real=json.loads(real_path.read_text(encoding='utf-8'))
    fixture=json.loads(fixture_path.read_text(encoding='utf-8'))
    input_path=ROOT/real['input']
    with input_path.open(encoding='utf-8-sig',newline='') as f: current=list(csv.DictReader(f))
    assert real['bank_quarters']==len(current) and real['banks']==len({r['bank_code'] for r in current})
    assert hashlib.md5(input_path.read_bytes()).hexdigest()==real['input_md5']
    assert len(real['models'])==11 and not any(v['executed'] for v in real['models'].values())
    assert len(fixture['models'])==11 and all(v['executed'] for v in fixture['models'].values())
    assert fixture['input'].startswith('qa/') and 'SYNTHETIC_TEST_ONLY' in fixture['input']
    assert fixture['wild_bootstrap_draws']==199 and real['wild_bootstrap_draws']==9999
    for name,value in fixture['models'].items():
        assert (fixture_path.parent/f'{name}.rds').exists()
        if name!='H2_event_study':assert (fixture_path.parent/f'{name}_wildbootstrap.rds').exists()
    result=dict(real_run=real_path.relative_to(ROOT).as_posix(),test_only_run=fixture_path.relative_to(ROOT).as_posix(),
                real_models_executed=0,test_only_branches_executed=11,
                test_only_data_kept_out_of_research_data=True,checks_passed=True)
    exploratory_statuses=sorted((ROOT/'outputs/exploratory_public_pilot').glob('*/run_status.json'))
    if exploratory_statuses:
        exploratory=json.loads(exploratory_statuses[-1].read_text(encoding='utf-8'))
        assert exploratory['input_md5']==real['input_md5'] and not exploratory['final_hypothesis_tests']
        result['real_models_executed_field_scope']='Main gated analysis runner only'
        result['separate_real_exploratory_point_fits']=exploratory['fits']
    (ROOT/'qa/results/R_pipeline_verification_v1.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
