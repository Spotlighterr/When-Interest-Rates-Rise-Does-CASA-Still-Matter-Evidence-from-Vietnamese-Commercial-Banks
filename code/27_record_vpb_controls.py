"""Visually verified VPBank balance controls, preferring audited year-end values.

The three known Q4 asset revisions are preserved separately from selected data.
Gross loans exclude the loan-loss provision; total assets include provisions.
"""
import csv,hashlib,json
from datetime import datetime,timezone
from transcription import ROOT,record_images

SPECS=[
 ('2020Q4','AUDITED',7,6,419026527,290816086),
 ('2021Q1','QUARTER',5,3,436241186,301172723),
 ('2021Q2','QUARTER',5,3,451767038,310852523),
 ('2021Q3','QUARTER',5,3,479431926,317290648),
 ('2021Q4','AUDITED',6,5,547409439,355281219),
 ('2022Q1','QUARTER',5,3,563923685,374457058),
 ('2022Q2','QUARTER',5,3,608275139,392504254),
 ('2022Q3','QUARTER',5,3,595901874,402647324),
 ('2022Q4','AUDITED',9,6,631012886,438338047),
 ('2023Q1','QUARTER',5,3,677623733,463469068),
 ('2023Q2','QUARTER',5,3,739761986,488644495),
 ('2023Q3','QUARTER',5,3,780212730,521566286),
 ('2023Q4','AUDITED',8,6,817566922,566271290),
 ('2024Q1','QUARTER',5,3,822366981,582691308),
 ('2024Q2','QUARTER',5,3,864391981,624277460),
 ('2024Q3','QUARTER',5,3,858884594,635344648),
 ('2024Q4','AUDITED',8,6,923847637,692875738),
]


def main():
    count=0
    for per,kind,p,printed,assets,loans in SPECS:
        assert assets>loans>0
        sid=f'VPB_{per}_OFFICIAL_{kind}'
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        specs=[('total_assets_mn',f'{assets:,}','TỔNG TÀI SẢN',p,printed,'B02 statement'),
               ('gross_loans_mn',f'{loans:,}','Cho vay khách hàng trước dự phòng rủi ro',p,printed,'10')]
        count+=len(record_images(sid,specs,f'VPB_controls_{per}',meta['publication_date'],
                                  'VERIFIED_OFFICIAL_BANK_ARCHIVE'))
    versions=[]
    selected={r[0]:r[4] for r in SPECS}
    for per,value in [('2021Q4',547626129),('2022Q4',631073662),('2023Q4',817699538)]:
        sid=f'VPB_{per}_OFFICIAL_QUARTER';m=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        image=ROOT/f'outputs/source_pages/{sid}_page_5.png';assert image.exists()
        versions.append(dict(bank='VPB',period=per,variable='total_assets_mn',raw_value=f'{value:,}',
           raw_unit='VND million',report_scope='consolidated',source_id=sid,report_title=m['report_title'],
           publication_date=m['publication_date'],source_url=m['source_url'],report_sha256=m['sha256'],
           pdf_page=5,printed_page=3,note='B02 statement',reviewed_image=image.relative_to(ROOT).as_posix(),
           reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
           extraction_date_utc=datetime.now(timezone.utc).isoformat(),transformation='none',
           selected_value_vnd_mn=selected[per],selected_source_id=f'VPB_{per}_OFFICIAL_AUDITED',
           selection_reason='Audited consolidated year-end report takes precedence; original Q4 retained as alternate',
           difference_vnd_mn=value-selected[per]))
    directory=ROOT/'data/raw/version_checks';directory.mkdir(exist_ok=True)
    target=directory/'VPB_Q4_assets_alternates_v1.csv'
    if target.exists():
        old=list(csv.DictReader(target.open(encoding='utf-8-sig',newline='')))
        assert [(r['period'],r['raw_value']) for r in versions]==[(r['period'],r['raw_value']) for r in old]
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=versions[0]);w.writeheader();w.writerows(versions)
        target.chmod(0o444)
    print(json.dumps(dict(new_main_lines=count,alternate_asset_versions=len(versions))))


if __name__=='__main__':main()
