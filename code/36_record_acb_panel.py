"""Transcribe visually reviewed ACB consolidated source pages, with lineage.

Demand-account balances retain the separately labelled non-term savings category
as a different field; the main demand-account series is never silently enlarged.
Annual/reviewed reports split currencies: raw components remain separate values.
"""
import csv,json
from transcription import ROOT,record_images

# Period, PDF page, printed page, customer note, demand total or (VND,FX),
# total customer deposits, margin total or components, special total/components.
DEPOSITS=[
 ('2020Q1',20,18,'V.10',49747686,312653631,1478544,510473),
 ('2020Q2',20,18,'V.10',57716071,330551052,1582336,501205),
 ('2020Q3',20,18,'V.10',61671637,334729380,1628782,724120),
 ('2020Q4',58,56,'16.1',(69109913,4954665),353195838,(1724879,50103),(114989,415540)),
 ('2021Q1',20,18,'V.10',75513384,352217653,1624621,535378),
 ('2021Q2',59,57,'16',(71712240,5295407),358474148,(1536303,109413),(127717,355435)),
 ('2021Q3',20,18,'V.10',80191835,365770473,1625986,640946),
 ('2021Q4',58,56,'16.1',(87534456,6795095),379920669,(1681719,104092),(168865,463462)),
 ('2022Q1',20,18,'V.9',101444760,386050921,1773302,651300),
 ('2022Q2',60,58,'17',(88023088,6637354),388131932,(1681034,132624),(181723,448821)),
 ('2022Q3',19,17,'V.10',92556466,392023517,1749020,279124),
 ('2022Q4',60,58,'17.1',(82536880,7607695),413952789,(1573944,121733),(133244,339885)),
 ('2023Q1',19,17,'V.10',83353833,422755092,1460957,416965),
 ('2023Q2',59,57,'17',(81071362,6905770),432410465,(1303566,95721),(563888,237324)),
 ('2023Q3',19,17,'V.10',89919130,445989845,1621975,415870),
 ('2023Q4',60,58,'17.1',(96559181,7411358),482702731,(1698777,113479),(199592,248320)),
 ('2024Q1',19,17,'V.10',106702747,492804396,1900460,4558938),
 ('2024Q2',60,58,'17',(99661683,8362036),511695775,(1748014,97263),(186885,334842)),
 ('2024Q3',19,17,'V.10',107460353,512123668,1989019,325774),
 ('2024Q4',62,60,'17.1',(109736496,8447796),537304578,(2325735,130680),(105727,210841)),
]

# Period, page, printed page, total assets, gross customer loans, loan note.
CONTROLS=[
 ('2020Q1',3,1,387396053,274793621,'V.4'),
 ('2020Q2',3,1,396760420,283755020,'V.4'),
 ('2020Q3',3,1,418748315,297385546,'V.4'),
 ('2020Q4',7,5,444530104,311478989,'9'),
 ('2021Q1',3,1,449514732,324311117,'V.4'),
 ('2021Q2',7,5,471275438,341667500,'9'),
 ('2021Q3',3,1,479308753,336491602,'V.4'),
 ('2021Q4',7,5,527769944,361912538,'9'),
 ('2022Q1',3,1,528636428,379982950,'V.4'),
 ('2022Q2',7,5,543736728,395598651,'9'),
 ('2022Q3',3,1,561113724,402250931,'V.4'),
 ('2022Q4',7,5,607875185,413706244,'9'),
 ('2023Q1',3,1,611223523,411288535,'V.4'),
 ('2023Q2',7,5,630893170,434031946,'9'),
 ('2023Q3',3,1,648509938,449751645,'V.4'),
 ('2023Q4',7,5,718794589,487601852,'9'),
 ('2024Q1',3,1,727297968,506112216,'V.4'),
 ('2024Q2',7,5,769678700,550172293,'9'),
 ('2024Q3',3,1,777392922,554908474,'V.4'),
 ('2024Q4',7,5,864005703,580686248,'9'),
]

# Period, source page, printed page, CI deposits (not borrowings), note.
INTERBANK=[
 ('2020Q1',20,18,8751397,'V.9'),
 ('2020Q2',20,18,1206761,'V.9'),
 ('2020Q3',20,18,16864702,'V.9'),
 ('2020Q4',8,6,15081349,'15'),
 ('2021Q1',20,18,12716189,'V.9'),
 ('2021Q2',8,6,23163325,'15'),
 ('2021Q3',20,18,15590716,'V.9'),
 ('2021Q4',8,6,41380571,'15'),
 ('2022Q1',19,17,33738728,'V.8'),
 ('2022Q2',8,6,47406328,'16'),
 ('2022Q3',19,17,45532365,'V.9'),
 ('2022Q4',8,6,60002732,'16'),
 ('2023Q1',19,17,49413866,'V.9'),
 ('2023Q2',8,6,65531668,'16'),
 ('2023Q3',19,17,57302246,'V.9'),
 ('2023Q4',8,6,80719473,'16'),
 ('2024Q1',19,17,79378578,'V.9'),
 ('2024Q2',8,6,77935170,'16'),
 ('2024Q3',19,17,59589089,'V.9'),
 ('2024Q4',8,6,91573962,'16'),
]

