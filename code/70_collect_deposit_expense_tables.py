"""Extract bounded interest-expense notes and check their reported subtotals.

The note heading, actual raw cells, table total, unit evidence and surrounding
date text are retained. Unknown quarter/YTD and counterparty scopes stay unknown.
Related-party subsections do not qualify as the bank-wide expense note.
"""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ProcessPoolExecutor,as_completed
from statistics import median
import importlib.util
import json
import re

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('base',ROOT/'code/61_collect_public_gap_candidates.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
locate=base.locate


def extract(page,source,meta):
    lines=page['lines'];width=page['image_width'];height=page['image_height']
    headings=[]
    for line in lines:
        text=line['text'];folded=locate.fold(text)
        score=locate.score(text,['chi phi lai va cac chi phi tuong tu','chi phi lai va cac khoan chi phi tuong tu','interest and similar expenses'])
        if score>=.65 and len(text)<110 and ('chi' in folded or 'interest' in folded) and 'thu nhap' not in folded:
            headings.append((min(w['y'] for w in line['words']),text,score))
    if not headings:return []
    output=[]
    for start,title,score in headings:
        endings=[min(w['y'] for w in l['words']) for l in lines if re.match(r'^\s*\d{1,2}[.)]\s+[A-Za-zÀ-ỹ]',l['text']) and min(w['y'] for w in l['words'])>start+35]
        end=min(endings) if endings else height*.93
        # Avoid turning an income-statement row into a note heading.
        if end-start<70:continue
        words=[w for l in lines for w in l['words'] if start<w['y']<end]
        if not words:continue
        units=[(l['text'],base.reconcile.unit_line(l['text'])) for l in lines if start-50<min(w['y'] for w in l['words'])<end]
        units=[(t,u) for t,u in units if u and u[0]=='VND million']
        if not units:
            units=[(l['text'],base.reconcile.unit_line(l['text'])) for l in lines if min(w['y'] for w in l['words'])<.4*height]
            units=[(t,u) for t,u in units if u]
        unit=units[0] if units else ('',None)
        tol=max(5,median(w['height'] for w in words)*.5);groups=[]
        for w in sorted(words,key=lambda w:w['y']+w['height']/2):
            mid=w['y']+w['height']/2
            if groups and abs(mid-groups[-1]['mid'])<=tol:
                groups[-1]['words'].append(w);groups[-1]['mid']=median(x['y']+x['height']/2 for x in groups[-1]['words'])
            else:groups.append(dict(mid=mid,words=[w]))
        numeric=[w for w in words if w['x']>.43*width and locate.number(w['text']) is not None and ('.' in w['text'] or ',' in w['text'])]
        clusters=[]
        for edge in sorted(w['x']+w['width'] for w in numeric):
            if clusters and abs(edge-median(clusters[-1]))<.022*width:clusters[-1].append(edge)
            else:clusters.append([edge])
        frequent=[c for c in clusters if len(c)>=3]
        if len(frequent)!=2:continue
        edges=sorted(median(c) for c in frequent);rows=[]
        for g in groups:
            ww=sorted(g['words'],key=lambda w:w['x'])
            current=[w for w in ww if w['x']>.43*width and locate.number(w['text']) is not None and abs(w['x']+w['width']-edges[0])<.022*width]
            if len(current)!=1:continue
            cell=current[0];label=' '.join(w['text'] for w in ww if w['x']<cell['x']-3)
            rows.append(dict(label=label,raw=cell['text'],value=locate.number(cell['text']),y=g['mid']))
        deposits=[]
        for i,row in enumerate(rows):
            f=locate.fold(row['label'])
            if locate.score(row['label'],['tra lai tien gui','chi phi lai tien gui'])>=.68 and not any(s in f for s in ('vay','phat hanh','thu nhap','thu lai')):
                deposits.append(i)
        if len(deposits)!=1:continue
        di=deposits[0]
        totals=[i for i in range(di+1,len(rows)) if not rows[i]['label'].strip() or locate.score(rows[i]['label'],['tong','tong cong'])>=.70]
        if not totals:continue
        ti=totals[0]
        components=rows[di:ti];total=rows[ti]
        if len(components)<2:continue
        residual=abs(total['value'])-sum(abs(r['value']) for r in components)
        surrounding=' | '.join(l['text'] for l in lines if start<min(w['y'] for w in l['words'])<rows[di]['y'])
        folded=locate.fold(surrounding)
        # Only an explicit cumulative period declaration qualifies here.
        basis='UNRESOLVED_QUARTER_VS_YTD'
        if any(t in folded for t in ('sau thang','six month')):basis='6M_YTD_EXPLICIT_HEADER'
        if re.search(r'0?1\s*/\s*0?1\s*/\s*20\d\d',folded) and re.search(r'30\s*/\s*0?9\s*/\s*20\d\d',folded):basis='9M_YTD_EXPLICIT_HEADER'
        if re.search(r'1\s*/\s*1\s*/\s*20\d\d',folded) and re.search(r'30\s*/\s*9\s*/\s*20\d\d',folded):basis='9M_YTD_EXPLICIT_HEADER'
        printed=[w['text'] for l in lines for w in l['words'] if w['y']>.92*height and .25*width<w['x']<.75*width and re.fullmatch(r'\d{1,3}',w['text'])]
        output.append(dict(bank=source['bank'],period=source['period'],source_id=source['source_id'],
            raw_deposit_expense=rows[di]['raw'],deposit_expense_mn=abs(rows[di]['value'])*unit[1][1] if unit[1] else None,
            raw_total_interest_expense=total['raw'],unit=unit[1][0] if unit[1] else 'UNRESOLVED',unit_evidence=unit[0],
            raw_deposit_label=rows[di]['label'],raw_heading=title,heading_score=score,
            raw_components=json.dumps(components,ensure_ascii=False),component_total_residual_raw_units=residual,
            component_sum_passes=abs(residual)<=max(2,.5*len(components)),flow_basis=basis,expense_counterparty_scope='unknown',
            flow_header_evidence=surrounding,pdf_page=page['pdf_page'],printed_page_candidate=';'.join(printed),
            report_scope=meta['report_scope'],report_title=meta['report_title'],publication_date=meta.get('publication_date',''),
            source_url=meta['source_url'],report_sha256=source['report_sha256'],engine=page.get('engine',''),
            cache_path=page['cache_path'],extraction_date_utc=datetime.now(timezone.utc).isoformat(),
            status='REPORTED_EXPENSE_TABLE_EXTRACT_NUMERIC_QA_ONLY'))
    return output


def worker(source):
    sid=source['source_id'];meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
    paths=list((ROOT/f'outputs/ocr_page_cache/{sid}').glob('page_*_layout_v1.json'))+list((ROOT/f'outputs/native_page_cache/{sid}').glob('page_*_layout_v1.json'))
    rows=[]
    for path in paths:
        page=json.loads(path.read_text(encoding='utf-8'));assert page['report_sha256']==source['report_sha256']
        page['cache_path']=path.relative_to(ROOT).as_posix();rows.extend(extract(page,source,meta))
    return rows


def main():
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=ROOT/'outputs/public_expense_collection'/stamp;out.mkdir(parents=True)
    sources=[r for r in base.read(ROOT/'data/processed/public_native_source_coverage_v1.csv') if r['bank'] in base.BANKS]
    rows=[]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for r in pool.map(worker,sources):rows.extend(r)
    base.write(out/'reported_expense_table_extracts.csv',rows)
    passed=[r for r in rows if r['component_sum_passes'] and r['deposit_expense_mn'] is not None]
    summary=dict(output=out.relative_to(ROOT).as_posix(),reports_searched=len(sources),expense_tables_extracted=len(rows),expense_tables_with_unit_and_sum_check=len(passed),bank_quarters_with_checked_expense=len({(r['bank'],r['period']) for r in passed}),explicit_period_tables=sum(r['flow_basis']!='UNRESOLVED_QUARTER_VS_YTD' for r in passed),customer_only_scope_assumed=False,numeric_corrections=0,main_panel_changed=False)
    (out/'expense_collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
