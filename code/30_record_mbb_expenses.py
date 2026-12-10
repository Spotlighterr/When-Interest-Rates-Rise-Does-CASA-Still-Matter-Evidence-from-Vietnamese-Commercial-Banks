"""Visually checked MB deposit-interest disclosures, annual and YTD kept apart."""
from transcription import ROOT,record_images
import json

SPECS=[
 ('2021Q1','YEARPATH_MIRROR',43,35,'IV.1',2302134),
 ('2021Q2','YEARPATH_MIRROR',43,35,'IV.1',4655411),
 ('2021Q3','YEARPATH_MIRROR',43,35,'IV.1',6935120),
 ('2021Q4','YEARPATH_MIRROR',43,35,'IV.1',9031967),
 ('2022Q1','YEARPATH_MIRROR',43,35,'IV.1',2290394),
 ('2023Q1','EXCHANGE_MIRROR',43,35,'IV.1',5186003),
 ('2023Q2','HOSE_REVIEWED',63,61,'28',10803348),
 ('2023Q3','EXCHANGE_MIRROR',44,36,'IV.1',15953073),
 ('2024Q1','EXCHANGE_ARCHIVE',44,36,'IV.1',4381526),
 ('2024Q2','EXCHANGE_MIRROR',65,61,'28',8656569),
 ('2024Q3','EXCHANGE_MIRROR',45,37,'IV.1',13320061),
]


def main():
    n=0
    for per,kind,page,printed,note,value in SPECS:
        sid=f'MBB_{per}_{kind}';meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        var='deposit_expense_annual_mn' if per.endswith('Q4') else 'deposit_expense_ytd_mn'
        label='Trả lãi tiền gửi' if kind in ['HOSE_REVIEWED','EXCHANGE_MIRROR'] and per in ['2023Q2','2024Q2'] else 'Chi lãi tiền gửi'
        n+=len(record_images(sid,[(var,f'({value:,})',label,page,printed,note)],f'MBB_expense_{per}'))
    print(json.dumps(dict(new_main_lines=n,expense_scope='unknown')))


if __name__=='__main__':main()
