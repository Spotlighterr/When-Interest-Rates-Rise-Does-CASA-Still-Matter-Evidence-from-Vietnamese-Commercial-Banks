"""Build a traceable collection panel, keeping primary and secondary data apart.

Primary numeric checks, manual transcriptions and scope-unstated aggregator
figures are separate columns and quality classes. This is not a model approval.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
from decimal import Decimal
import csv
import json
import re
import unicodedata
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
FIELDS=['customer_deposits_mn','total_assets_mn','gross_loans_mn','interbank_deposits_mn']


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def write(path,rows):
    if not rows:return
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)


def latest(pattern):return max(ROOT.glob(pattern),key=lambda p:p.stat().st_mtime)


def fold(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn').replace('đ','d')


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=ROOT/'outputs/vendor_intake'/stamp;out.mkdir(parents=True)
    vendor=latest('outputs/vendor_intake/*/staged_21_bank_panel.csv');panel=read(vendor);by={(r['bank'],r['period']):r for r in panel}
    provenance=[];conflicts=[];priority={}
    excluded_source_ids={r['source_id'] for r in read(ROOT/'data/source_exclusions_20261207_v1.csv')}
    excluded_expenses={(r['bank'],r['period'],r['variable']) for r in read(ROOT/'data/expense_scope_exclusions_20261207_v1.csv')}
    for r in panel:
        for v in FIELDS:r[v]='';r[v+'_quality']='';r['secondary_'+v]=''
        r['deposit_expense_quarter_mn']='';r['deposit_expense_quality']='';r['expense_scope']='unknown'
        r['broad_nonterm_deposits_mn']='';r['broad_casa_ratio']='';r['broad_casa_quality']=''
        r['secondary_scope']='NOT_STATED_BY_AGGREGATOR'
        r['secondary_unit_status']='VND_SCALE_CALIBRATED_BY_MATCHES_WITH_PDF; NOT_EXPLICIT_ON_HTML'
    def put(bank,period,var,value,quality,rank,source):
        if value in ('',None) or (bank,period) not in by:return
        if (bank,period,var) in excluded_expenses:return
        if any(sid in json.dumps(source,ensure_ascii=False) for sid in excluded_source_ids):return
        if (bank,period)==('MSB','2024Q1') and source.get('source_id')!='MSB_2024Q1_DISCLOSURE_24HMONEY_e69e34b59ca0':return
        value=float(value);key=bank,period,var;row=by[bank,period]
        if row.get(var) not in ('',None) and abs(float(row[var])-value)>2:
            conflicts.append(dict(bank=bank,period=period,variable=var,selected_value=row[var],alternative_value=value,selected_quality=row.get(var+'_quality',''),alternative_quality=quality,action='preserve both in audit; priority selects only staging value'))
        if rank>priority.get(key,-1):
            row[var]=value;priority[key]=rank
            if var in FIELDS:row[var+'_quality']=quality
            elif var=='deposit_expense_quarter_mn':row['deposit_expense_quality']=quality
        provenance.append(dict(bank=bank,period=period,variable=var,value_mn=value,quality=quality,priority=rank,source_evidence=json.dumps(source,ensure_ascii=False)))
    # Existing source-verified panel retained as an input, not overwritten.
    for r in read(ROOT/'data/processed/pilot_bank_quarter_input_v6.csv'):
        bank=r['bank_code'];period=f'{r["year"]}Q{r["quarter"]}'
        for v in FIELDS:put(bank,period,v,r.get(v),'PRIOR_VISUALLY_VERIFIED',100,r)
        put(bank,period,'deposit_expense_quarter_mn',r.get('deposit_expense_quarter_mn'),'PRIOR_VERIFIED_FLOW_SCOPE_UNKNOWN',100,r)
    # New manually reviewed extracts; excludes the retracted ABB draft by exact glob.
    manual=[]
    for p in (ROOT/'data/processed').glob('*gap_review*pilot_values_v1.csv'):
        manual.extend(read(p))
    for r in manual:
        if r['variable'] in FIELDS:put(r['bank'],r['period'],r['variable'],r['value_vnd_mn'],'VISUALLY_VERIFIED_WITH_REPORT_DISCREPANCY_FLAG' if r['bank']=='VAB' else 'VISUALLY_VERIFIED',110,r)
    abb=read(ROOT/'data/processed/ABB_broad_quantity_panel_2020_2024_v1.csv')
    for r in abb:
        put('ABB',r['period'],'customer_deposits_mn',r['customer_deposits_mn'],'VISUALLY_VERIFIED',110,r)
        by['ABB',r['period']].update({k:r[k] for k in ('broad_nonterm_deposits_mn','broad_casa_ratio')},broad_casa_quality='OBSERVED_REPORTED_NONTERM_TOTAL_OR_EXPLICIT_COMPONENT_SUM')
    # The two independent vendor relationships check actual PDF stock cells.
    cross=latest('outputs/public_gap_collection/*/cross_source_numeric_stock_checks.csv')
    for r in read(cross):put(r['bank'],r['period'],r['variable'],r['candidate_value_mn'],'PRIMARY_PDF_TWO_RELATION_NUMERIC_CHECK; NOT_MANUAL_REVIEW',60,r)
    # Preserve complete raw public-table provenance; derive gross/net identity.
    secondary=[]
    for p in ROOT.glob('outputs/public_table_collection/*/reported_table_cells.csv'):
        rr=read(p)
        if rr and rr[0]['section']=='bsheet':secondary.extend(rr)
    sg=defaultdict(list)
    for r in secondary:
        if r['raw_numeric_value']!='':sg[r['bank'],r['period'],r['variable']].append(r)
    secondary_conflicts=[];second_by={}
    for (bank,period,var),rr in sg.items():
        if not var:continue
        values={int(r['raw_numeric_value']) for r in rr}
        if var=='loans_gross_net_requires_reconciliation':continue
        if len(values)!=1:
            secondary_conflicts.append(dict(bank=bank,period=period,variable=var,values=json.dumps(sorted(values))));continue
        value=next(iter(values));r=rr[0]
        second_by[bank,period,var]=value
        if var in ('customer_deposits','total_assets','interbank_deposits'):
            by[bank,period]['secondary_'+var+'_mn']=float(Decimal(value)/Decimal(1000000))
    for bank,period in by:
        ls=sg.get((bank,period,'loans_gross_net_requires_reconciliation'),[])
        values=sorted({int(r['raw_numeric_value']) for r in ls})
        allowance=second_by.get((bank,period,'loan_loss_allowance'))
        matches=[(g,n) for g in values for n in values if allowance is not None and allowance<=0 and g>n>0 and abs(g+allowance-n)<=2_000_000]
        if len(matches)==1:
            gross,net=matches[0];second_by[bank,period,'gross_loans']=gross
            by[bank,period]['secondary_gross_loans_mn']=float(Decimal(gross)/Decimal(1000000))
    # Recover gross-loan identities from strict primary candidates; no ratio inversion.
    strict_path=ROOT/'outputs/public_gap_collection/20261207T083213862573Z/public_statement_cell_candidates.csv'
    primary_candidates=read(strict_path);pg=defaultdict(list)
    for r in primary_candidates:pg[r['source_id']].append(r)
    for sid,rr in pg.items():
        ls=[r for r in rr if r['variable']=='loan_balance_requires_gross_net_review' and r['candidate_value_mn'] and float(r['candidate_value_mn'])>0]
        aa=[r for r in rr if r['variable']=='loan_loss_allowance' and r['candidate_value_mn'] and float(r['candidate_value_mn'])<0]
        matches=[]
        for g in ls:
            for n in ls:
                for a in aa:
                    if g['pdf_page']==n['pdf_page']==a['pdf_page'] and float(g['candidate_value_mn'])>float(n['candidate_value_mn']) and abs(float(g['candidate_value_mn'])+float(a['candidate_value_mn'])-float(n['candidate_value_mn']))<=2:matches.append((g,n,a))
        if len({float(g['candidate_value_mn']) for g,n,a in matches})==1:
            g,n,a=matches[0];secondary_gross=second_by.get((g['bank'],g['period'],'gross_loans'))
            if secondary_gross is not None and abs(float(g['candidate_value_mn'])-secondary_gross/1e6)<=2:
                put(g['bank'],g['period'],'gross_loans_mn',g['candidate_value_mn'],'PRIMARY_GROSS_NET_IDENTITY_PLUS_PUBLIC_TABLE_MATCH; NOT_MANUAL_REVIEW',65,dict(g,net=n['candidate_value_mn'],allowance=a['candidate_value_mn']))
        for r in rr:
            if r['variable']!='interbank_deposits_liability_candidate' or not r['candidate_value_mn']:continue
            label=fold(r['raw_label'])
            if 'cua' not in label or 'tai ' in label or 'vay' in label:continue
            secondary_value=second_by.get((r['bank'],r['period'],'interbank_deposits'))
            if secondary_value is not None and abs(float(r['candidate_value_mn'])-secondary_value/1e6)<=2:
                put(r['bank'],r['period'],'interbank_deposits_mn',r['candidate_value_mn'],'PRIMARY_LABEL_CUA_PLUS_PUBLIC_TABLE_MATCH; NOT_MANUAL_REVIEW',65,r)
    for r in read(latest('data/processed/public_gap_verified_flows_20261207_v*.csv')):
        put(r['bank'],r['period'],'deposit_expense_quarter_mn',r['value_vnd_mn'],'VISUALLY_VERIFIED_INPUTS_SAME_YEAR_YTD_DIFFERENCE_SCOPE_UNKNOWN',110,r)
    flow_path=latest('outputs/public_expense_collection/*/quarter_expense_numeric_checks.csv')
    for r in read(flow_path):put(r['bank'],r['period'],'deposit_expense_quarter_mn',r['deposit_expense_quarter_mn'],'NOTE_COMPONENT_SUM_AND_FLOW_BASIS_NUMERIC_CHECK; NOT_MANUAL_REVIEW',60,r)
    # Independently assigned human-image reviews are integrated only with provenance.
    for path in sorted((ROOT/'data/processed').glob('agent_*expense_flows_20261207_v1.csv')):
        for r in read(path):
            put(r['bank'],r['period'],'deposit_expense_quarter_mn',r['deposit_expense_quarter_mn'],'VISUALLY_VERIFIED_AGENT_REVIEW; SEE_COUNTERPARTY_SCOPE',115,r)
            if (r['bank'],r['period']) in by and r.get('expense_scope'):
                by[r['bank'],r['period']]['expense_scope']=r['expense_scope']
    # New image-by-image completion overrides earlier numerical candidates.
    new_manual=read(ROOT/'data/processed/balance_completion_20261207_v1.csv')+read(ROOT/'data/processed/public_scale_outlier_review_20261207_v1.csv')
    new_manual+=read(ROOT/'data/processed/NAB_balance_unit_corrections_20261207_v1.csv')
    for r in new_manual:
        quality='VISUALLY_VERIFIED' if r['report_scope']=='consolidated' else 'VISUALLY_READ_BANK_ONLY_SCOPE_EQUIVALENCE_PENDING'
        put(r['bank'],r['period'],r['variable'],r['value_vnd_mn'],quality,120,r)
    # Preserve bad aggregator figures in an audit, never repair their digits.
    secondary_quarantine=[]
    for row in panel:
        for var in FIELDS:
            key='secondary_'+var;value=row[key]
            if value in ('',None):continue
            primary=row[var];reason=''
            if primary not in ('',None) and abs(float(primary)-float(value))>2:reason='DISAGREES_WITH_CHECKED_PRIMARY'
            assets=row['total_assets_mn'] or row['secondary_total_assets_mn']
            if var!='total_assets_mn' and assets and float(value)>float(assets):reason='EXCEEDS_TOTAL_ASSETS'
            if float(value)>100_000_000_000:reason='EXTREME_SCALE_OUTLIER_REQUIRES_PRIMARY_SOURCE; NOT_AUTOMATICALLY_RESCALED'
            if var in ('total_assets_mn','customer_deposits_mn','gross_loans_mn') and 0<float(value)<1_000_000:reason='IMPLAUSIBLY_SMALL_SECONDARY_SCALE; REQUIRES_PRIMARY_SOURCE; NO_AUTOMATIC_RESCALE'
            if reason:
                secondary_quarantine.append(dict(bank=row['bank'],period=row['period'],variable=var,secondary_mn=value,primary_mn=primary,reason=reason))
                row[key]=''
    # Only numeric comparison establishes scale/scope agreement for each secondary cell.
    comparisons=[]
    for row in panel:
        agreement=[]
        for var in FIELDS:
            a=row[var];b=row['secondary_'+var]
            if a not in ('',None) and b not in ('',None):
                match=abs(float(a)-float(b))<=2;agreement.append(match)
                comparisons.append(dict(bank=row['bank'],period=row['period'],variable=var,primary_mn=a,secondary_mn=b,agrees_within_2m=match))
        row['secondary_agrees_with_available_primary_fields']=all(agreement) if agreement else 'NO_PRIMARY_COMPARISON'
        row['analysis_status']='COLLECTED_REVIEW_PANEL_NOT_APPROVED_COMPLETE_MAIN_SAMPLE'
    # Exact-zero CASA remains quarantined; the VAB source-derived check stays separate.
    v=by['VAB','2021Q1'];v['broad_nonterm_deposits_mn']=3049298;v['broad_casa_ratio']=3049298/63000381;v['broad_casa_quality']='SOURCE_COMPONENTS_AND_BALANCE_SHEET; INTERNAL_NOTE_TOTAL_DISCREPANCY_FLAG'
    coverage=[];gaps=[]
    for bank in sorted({r['bank'] for r in panel}):
        rr=[r for r in panel if r['bank']==bank]
        c=dict(bank=bank,expected_quarters=24)
        for var in FIELDS:
            c['primary_'+var]=sum(r[var] not in ('',None) for r in rr)
            c['any_reported_'+var]=sum(r[var] not in ('',None) or r['secondary_'+var] not in ('',None) for r in rr)
        c['quarter_deposit_expenses']=sum(r['deposit_expense_quarter_mn'] not in ('',None) for r in rr)
        c['broad_casa_source_reviewed']=sum(r['broad_casa_ratio'] not in ('',None) for r in rr)
        coverage.append(c)
    for r in panel:
        for var in FIELDS:
            if r[var] in ('',None) and r['secondary_'+var] in ('',None):gaps.append(dict(bank=r['bank'],period=r['period'],variable=var,status='NO_USABLE_PRIMARY_OR_SECONDARY_CELL_YET'))
    assert len(panel)==504 and len(by)==504 and not any(r['bank']=='AGRB' for r in panel)
    expense_queue=[dict(bank=r['bank'],period=r['period'],quarter_expense_mn=r['deposit_expense_quarter_mn'],
        status='AMOUNT_COLLECTED_COUNTERPARTY_SCOPE_UNRESOLVED' if r['deposit_expense_quarter_mn'] else 'QUARTER_AMOUNT_MISSING',
        required_evidence='Quarter/YTD basis, consolidated scope, and explicit distinction between customer and interbank deposit interest expense',
        vendor_cof_ttm_is_not_a_substitute=True) for r in panel]
    write(out/'collected_21_bank_panel_v1.csv',panel);write(out/'collected_cell_provenance.csv',provenance)
    write(out/'coverage_v1.csv',coverage);write(out/'missing_balance_cells_v1.csv',gaps);write(out/'primary_secondary_comparisons.csv',comparisons)
    write(out/'expense_completion_queue.csv',expense_queue)
    if conflicts:write(out/'primary_value_conflicts.csv',conflicts)
    if secondary_conflicts:write(out/'secondary_duplicate_conflicts.csv',secondary_conflicts)
    if secondary_quarantine:write(out/'secondary_value_quarantine.csv',secondary_quarantine)
    summary=dict(output=out.relative_to(ROOT).as_posix(),sample_banks=21,bank_quarter_slots=504,
        primary_checked_counts={v:sum(r[v] not in ('',None) for r in panel) for v in FIELDS},
        primary_scope_qualified_counts={v:sum('SCOPE_EQUIVALENCE_PENDING' in r[v+'_quality'] for r in panel) for v in FIELDS},
        any_reported_counts={v:sum(r[v] not in ('',None) or r['secondary_'+v] not in ('',None) for r in panel) for v in FIELDS},
        checked_quarter_deposit_expenses=sum(r['deposit_expense_quarter_mn'] not in ('',None) for r in panel),
        newly_manual_abb_raw_values=148,newly_manual_abb_complete_quarters=20,
        raw_secondary_bank_quarters=len({(r['bank'],r['period']) for r in secondary}),
        missing_balance_cells=len(gaps),primary_alternative_conflicts=len(conflicts),
        secondary_duplicate_conflicts=len(secondary_conflicts),main_model_run=False,
        secondary_values_quarantined=len(secondary_quarantine),new_manual_completion_cells=len(new_manual),
        secondary_scope_not_silently_assumed=True,missing_values_filled=0)
    (out/'collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    book=openpyxl.Workbook();book.remove(book.active)
    notes=[dict(item='Dataset status',value='Collection/review panel. Primary checked and secondary scope-unstated amounts remain separate. No main model approval.'),dict(item='Scope qualifications',value='LPB 2024Q2 and TPB 2019Q1 manually read bank-only statements require scope-equivalence evidence before inclusion. Primary checked counts include three explicitly qualified cells.'),dict(item='Corrections',value='MSB 2024Q1 uses newly acquired consolidated PDF. Prior separate source excluded. ACB 2023Q3 customer deposits corrected to 445499845 million after source-page review; legacy input preserved.'),dict(item='Units',value='Monetary normalized columns: VND million. Secondary raw number / 1e6 is a calibrated scale, not a unit printed on the HTML. Audit comparisons retained.'),dict(item='CASA',value='Vendor reported CASA and verified broad CASA remain separate. No broad definition silently assigned to an account-only line.'),dict(item='Missing',value='Blank means missing; no interpolation or zero fill.'),dict(item='Expense',value='Quarter-only amounts require actual basis evidence or immediate same-year YTD difference. Counterparty scope remains unknown.'),dict(item='Agribank',value='Excluded by researcher instruction; raw history preserved.'),dict(item='Retracted ABB draft',value='Do not use ABB_full_quantity_2024Q2_transcription_v1.csv; corrected_v2 retained with supersession audit.'),dict(item='Provenance',value='See collected_cell_provenance.csv and immutable public HTML/PDF acquisitions.')]
    for title,rows in [('Read_me',notes),('Summary',[dict(item=k,value=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v) for k,v in summary.items()]),('Coverage',coverage),('Panel',panel),('Expense_queue',expense_queue),('Missing_balance',gaps),('Comparisons',comparisons),('Value_conflicts',conflicts),('Secondary_quarantine',secondary_quarantine)]:
        if not rows:continue
        s=book.create_sheet(title);keys=list(dict.fromkeys(k for r in rows for k in r));s.append(keys)
        for r in rows:s.append([r.get(k) for k in keys])
        s.freeze_panes='A2';s.auto_filter.ref=s.dimensions
        for c in s[1]:s.column_dimensions[c.column_letter].width=25
    book.save(out/'CASA_21_Bank_Collected_Data_v2.xlsx')
    check=openpyxl.load_workbook(out/'CASA_21_Bank_Collected_Data_v2.xlsx',read_only=True);assert check['Panel'].max_row==505
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
