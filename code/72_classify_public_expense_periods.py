"""Determine expense-note basis by matching actual income-statement totals.

Four-column quarterly income statements identify current-quarter and YTD totals
only when their explicit quarter/YTD headers are present. Two-column 6M/year
statements require explicit period words. No undocumented basis is assumed.
"""
from pathlib import Path
from datetime import datetime,timezone
from statistics import median
import importlib.util
import json
import re

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('base',ROOT/'code/61_collect_public_gap_candidates.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
locate=base.locate


def frame_rows(page):
    text=locate.fold(' '.join(page['text'].split()));compact=locate.compact(text)
    income=('ketquahoatdong' in compact or 'incomestatement' in compact or 'statementofincome' in compact)
    if not income:return []
    units=[]
    for l in page['lines']:
        if min(w['y'] for w in l['words'])>.4*page['image_height']:continue
        u=base.reconcile.unit_line(l['text'])
        if locate.compact(l['text'])=='vnd':u=('VND',1e-6)
        if u:units.append((l['text'],u))
    if not units:return []
    words=[w for l in page['lines'] for w in l['words']];tol=max(5,median(w['height'] for w in words)*.5);groups=[]
    for w in sorted(words,key=lambda w:w['y']+w['height']/2):
        y=w['y']+w['height']/2
        if groups and abs(y-groups[-1]['mid'])<=tol:
            groups[-1]['words'].append(w);groups[-1]['mid']=median(x['y']+x['height']/2 for x in groups[-1]['words'])
        else:groups.append(dict(mid=y,words=[w]))
    results=[]
    for g in groups:
        ww=sorted(g['words'],key=lambda w:w['x'])
        nums=[w for w in ww if w['x']>.40*page['image_width'] and locate.number(w['text']) is not None and ('.' in w['text'] or ',' in w['text'] or w['text']=='0')]
        if len(nums) not in (2,4):continue
        label=' '.join(w['text'] for w in ww if w['x']<nums[0]['x']-3)
        if locate.score(label,['chi phi lai va cac chi phi tuong tu','chi phi lai va cac khoan chi phi tuong tu','interest and similar expenses'])<.65:continue
        amounts=[abs(locate.number(w['text']))*units[0][1][1] for w in nums]
        basis=[]
        if len(amounts)==4 and 'luyke' in compact and 'quy' in text:
            basis=[(amounts[0],'QUARTER_ONLY'),(amounts[2],'YTD')]
        elif len(amounts)==2 and any(s in text for s in ('sau thang','six month')):
            basis=[(amounts[0],'YTD_6M')]
        elif len(amounts)==2 and any(s in compact for s in ('chonamketthuc','fortheyearended','namketthucngay')):
            basis=[(amounts[0],'YTD_ANNUAL')]
        results.append(dict(pdf_page=page['pdf_page'],raw_label=label,raw_cells=[w['text'] for w in nums],amounts_mn=amounts,basis_amounts=basis,unit_evidence=units[0][0],header_evidence=page['text'][:1500],cache_path=page['cache_path']))
    return results


def main():
    note_path=max((ROOT/'outputs/public_expense_collection').glob('*/reported_expense_table_extracts.csv'),key=lambda p:p.stat().st_mtime)
    notes=base.read(note_path);frames={};classified=[]
    for note in notes:
        if note['component_sum_passes']!='True' or not note['deposit_expense_mn']:continue
        sid=note['source_id']
        if sid not in frames:
            paths=list((ROOT/f'outputs/ocr_page_cache/{sid}').glob('page_*_layout_v1.json'))+list((ROOT/f'outputs/native_page_cache/{sid}').glob('page_*_layout_v1.json'))
            data=[]
            for path in paths:
                if int(path.name.split('_')[1])>15:continue
                p=json.loads(path.read_text(encoding='utf-8'));assert p['report_sha256']==note['report_sha256'];p['cache_path']=path.relative_to(ROOT).as_posix();data.extend(frame_rows(p))
            frames[sid]=data
        raw_total=abs(locate.number(note['raw_total_interest_expense']))
        multiplier=1 if note['unit']=='VND million' else 1e-6 if note['unit']=='VND' else None
        if multiplier is None:continue
        total_mn=raw_total*multiplier
        matches=[]
        for frame in frames[sid]:
            for amount,basis in frame['basis_amounts']:
                if abs(amount-total_mn)<=2:matches.append((basis,frame))
        bases={b for b,f in matches}
        explicit=note['flow_basis']
        if not matches and explicit!='UNRESOLVED_QUARTER_VS_YTD':basis='YTD_EXPLICIT_NOTE_HEADER';evidence=note['flow_header_evidence'];fp=''
        elif len(bases)==1:
            basis=next(iter(bases));evidence=json.dumps(matches[0][1],ensure_ascii=False);fp=matches[0][1]['pdf_page']
        elif not matches and note['period'].endswith('Q1'):
            basis='QUARTER1_EQUALS_YTD';evidence='Q1 current-period note; first quarter of same calendar fiscal year';fp=''
        else:
            basis='UNRESOLVED_OR_CONFLICT';evidence=json.dumps([dict(basis=b,frame=f) for b,f in matches],ensure_ascii=False);fp=''
        classified.append(dict(note,confirmed_flow_basis=basis,basis_evidence=evidence,income_statement_pdf_page=fp,raw_note_total_mn=total_mn))
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=ROOT/'outputs/public_expense_collection'/stamp;out.mkdir(parents=True)
    base.write(out/'expense_basis_classification.csv',classified)
    direct={};ytd={};conflicts=[]
    for r in classified:
        if r['confirmed_flow_basis']=='UNRESOLVED_OR_CONFLICT':continue
        key=r['bank'],r['period'];target=direct if r['confirmed_flow_basis'] in ('QUARTER_ONLY','QUARTER1_EQUALS_YTD') else ytd
        if key in target and abs(float(target[key]['deposit_expense_mn'])-float(r['deposit_expense_mn']))>2:
            conflicts.append(dict(bank=key[0],period=key[1],reason='conflicting same-period expense notes'));target[key]['conflict']=True
        else:target.setdefault(key,r)
        if r['period'].endswith('Q1'):ytd.setdefault(key,r)
    flows=[]
    for key,r in direct.items():
        if r.get('conflict'):continue
        flows.append(dict(bank=key[0],period=key[1],deposit_expense_quarter_mn=float(r['deposit_expense_mn']),origin='REPORTED_QUARTER_OR_Q1',source_ids=r['source_id'],expense_scope='unknown',status='NOTE_SUM_AND_FLOW_BASIS_CHECKED_NOT_MANUAL_PAGE_REVIEW'))
    for key,r in ytd.items():
        if key in direct or r.get('conflict'):continue
        year=int(key[1][:4]);quarter=int(key[1][-1]);previous=ytd.get((key[0],f'{year}Q{quarter-1}'))
        if not previous or previous.get('conflict') or r['report_scope']!=previous['report_scope']:continue
        value=float(r['deposit_expense_mn'])-float(previous['deposit_expense_mn'])
        if value<0:
            conflicts.append(dict(bank=key[0],period=key[1],reason='negative YTD difference; not admitted'));continue
        flows.append(dict(bank=key[0],period=key[1],deposit_expense_quarter_mn=value,origin='SAME_YEAR_YTD_MINUS_IMMEDIATELY_PRECEDING_YTD',source_ids=r['source_id']+';'+previous['source_id'],expense_scope='unknown',status='NOTE_SUM_AND_FLOW_BASIS_CHECKED_NOT_MANUAL_PAGE_REVIEW'))
    base.write(out/'quarter_expense_numeric_checks.csv',flows)
    if conflicts:base.write(out/'expense_conflicts.csv',conflicts)
    summary=dict(output=out.relative_to(ROOT).as_posix(),tables_with_valid_units_and_sums=len(classified),tables_with_period_basis=sum(r['confirmed_flow_basis']!='UNRESOLVED_OR_CONFLICT' for r in classified),quarter_flows_with_numeric_and_basis_checks=len(flows),conflicts=len(conflicts),unknown_counterparty_scope_preserved=True,quarter_or_ytd_not_guessed=True)
    (out/'expense_basis_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
