"""Store the successful read-only AGY text report, without retrying its denied command."""
from pathlib import Path
import csv,json,re,hashlib,stat
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,rows):
    if p.exists():return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    text=ROOT/'logs/antigravity_BID_text_report_20261207.txt'
    block=re.search(r'```json\s*(\[.*?\])\s*```',text.read_text(encoding='utf-8-sig'),re.S)
    if not block:raise ValueError('No structured final text')
    obs=json.loads(block.group(1));assert len(obs)==8
    by={r['observation_period']:r for r in obs};raw=[];flows=[]
    for r in obs:
        sid=r['source_id'];period=r['observation_period'];q=int(period[-1])
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        digest=sha(ROOT/f'data/raw/reports/{sid}.pdf')
        assert digest==r['report_sha256_catalog']==meta['sha256']
        assert meta['bank']==r['bank']=='BID' and meta['period']==period
        current=int(r['current_cumulative_input_mn']);prior=0 if q==1 else int(r['prior_cumulative_input_mn'])
        if q>1:
            previous=by[f'{period[:4]}Q{q-1}'];assert previous['current_cumulative_input_mn']==prior
            source_ids=sid+';'+previous['source_id']
        else:source_ids=sid
        assert current-prior==int(r['derived_quarter_deposit_expense_mn'])>0
        assert int(r['raw_deposit_expense'].replace(',','').replace('.',''))==current
        raw.append(dict(r,extraction_agent='Antigravity CLI1.5.25',extraction_date='2026-12-07',text_report_sha256=sha(text),verification_status='AGY_REPORTS_ORIGINAL_PAGE_VISUAL_REVIEW; NOT_INDEPENDENTLY_RETRANSCRIBED_BY_PARENT'))
        flows.append(dict(bank='BID',period=period,deposit_expense_quarter_mn=current-prior,expense_scope='unknown',report_scope=r['report_scope'],source_ids=source_ids,
            current_raw_mn=current,previous_sameyear_raw_mn=prior if q>1 else '',source_url=r['source_url'],pdf_page=r['pdf_page'],printed_page=r['printed_page'],note=r['note'],
            publication_date=r['publication_date'],flow_basis=r['flow_basis'],origin='AGY_SOURCE_IMAGE_REVIEW; Q1_OR_ADJACENT_SAMEYEAR_YTD_DIFFERENCE',
            evidence=r['evidence_description'],text_report='logs/antigravity_BID_text_report_20261207.txt',status='ANTIGRAVITY_REPORTED_SOURCE_REVIEW_WITH_HASH_AND_ARITHMETIC_CHECK; UNKNOWN_COUNTERPARTY_SCOPE'))
    rawpath=ROOT/'data/raw/extracts/antigravity_BID_text_intake_20261207_v1.csv';save(rawpath,raw);rawpath.chmod(stat.S_IREAD)
    save(ROOT/'data/processed/agent_antigravity_expense_flows_20261207_v1.csv',flows)
    summary=dict(agent='Antigravity CLI',records=8,report_text_sha256=sha(text),source_hashes_matched=True,sameyear_adjacency_and_arithmetic_passed=True,independent_financial_retranscription=False,main_frozen_input_changed=False,previous_denied_command_retried=False,parent_saved_readonly_text_response=True)
    (ROOT/'logs/antigravity_data_intake_20261207.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
