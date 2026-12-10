"""Deposit stocks transcribed after visual review of all 13 retained PDF pages.

OCR is a navigation aid only. Examples corrected from images: 2021Q1 demand
38,784,806 (not OCR 38,784,803); 2023Q1 household 198,810,786.
"""
import json
from transcription import ROOT, record_images

# period, PDF page, printed page, note, demand, term, special, margin, total,
# household/business-household balance (not a corporate-balance complement).
SPECS = [
 ('2021Q1',44,42,'19',[38784806,192948774,30386,662737,232426703,116084766]),
 ('2021Q2',42,40,'19',[42347619,190452113,62838,728780,233591350,114414014]),
 ('2021Q3',43,41,'19',[51470929,187042902,63807,779682,239357320,111387645]),
 ('2021Q4',47,45,'19',[53004407,187750149,78364,1004108,241837028,114643104]),
 ('2022Q1',50,48,'20',[56051413,215066561,106882,2923841,274148697,127418891]),
 ('2022Q4',57,55,'20',[50149266,249386270,67894,3547987,303151417,168798744]),
 ('2023Q1',58,56,'20',[44699623,284142521,451703,1890581,331184428,198810786]),
 ('2023Q2',59,57,'20',[56280979,329635659,134886,1559620,387611144,236824968]),
 ('2023Q3',59,57,'20',[69165905,350678188,99118,1528537,421471748,266553013]),
 ('2023Q4',61,59,'20',[75333245,365220955,83763,1730418,442368381,292614183]),
 ('2024Q1',61,59,'20',[63817142,390021971,101269,1877096,455817478,297829007]),
 ('2024Q2',59,57,'20',[82442237,386878601,207292,1820486,471348616,311546850]),
 ('2024Q3',58,56,'20',[64883414,408570817,210550,2117558,475782339,299552977]),
]
VARIABLES = ['demand_deposits_mn','term_deposits_mn','special_deposits_mn',
             'margin_deposits_mn','customer_deposits_mn','individual_deposits_mn']
LABELS = ['Tiền gửi không kỳ hạn','Tiền gửi có kỳ hạn','Tiền gửi vốn chuyên dùng',
          'Tiền ký quỹ','Tổng tiền gửi của khách hàng','Hộ kinh doanh, cá nhân']


def main():
    count = 0
    for period,page,printed,note,values in SPECS:
        assert sum(values[:4]) == values[4], period
        assert 0 < values[5] < values[4], period
        sid = f'VPB_{period}_OFFICIAL_QUARTER'
        meta = json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        rows = [(v,f'{a:,}',label,page,printed,note)
                for v,a,label in zip(VARIABLES,values,LABELS)]
        count += len(record_images(sid,rows,f'VPB_quantity_{period}',
                     meta['publication_date'],'VERIFIED_OFFICIAL_BANK_ARCHIVE'))
    print(json.dumps(dict(new_raw_lines=count,new_bank_quarters=len(SPECS),
                          vpb_quarters_now=20)))


if __name__ == '__main__':
    main()
