"""Archive anonymous public CafeF banking statement tables and exact cells.

No login, cookies, private API, derived balances or zero filling. Periods come
from actual table headers, never the requested URL. Page scope/unit omissions
remain explicit. Aggregator data cannot silently replace consolidated PDF data.
"""
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
from html.parser import HTMLParser
from threading import Event
import argparse
import csv
import hashlib
import json
import re
import unicodedata
import requests

ROOT=Path(__file__).resolve().parents[1]
BANKS='ABB ACB BID BVB CTG EIB HDB LPB MBB MSB NAB OCB SHB SSB STB TCB TPB VAB VCB VIB VPB'.split()
STOP=Event()


def fold(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn').replace('đ','d')


class Table(HTMLParser):
    def __init__(self,target):
        super().__init__();self.target=target;self.depth=0;self.rows=[];self.row=[];self.cell=None
    def handle_starttag(self,t,a):
        if t=='table':
            if self.depth:self.depth+=1
            elif dict(a).get('id')==self.target:self.depth=1
        if self.depth==1 and t=='tr':self.row=[]
        if self.depth==1 and t in ('td','th'):self.cell=[]
    def handle_data(self,d):
        if self.depth==1 and self.cell is not None:self.cell.append(d)
    def handle_endtag(self,t):
        if self.depth==1 and t in ('td','th') and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split()));self.cell=None
        if self.depth==1 and t=='tr':self.rows.append(self.row)
        if self.depth and t=='table':self.depth-=1


def write(path,rows):
    if not rows:return
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)


def number(s):
    if not s or not re.fullmatch(r'-?\d{1,3}(?:\.\d{3})*|\(?\d{1,3}(?:\.\d{3})+\)?',s):return None
    v=int(s.replace('.','').strip('()'));return -abs(v) if s.startswith('(') else v