EXPENSES=[
 ('2020Q1',24,22,4011521,'VI.2'),
 ('2020Q2',24,22,8088185,'VI.2'),
 ('2020Q3',24,22,11958205,'VI.2'),
 ('2020Q4',64,62,15568750,'22'),
 ('2021Q1',24,22,3281314,'VI.2'),
 ('2021Q2',65,63,6510440,'22'),
 ('2021Q3',24,22,9821382,'VI.2'),
 ('2021Q4',64,62,13042372,'22'),
 ('2022Q1',23,21,3175434,'VI.2'),
 ('2022Q2',65,63,6551113,'23'),
 ('2022Q3',23,21,10355718,'VI.2'),
 ('2022Q4',65,63,15212277,'23'),
 ('2023Q1',23,21,6283828,'VI.2'),
 ('2023Q2',64,62,12869492,'23'),
 ('2023Q3',23,21,18936382,'VI.2'),
 ('2023Q4',65,63,24278850,'23'),
 ('2024Q1',23,21,4437027,'VI.2'),
 ('2024Q2',65,63,8941010,'23'),
 ('2024Q3',23,21,13736697,'VI.2'),
 ('2024Q4',67,65,18675100,'23'),
]

NONTERM_SAVINGS=[
 ('2024Q1',19,17,'V.10',3902659),
 ('2024Q2',60,58,'17',(293713,3753992)),
 ('2024Q3',19,17,'V.10',3891847),
 ('2024Q4',62,60,'17.1',(519602,3959500)),
]


def source_for(period):
    if period=='2020Q4':return 'ACB_2021Q4_OFFICIAL_AUDITED'
    matches=list((ROOT/'data/raw/metadata').glob(f'ACB_{period}_*.json'))
    assert len(matches)==1,(period,matches)
    return matches[0].stem


def main():
    for table in [DEPOSITS,CONTROLS,INTERBANK,EXPENSES]:
        assert len(table)==20 and len({r[0] for r in table})==20
    specs={}
    def add(period,var,value,label,page,printed,note):
        specs.setdefault(period,[]).append((var,f'{value:,}'.replace(',','.'),label,page,printed,note))
    def components(period,field,value,label,page,printed,note):
        if isinstance(value,tuple):
            for suffix,v in zip(['vnd_mn','fx_mn'],value):
                add(period,field.replace('_mn','_'+suffix),v,label+' - '+suffix,page,printed,note)
        else:add(period,field,value,label,page,printed,note)
    for per,p,pr,note,demand,total,margin,special in DEPOSITS:
        components(per,'demand_deposits_mn',demand,'Tien gui khong ky han',p,pr,note)
        add(per,'customer_deposits_mn',total,'Tong tien gui cua khach hang',p,pr,note)
        components(per,'margin_deposits_mn',margin,'Tien gui ky quy',p,pr,note)
        components(per,'special_deposits_mn',special,'Tien gui von chuyen dung',p,pr,note)
    for per,p,pr,assets,loans,note in CONTROLS:
        add(per,'total_assets_mn',assets,'Tong cong tai san',p,pr,'B02 consolidated balance sheet')
        add(per,'gross_loans_mn',loans,'Cho vay khach hang before provision',p,pr,note)
    for per,p,pr,value,note in INTERBANK:
        add(per,'interbank_deposits_mn',value,'Tien gui cua cac TCTD khac; excludes borrowings',p,pr,note)
    for per,p,pr,value,note in EXPENSES:
        add(per,'deposit_expense_annual_mn' if per.endswith('Q4') else 'deposit_expense_ytd_mn',
            value,'Tra lai tien gui; counterparty scope unresolved',p,pr,note)
    for per,p,pr,note,value in NONTERM_SAVINGS:
        components(per,'nonterm_savings_deposits_mn',value,'Tien gui tiet kiem khong ky han; separate from demand-account line',p,pr,note)
    count=0
    for per,entries in sorted(specs.items()):
        norm=record_images(source_for(per),entries,f'ACB_panel_{per}',observation_period=per if per=='2020Q4' else None)
        count+=len(norm)
    norm=record_images('ACB_2023Q4_OFFICIAL_AUDITED',[
        ('all_savings_deposits_vnd_mn','269.762.831','Tien gui tiet kiem - VND; unsplit savings category',60,58,'17.1'),
        ('all_savings_deposits_fx_mn','4.320.576','Tien gui tiet kiem - FX; unsplit savings category',60,58,'17.1')],
        'ACB_savings_definition_original_2023Q4')
    count+=len(norm)
    norm=record_images('ACB_2024Q3_OFFICIAL_QUARTER',[
        ('nonterm_savings_deposits_mn','4.483.749','Tien gui tiet kiem khong ky han; comparative 31.12.2023',20,18,'V.10'),
        ('term_savings_deposits_mn','269.599.658','Tien gui tiet kiem co ky han; comparative 31.12.2023',20,18,'V.10'),
        ('demand_account_comparative_mn','103.970.539','Tien gui khong ky han; comparative 31.12.2023',20,18,'V.10')],
        'ACB_savings_definition_comparative_2023Q4',observation_period='2023Q4')
    count+=len(norm)
    print(json.dumps(dict(bank='ACB',periods=len(specs),raw_values=count,expense_scope='unknown',imputed=0)))


if __name__=='__main__':main()
