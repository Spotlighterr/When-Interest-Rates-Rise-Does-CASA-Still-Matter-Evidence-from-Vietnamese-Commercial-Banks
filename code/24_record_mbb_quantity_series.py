"""Five MB consolidated deposit tables visually reviewed on PDF page 40 / 32.

The retained files are publisher mirrors; official-host equivalence and issuer
publication dates remain unresolved. No expense observations are inferred.
"""
import json
from transcription import record_images

SPECS = [
 ('2021Q1',[111608102,206916123,2956482,6445990,327926697,156615775,171310922]),
 ('2021Q2',[119016512,206797065,3220563,14460189,343494329,165476847,178017482]),
 ('2021Q3',[124118549,200487285,5038417,14305187,343949438,163358063,180591375]),
 ('2021Q4',[171396096,197179579,4388708,11727772,384692155,183157168,201534987]),
 ('2022Q1',[161673416,215582523,3535731,9381837,390173507,172334493,217839014]),
]
VARIABLES = ['demand_deposits_mn','term_deposits_mn','special_deposits_mn',
             'margin_deposits_mn','customer_deposits_mn',
             'corporate_deposits_mn','individual_deposits_mn']
LABELS = ['Tiền, vàng gửi không kỳ hạn','Tiền, vàng gửi có kỳ hạn',
          'Tiền gửi vốn chuyên dùng','Tiền ký quỹ','Tổng tiền gửi của khách hàng',
          'Tiền gửi của TCKT','Tiền gửi của cá nhân']


def main():
    count = 0
    for period,values in SPECS:
        assert sum(values[:4]) == values[4], period
        assert sum(values[5:]) == values[4], period
        rows = [(v,f'{a:,}',label,40,32,'III.17')
                for v,a,label in zip(VARIABLES,values,LABELS)]
        count += len(record_images(f'MBB_{period}_YEARPATH_MIRROR',rows,
                                   f'MBB_quantity_{period}'))
    print(json.dumps(dict(new_raw_lines=count,new_bank_quarters=len(SPECS))))


if __name__ == '__main__':
    main()