def acquire(job):
    bank,year,q,section=job
    cache=ROOT/'data/raw/public_archives/cafef_financial_tables';cache.mkdir(parents=True,exist_ok=True)
    prefix=f'{bank}_{year}_Q{q}_{section}'
    existing=sorted(cache.glob(prefix+'_*.metadata.json'))
    if existing:
        meta=json.loads(existing[-1].read_text(encoding='utf-8'));raw=ROOT/meta['raw_file'];body=raw.read_bytes()
        assert hashlib.sha256(body).hexdigest()==meta['sha256']
    else:
        if STOP.is_set():return dict(job=prefix,status='STOPPED_AFTER_PROVIDER_BLOCK'),[]
        url=f'https://cafef.vn/du-lieu/bao-cao-tai-chinh-ngan-hang/{bank.lower()}/{section}/{year}/{q}/0/0/bao-cao-tai-chinh-ngan-hang.chn'
        try:
            response=requests.get(url,timeout=(8,25))
            if response.status_code in (401,403,429):STOP.set()
            response.raise_for_status();body=response.content
            if len(body)>3_000_000:raise ValueError('Unexpectedly large HTML')
            if b'tableContent' not in body:raise ValueError('Expected public statement table absent')
            sha=hashlib.sha256(body).hexdigest();raw=cache/f'{prefix}_{sha[:16]}.html'
            with raw.open('xb') as f:f.write(body)
            raw.chmod(0o444)
            meta=dict(bank=bank,requested_year=year,requested_quarter=q,section=section,
                source_url=url,resolved_url=response.url,source_host_class='public_financial_aggregator',
                fetched_at_utc=datetime.now(timezone.utc).isoformat(),http_status=response.status_code,
                sha256=sha,raw_file=raw.relative_to(ROOT).as_posix(),
                report_scope='NOT_STATED_ON_PAGE_VERIFY_AGAINST_CONSOLIDATED_PDF',
                raw_number_unit='NOT_EXPLICITLY_DISPLAYED_VERIFY_SCALE_AGAINST_PDF',
                publication_date='',publication_date_status='NOT_PROVIDED')
            mp=cache/f'{prefix}_{sha[:16]}.metadata.json'
            with mp.open('x',encoding='utf-8') as f:json.dump(meta,f,ensure_ascii=False,indent=2)
            mp.chmod(0o444)
        except Exception as e:return dict(job=prefix,status='UNAVAILABLE',error=f'{type(e).__name__}: {e}'),[]
    text=body.decode('utf-8')
    header=Table('tblGridData');header.feed(text)
    table=Table('tableContent');table.feed(text)
    if len(header.rows)!=1:return dict(job=prefix,status='HEADER_REVIEW_REQUIRED'),[]
    periods=[]
    for h in header.rows[0][1:5]:
        m=re.search(r'Quý\s+([1-4])\s*-\s*(20\d\d)',h)
        periods.append(f'{m[2]}Q{m[1]}' if m else '')
    cells=[]
    for ri,row in enumerate(table.rows,1):
        if len(row)<5:continue
        label=row[0];key=re.sub(r'^\s*(?:[ivx]+\s*\.|\d+\s*\.)\s*','',fold(label)).strip()
        var=''
        if key in ('tong tai san co','tong tai san','tong cong tai san'):var='total_assets'
        elif key=='tien gui cua khach hang':var='customer_deposits'
        elif key=='tien gui cua cac to chuc tin dung khac':var='interbank_deposits'
        elif key=='tien gui va vay cac to chuc tin dung khac':var='interbank_deposits_and_borrowings'
        elif key=='cho vay khach hang':var='loans_gross_net_requires_reconciliation'
        elif key=='du phong rui ro cho vay khach hang':var='loan_loss_allowance'
        elif key in ('von chu so huu','von va cac quy'):var='equity'
        elif key=='cac khoan no chinh phu va nhnn':var='government_sbv_funding'
        elif key=='phat hanh giay to co gia':var='issued_papers'
        elif key=='tong no phai tra va von chu so huu':var='total_liabilities_equity'
        elif key=='chi phi lai va cac chi phi tuong tu':var='total_interest_expense'
        for col,period in enumerate(periods,1):
            if not period or not ('2019Q1'<=period<='2024Q4'):continue
            cells.append(dict(bank=bank,period=period,section=section,row_label=label,variable=var,
                raw_cell=row[col],raw_numeric_value=number(row[col]),raw_unit=meta['raw_number_unit'],
                report_scope=meta['report_scope'],table_id='tableContent',table_row=ri,table_data_column=col,
                actual_period_header=header.rows[0][col],source_url=meta['source_url'],
                source_sha256=meta['sha256'],raw_file=meta['raw_file'],fetched_at_utc=meta['fetched_at_utc'],
                status='PUBLIC_REPORTED_TABLE_CELL_SCOPE_UNIT_CHECK_PENDING'))
    return dict(job=prefix,status='ARCHIVED',actual_headers=';'.join(periods),table_rows=len(table.rows),cells=len(cells)),cells


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--section',choices=['bsheet','incsta'],default='bsheet');args=parser.parse_args()
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');out=ROOT/'outputs/public_table_collection'/stamp;out.mkdir(parents=True)
    jobs=[(bank,year,q,args.section) for bank in BANKS for year in range(2019,2025) for q in (2,4)]
    results=[];cells=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for f in as_completed([pool.submit(acquire,j) for j in jobs]):
            result,rows=f.result();results.append(result);cells.extend(rows)
            if len(results)%30==0:print(f'{len(results)}/{len(jobs)} public tables archived',flush=True)
    write(out/'acquisition_log.csv',results);write(out/'reported_table_cells.csv',cells)
    selected=[r for r in cells if r['variable'] and r['raw_numeric_value'] is not None]
    write(out/'mapped_raw_cells.csv',selected)
    summary=dict(output=out.relative_to(ROOT).as_posix(),requested_pages=len(jobs),archived_pages=sum(r['status']=='ARCHIVED' for r in results),unavailable_pages=sum(r['status']!='ARCHIVED' for r in results),raw_cells=len(cells),mapped_numeric_cells=len(selected),bank_quarters_with_some_data=len({(r['bank'],r['period']) for r in selected}),unit_or_scope_silently_assumed=False)
    (out/'table_collection_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
