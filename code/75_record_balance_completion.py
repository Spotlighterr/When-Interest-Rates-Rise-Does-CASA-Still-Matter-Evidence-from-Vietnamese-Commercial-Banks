"""Record manually read source images, retaining units and scope qualifications."""
from pathlib import Path
from decimal import Decimal
from datetime import datetime, timezone
import csv, json, hashlib, stat

ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(p,rows):
    if p.exists():
        assert read(p)==[{k:str(v) for k,v in r.items()} for r in rows],str(p)
        return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

# bank period: variable, literal value, PDF page, note. VND unless default million.
DATA={
'BID 2019Q1':[('g','1,024,434,938',2,'03')],
'BID 2019Q2':[('g','1,065,030,363',7,'6')],
'BID 2019Q3':[('g','1,073,510,550',2,'03')],
'BID 2019Q4':[('g','1,116,997,985',7,'11')],
'BID 2024Q2':[('g','1,882,815,402',8,'8'),('i','166,266,167',9,'14')],
'BVB 2021Q4':[('d','45,244,577',8,'16')],
'BVB 2023Q3':[('g','53,030,046',3,'V.5.1')],
'BVB 2024Q2':[('g','59,588,800',3,''),('a','90,489,517',3,''),('d','57,487,489',4,''),('i','17,361,751',4,'')],
'CTG 2019Q4':[('i','82,538,040',10,'19.1')],
'CTG 2024Q2':[('g','1,571,529,403',8,'7'),('i','249,373,882',9,'')],
'LPB 2024Q2':[('g','317,394,669',7,'10'),('i','54,882,345',8,'19')],
'MBB 2019Q1':[('i','51,503,926',35,'14; sum four explicitly labelled deposit components')],
'MBB 2019Q2':[('i','47,956,923',11,'20.1')],
'MBB 2019Q3':[('i','38,724,290',35,'14; sum four explicitly labelled deposit components')],
'MBB 2019Q4':[('i','29,550,155',11,'20.1')],
'MBB 2024Q2':[('i','72,611,054',11,'21.1')],
'MSB 2024Q1':[('a','278,789,550',6,''),('g','156,161,027',6,'9'),('d','137,823,544',7,'19'),('i','48,489,554',7,'18')],
'MSB 2024Q2':[('g','166,389,298',10,'9'),('i','43,915,825',11,'18')],
'NAB 2023Q1':[('g','128,130,369',3,'V.2'),('i','22,116,321',4,'V.7')],
'NAB 2024Q2':[('g','156,571,269',8,''),('a','228,916,682',8,''),('d','153,186,199',9,''),('i','30,365,955',9,'')],
'OCB 2024Q2':[('g','152,708,166,835,418',9,'9'),('i','31,523,263,104,082',10,'16.1')],
'SSB 2024Q2':[('g','185,958,901',7,'V.5'),('i','52,002,080',8,'')],
'STB 2019Q4':[('i','399,665',9,'17.1')],
'STB 2024Q2':[('g','516,634,843',7,'8'),('i','48,718,097',8,'16')],
'TPB 2019Q1':[('i','22,891,022',5,'17')],
'TPB 2024Q2':[('g','213,432,272',8,'10'),('i','59,481,873',9,'18')],
'VAB 2021Q2':[('g','51,369,171,889,328',7,'7'),('i','9,135,266,469,185',8,'14')],
'VCB 2024Q2':[('g','1,369,645,310',9,'5'),('i','210,681,861',10,'10')],
'VIB 2024Q2':[('g','278,906,037',7,'8'),('i','95,731,525',8,'18')],
'VPB 2019Q3':[('g','254,186,603',4,'10')],
'ACB 2023Q3':[('d','445,499,845',19,'10')],
}
VARS=dict(g='gross_loans_mn',i='interbank_deposits_mn',a='total_assets_mn',d='customer_deposits_mn')
def main():
    sources={(r['bank'],r['period']):r for r in read(ROOT/'data/processed/public_native_source_coverage_v1.csv')}
    new='MSB_2024Q1_DISCLOSURE_24HMONEY_e69e34b59ca0'
    sources['MSB','2024Q1']=dict(source_id=new)
    raw=[];normalized=[]
    for key,items in DATA.items():
        bank,period=key.split();sid=sources[bank,period]['source_id']
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8-sig'))
        for v,literal,page,note in items:
            image=ROOT/f'outputs/source_review/completion_20261207/pages/{sid}_p{page}.png'
            if bank=='ACB':image=ROOT/'outputs/source_pages/ACB_2023Q3_OFFICIAL_QUARTER_page_19.png'
            assert image.exists(),image
            unit='VND' if bank in ('OCB','VAB') else 'VND million'
            scope='BANK_ONLY_SCOPE_EQUIVALENCE_REVIEW_PENDING' if key in ('LPB 2024Q2','TPB 2019Q1') else 'consolidated'
            printed={'MSB':str(page-3),'ACB':'17'}.get(bank,'NOT_CAPTURED; see source image')
            r=dict(bank=bank,period=period,variable=VARS[v],raw_value=literal,unit=unit,report_scope=scope,
                source_id=sid,report_title=meta.get('report_title',''),publication_date=meta.get('publication_date',''),
                publication_date_status='UNVERIFIED' if not meta.get('publication_date') else 'SOURCE_METADATA',
                pdf_page=page,printed_page=printed,note=note,source_url=meta.get('source_url',''),
                report_sha256=sha(ROOT/f'data/raw/reports/{sid}.pdf'),image_path=image.relative_to(ROOT).as_posix(),
                image_sha256=sha(image),extraction_date='2026-12-07',
                transformation='sum four observed deposit components' if bank=='MBB' and page==35 else 'none',
                observed_components='7019260+752720+36437488+7294458' if key=='MBB 2019Q1' else '6024883+26132+22459910+10213365' if key=='MBB 2019Q3' else '',
                correction='supersedes legacy ACB customer deposits 445989845; original retained' if bank=='ACB' else '')
            raw.append(r)
            value=Decimal(literal.replace(',',''))/(Decimal(1000000) if unit=='VND' else 1)
            if r['observed_components']:assert sum(map(int,r['observed_components'].split('+')))==value
            normalized.append(dict(r,value_vnd_mn=str(value),normalization='raw VND / 1000000' if unit=='VND' else 'identity'))
    rawpath=ROOT/'data/raw/extracts/balance_completion_20261207_v1.csv'
    save(rawpath,raw);rawpath.chmod(stat.S_IREAD)
    save(ROOT/'data/processed/balance_completion_20261207_v1.csv',normalized)
    selection=read(ROOT/'data/public_22_selected_reports_v1.csv')
    for r in selection:
        if r['bank']=='MSB' and r['period']=='2024Q1':
            r.update(source_id=new,source_url=sources_url(raw,new),report_scope='consolidated',report_title='MSB consolidated interim financial statements Q1 2024',content_validation='VISUALLY_CONFIRMED_PDF_PAGES_6_7; report date 2024-04-25; publication not independently verified')
    save(ROOT/'data/public_21_selected_reports_v2.csv',selection)
    print(json.dumps(dict(manual_cells=len(raw),scope_qualified=sum(r['report_scope']!='consolidated' for r in raw),source_replaced=new)))
def sources_url(rows,sid):return next(r['source_url'] for r in rows if r['source_id']==sid)
if __name__=='__main__':main()
