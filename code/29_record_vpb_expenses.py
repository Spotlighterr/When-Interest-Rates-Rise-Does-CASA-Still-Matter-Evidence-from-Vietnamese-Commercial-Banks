"""Visually reviewed deposit-expense disclosures; no customer-only assumption.

2021 annual expense is the explicitly labeled 2021 comparative in the 2022
audited statement. It remains an annual flow, not Q4-only expenditure.
"""
import json
from transcription import ROOT,record_images

SPECS=[
 ('2021Q1','2021Q1','QUARTER',50,48,'27',2551650),
 ('2021Q2','2021Q2','QUARTER',48,46,'27',5110063),
 ('2021Q3','2021Q3','QUARTER',49,47,'27',7479961),
 ('2021Q4','2022Q4','AUDITED',68,65,'28',9808043),
 ('2022Q1','2022Q1','QUARTER',57,55,'28',2616992),
 ('2022Q4','2022Q4','AUDITED',68,65,'28',13336596),
 ('2023Q1','2023Q1','QUARTER',66,64,'28',5536724),
 ('2023Q2','2023Q2','QUARTER',67,65,'28',12306348),
 ('2023Q3','2023Q3','QUARTER',67,65,'28',19524839),
 ('2023Q4','2023Q4','AUDITED',74,72,'28',26071508),
 ('2024Q1','2024Q1','QUARTER',68,66,'28',5725655),
 ('2024Q2','2024Q2','QUARTER',66,64,'28',10698816),
 ('2024Q3','2024Q3','QUARTER',65,63,'28',15745498),
]


def main():
    count=0
    for obs,reported,kind,page,printed,note,value in SPECS:
        var='deposit_expense_annual_mn' if obs.endswith('Q4') else 'deposit_expense_ytd_mn'
        sid=f'VPB_{reported}_OFFICIAL_{kind}'
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        count+=len(record_images(sid,[(var,f'{value:,}','Trả lãi tiền gửi',page,printed,note)],
                  f'VPB_expense_{obs}',meta['publication_date'],'VERIFIED_OFFICIAL_BANK_ARCHIVE',
                  observation_period=obs if obs!=reported else None))
    print(json.dumps(dict(new_main_lines=count,expense_scope='unknown',missing_values_filled=0)))


if __name__=='__main__':main()
