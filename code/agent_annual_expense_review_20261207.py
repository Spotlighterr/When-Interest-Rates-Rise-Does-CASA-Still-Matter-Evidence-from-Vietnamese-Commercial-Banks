"""Annual/9M expense notes actually reviewed in original retained PDF images.

No customer-only assumption. Each annual Q4 flow uses immediately preceding
same-year 9M, same consolidated scope. Original transcriptions are immutable.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv, json
from transcription import record_images

ROOT=Path(__file__).resolve().parents[1]
# sid, PDF page, printed page, note, deposit/loan/paper/other/total, disclosure date
TABLES=[
('CTG_2022Q4_MIRROR_b0eecf762f41',50,'46','26',[48089159,3147687,3786570,1849263,56872679],'2023-03-31'),
('CTG_2023Q4_MIRROR_f93a409dc6d7',50,'45','26',[68832836,3377151,6731245,773027,79714259],'2024-03-29'),
('CTG_2023Q3_MIRROR_74fb27a05cde',49,'45','15',[53081026,2654511,5041290,426752,61203579],''),
('CTG_2024Q4_MIRROR_554d602e92cb',50,'47','26',[52868897,2477779,6493137,218078,62057891],'2025-03-05'),
('CTG_2024Q3_MIRROR_9e94e5a8e9c5',51,'48','15',[38931147,2111599,4686187,195036,45923969],''),
('MSB_2022Q4_MIRROR_8ad464769a3b',53,'49','26',[3404093,845561,625349,55320,4930323],''),
('MSB_2022Q3_MIRROR_10d8bcb3a5b2',44,'40','26',[2288955,572265,472341,43358,3376919],''),
('MSB_2023Q4_MIRROR_90c765ef502b',53,'49','26',[7608989,1457534,644767,51280,9762570],''),
('MSB_2023Q3_MIRROR_c8215ebfe735',43,'39','26',[5946692,1109746,482456,35381,7574275],''),
('MSB_2024Q4_MIRROR_8d2667d10dc7',52,'48','25',[5749485,1962713,690506,35489,8438193],''),
('MSB_2024Q3_MIRROR_2167a50e2fcb',42,'39','25',[4122930,1567049,454591,22216,6166786],''),
('SSB_2021Q4_MIRROR_9bff25b59121',56,'54','27',[5820082,153714,538819,105780,6618395],''),
('SSB_2021Q3_MIRROR_c8de6c7b9459',39,'36','22',[4501833,104202,387785,62717,5056537],''),
('SSB_2022Q4_MIRROR_3f3d698a73d2',51,'50','27',[6494356,556747,972850,119920,8143873],''),
('SSB_2023Q4_MIRROR_5289ad2f1eb7',53,'51','23',[9770507,1558062,1214618,104584,12647771],''),
('SSB_2023Q3_MIRROR_ea5e6e4e8f2b',47,'45','22',[7520960,1159158,943302,71804,9695224],''),
('SSB_2024Q4_MIRROR_bd63bb4d7823',54,'51','22',[7884456,1596459,939258,330022,10750195],''),
('SSB_2024Q3_MIRROR_7ded67e4b7b6',48,'45','22',[5758562,1179906,671689,297058,7907215],''),
]
BASEVARS=['deposit_expense','loan_interest_expense','issued_paper_interest_expense','other_interest_expense','total_interest_expense']
LABELS=['Interest expense for deposits; source label Tra lai tien gui / Chi phi lai tien gui',
        'Interest expense for borrowing','Interest expense for issued papers',
        'Other credit activity interest expense','Total interest and similar expenses']

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    if p.exists():
        old=read(p)
        assert [(r['bank'],r['period'],str(r['deposit_expense_quarter_mn'])) for r in rows]==[(r['bank'],r['period'],r['deposit_expense_quarter_mn']) for r in old]
        return
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

def main():
    collected={};audit=[]
    for sid,page,printed,note,values,pub in TABLES:
        assert sum(values[:4])==values[4],(sid,values)
        bank,period=sid.split('_')[:2];suffix='annual_mn' if period.endswith('Q4') else 'ytd_mn'
        stem=f'{bank}_agent_annual_review_{period}'
        specs=[(base+'_'+suffix,f'{value:,}'.replace(',','.'),label,page,printed,note) for base,value,label in zip(BASEVARS,values,LABELS)]
        rows=record_images(sid,specs,stem,publication_date=pub,
            publication_status='VERIFIED_FROM_DISCLOSURE_COVER' if pub else 'UNVERIFIED')
        collected[bank,period]=rows[0]
        audit.append(dict(bank=bank,period=period,source_id=sid,pdf_page=page,printed_page=printed,note=note,
            deposit_expense_mn=values[0],reported_total_mn=values[4],component_sum_passes=True,
            scope='consolidated',counterparty_scope='unknown',
            basis='ANNUAL' if period.endswith('Q4') else '9M_YTD',
            basis_evidence='Explicit year/full-year header and report cover for CTG annual; explicit 1 Jan to 30 Sep / nine-month / cumulative header for Q3',
            extract_path=f'data/raw/extracts/{stem}_transcription_v1.csv'))
    # Pre-existing manual 9M extracts remain immutable and are used with their audit.
    for bank in ('CTG','SSB'):
        rows=read(ROOT/f'data/processed/{bank}_gap_review_2022Q3_pilot_values_v1.csv')
        collected[bank,'2022Q3']=next(r for r in rows if r['variable']=='deposit_expense_ytd_mn')
    flows=[]
    for key,annual in collected.items():
        bank,period=key
        if not period.endswith('Q4'):continue
        previous=collected.get((bank,period[:4]+'Q3'))
        assert previous,(bank,period)
        assert annual['report_scope']==previous['report_scope']=='consolidated'
        total=int(annual['value_vnd_mn']);nine=int(previous['value_vnd_mn']);assert total>=nine
        flows.append(dict(bank=bank,period=period,deposit_expense_quarter_mn=total-nine,
            expense_scope='unknown',report_scope='consolidated',origin='VISUALLY_REVIEWED_SAME_YEAR_ANNUAL_MINUS_9M',
            input_annual_mn=total,input_9m_mn=nine,source_ids=annual['source_id']+';'+previous['source_id'],
            annual_pdf_page=annual['pdf_page'],nine_month_pdf_page=previous['pdf_page'],
            annual_printed_page=annual['printed_page'],nine_month_printed_page=previous['printed_page'],
            annual_note=annual['note'],nine_month_note=previous['note'],
            annual_url=annual['source_url'],nine_month_url=previous['source_url'],
            annual_report_sha256=annual['report_sha256'],nine_month_report_sha256=previous['report_sha256'],
            annual_extract=f'data/raw/extracts/{bank}_agent_annual_review_{period}_transcription_v1.csv',
            previous_evidence=previous['reviewed_image'],
            audit='Both original note pages visually reviewed; same-year immediately preceding YTD; customer-only counterparty scope not asserted'))
    assert len(flows)==10 and len({(r['bank'],r['period']) for r in flows})==10
    write(ROOT/'data/processed/agent_annual_expense_flows_20261207_v1.csv',flows)
    (ROOT/'data/processed/agent_annual_expense_review_audit_20261207_v1.json').write_text(json.dumps(dict(
        reviewed_tables=len(TABLES),new_raw_values=len(TABLES)*5,derived_quarter_flows=len(flows),tables=audit,
        numeric_component_checks_passed=True,source_9m_pairs_same_year_and_scope=True,unknown_counterparty_scope_preserved=True),indent=2),encoding='utf-8')
    print(json.dumps(dict(reviewed_tables=len(TABLES),new_raw_values=len(TABLES)*5,derived_quarter_flows=len(flows),flows=[dict(bank=r['bank'],period=r['period'],value=r['deposit_expense_quarter_mn']) for r in flows]),indent=2))
if __name__=='__main__':main()
