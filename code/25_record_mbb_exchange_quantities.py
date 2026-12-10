"""Visually checked MB current and explicitly marked year-end comparative stocks.

Comparatives are directly reported balances, never estimated or interpolated.
They retain the later source-report date and the prior-year observation period.
Reviewed/original year-end versions should be reconciled before final sampling.
"""
import json
from transcription import record_images

SPECS = [
 ('2023Q1','2023Q1','EXCHANGE_MIRROR',40,32,'III.17',[149281568,291597200,2944944,8590999,452414711,182106107,270308604]),
 ('2023Q3','2023Q3','EXCHANGE_MIRROR',41,33,'III.17',[161140755,307250259,2559358,8782196,479732568,192395218,287337350]),
 ('2024Q1','2024Q1','EXCHANGE_ARCHIVE',41,33,'III.17',[194084946,354037228,3004942,7698946,558826062,208654409,350171653]),
 ('2024Q2','2024Q2','EXCHANGE_MIRROR',60,56,'22',[230210233,379611363,5149011,3647031,618617638,245156021,373461617]),
 ('2024Q3','2024Q3','EXCHANGE_MIRROR',42,34,'III.17',[223762549,398256176,1517061,4031567,627567353,234512696,393054657]),
 ('2022Q4','2023Q1','EXCHANGE_MIRROR',40,32,'III.17',[166971567,263452170,2827115,10354786,443605638,198871976,244733662]),
 ('2023Q4','2024Q2','EXCHANGE_MIRROR',60,56,'22',[216092296,339421432,3263844,8755005,567532577,238813451,328719126]),
]
VARIABLES = ['demand_deposits_mn','term_deposits_mn','special_deposits_mn',
             'margin_deposits_mn','customer_deposits_mn',
             'corporate_deposits_mn','individual_deposits_mn']
LABELS = ['Tiền gửi không kỳ hạn','Tiền gửi có kỳ hạn','Tiền gửi vốn chuyên dùng',
          'Tiền ký quỹ','Tổng tiền gửi của khách hàng','Tiền gửi của TCKT','Tiền gửi của cá nhân']


def main():
    count = 0
    for observed,reported,kind,page,printed,note,values in SPECS:
        assert sum(values[:4]) == values[4], observed
        assert sum(values[5:]) == values[4], observed
        rows=[(v,f'{a:,}',label,page,printed,note)
              for v,a,label in zip(VARIABLES,values,LABELS)]
        count+=len(record_images(f'MBB_{reported}_{kind}',rows,
                   f'MBB_exchange_quantity_{observed}',
                   observation_period=observed if observed!=reported else None))
    values=[164396511,299231205,2560534,9217875,475406125,193983581,281422544]
    assert sum(values[:4])==values[4] and sum(values[5:])==values[4]
    rows=[(v,f'{a:,}',label,58,56,'22') for v,a,label in zip(VARIABLES,values,LABELS)]
    count+=len(record_images('MBB_2023Q2_HOSE_REVIEWED',rows,'MBB_exchange_quantity_2023Q2'))
    print(json.dumps(dict(new_raw_lines=count,new_bank_quarters=len(SPECS)+1,
                          prior_year_end_comparative_quarters=2)))


if __name__=='__main__':main()
