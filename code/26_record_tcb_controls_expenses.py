"""Checked TCB statement controls/expense notes; preserve unknown expense scope.

Searchable text is checked against the exact current-column label and amount.
The scanned Q1 2022 balance/notes were reviewed as retained page images.
Annual totals are separate observations, never labeled Q4-only expense.
"""
import csv,hashlib,json,re
from datetime import datetime,timezone
from transcription import ROOT,record_images

# quarter, balance page/printed page, assets, gross loans, loan note,
# CI note page/printed/note, demand CI, term CI, total CI,
# expense page/printed/note, deposit expense magnitude.
SPECS=[
 ('2020Q4',8,7,439602933,277524615,'8',None,None,None,None,None,None,57,56,'23',8195501),
 ('2021Q1',5,3,462822690,296290213,'8',40,38,'17',594833,24014705,24609538,44,42,'23',1513317),
 ('2021Q2',9,6,504303766,313513991,'9',48,45,'17.1',1203723,42657524,43861247,57,54,'25',3101502),
 ('2021Q3',5,3,541635295,321042016,'8',40,38,'17',375985,30702840,31078825,44,42,'23',4765093),
 ('2021Q4',8,6,568728950,347341244,'9',53,51,'17.1',518192,45087950,45606142,61,59,'25',6256038),
 ('2022Q2',8,6,623738504,391823802,'9',54,52,'18.1',546012,56761320,57307332,63,61,'25',3553426),
 ('2022Q3',5,3,671353524,410545854,'9',48,46,'18.1',570969,67713060,68284029,55,53,'26',5757423),
 ('2022Q4',8,6,699032544,420523705,'9',56,54,'18.1',776778,60516960,61293738,66,64,'26',9212164),
 ('2023Q1',5,3,723517800,465425345,'9',49,47,'18.1',269294,47670480,47939774,57,55,'26',5019699),
 ('2023Q2',8,6,732470169,466546217,'9',56,54,'18.1',548255,49046145,49594400,66,64,'26',10041199),
 ('2023Q3',5,3,781278666,475605589,'9',51,49,'18.1',1601087,55981055,57582142,59,57,'26',14448705),
 ('2023Q4',8,6,849482012,518641568,'9',56,54,'18.1',686258,49933420,50619678,66,64,'26',18324288),
 ('2024Q1',5,3,885653461,559276885,'9',47,45,'17.1',1189005,75307751,76496756,55,53,'25',3179733),
 ('2024Q2',8,6,908306700,592083271,'9',53,51,'17.1',1350254,59121173,60471427,62,60,'25',6348161),
 ('2024Q3',5,3,927053345,626290777,'9',47,45,'17.1',1040324,69544005,70584329,54,52,'25',9934207),
 ('2024Q4',8,6,978798549,631724964,'9',53,51,'17.1',763334,71447500,72210834,62,60,'25',13775447),
]


def main():
    existing={}
    for p in (ROOT/'data/processed').glob('*pilot_values_v1.csv'):
        for r in csv.DictReader(p.open(encoding='utf-8-sig',newline='')):
            existing[r['bank'],r['period'],r['variable']]=int(r['value_vnd_mn'])
    rows=[]
    for per,bp,bprint,assets,loans,ln,cp,cprint,cn,cd,ct,ci,ep,eprint,en,expense in SPECS:
        sid=f'TCB_{per}_OFFICIAL_ARCHIVE'
        meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
        tf=ROOT/f'outputs/source_text/{sid}_pages.json'
        pages=json.loads(tf.read_text(encoding='utf-8'))
        text=lambda p:re.sub(r'\s+',' ',pages[p-1]['text'])
        btext=text(bp)
        assert re.search(r'TOTAL ASSETS\s+'+re.escape(f'{assets:,}'),btext),per
        loan_label='Loans and advances to customers' if per=='2020Q4' else 'Loans to customers'
        assert re.search(re.escape(loan_label)+r'\s+'+ln+r'\s+'+re.escape(f'{loans:,}'),btext),per
        etext=text(ep)
        match=re.search(r'Interest expenses for deposits\s+(\(?[\d,]+\)?)',etext)
        assert match and int(match[1].strip('()').replace(',',''))==expense,per
        specs=[('total_assets_mn',f'{assets:,}','TOTAL ASSETS',bp,bprint,'B02 statement'),
               ('gross_loans_mn',f'{loans:,}',loan_label+' before loan-loss provision',bp,bprint,ln),
               ('deposit_expense_annual_mn' if per.endswith('Q4') else 'deposit_expense_ytd_mn',
                match[1],'Interest expenses for deposits',ep,eprint,en)]
        if cp:
            assert cd+ct==ci
            ctext=text(cp)
            ctext=ctext[ctext.index('DEPOSITS AND BORROWINGS'):]
            for label,amount in [('Demand deposits',cd),('Term deposits',ct)]:
                assert re.search(re.escape(label)+r'\s+'+re.escape(f'{amount:,}'),ctext),per
            assert f'{ci:,}' in ctext
            specs.append(('interbank_deposits_mn',f'{ci:,}','Total deposits from other financial institutions and credit institutions; excludes borrowings',cp,cprint,cn))
        for var,value,label,p,printed,note in specs:
            amount=int(value.strip('()').replace(',',''))
            if ('TCB',per,var) in existing:
                assert existing['TCB',per,var]==amount
                continue
            basis='annual_total' if var.endswith('_annual_mn') else 'ytd' if var.endswith('_ytd_mn') else 'quarter_end_stock'
            end={1:'03-31',2:'06-30',3:'09-30',4:'12-31'}[int(per[-1])]
            rows.append(dict(bank='TCB',period=per,variable=var,raw_value=value,raw_unit='VND million',
                raw_source_label=label,report_scope='consolidated',flow_basis=basis,
                expense_scope='unknown' if 'expense' in var else '',source_id=sid,report_title=meta['report_title'],
                report_period_end=f'{per[:4]}-{end}',publication_date=meta['publication_date'],
                publication_date_status='VERIFIED_OFFICIAL_ARCHIVE_TITLE',note=note,printed_page=printed,pdf_page=p,
                source_url=meta['source_url'],source_host_class='official_bank',report_sha256=meta['sha256'],
                source_text_file=tf.relative_to(ROOT).as_posix(),source_text_sha256=hashlib.sha256(tf.read_bytes()).hexdigest(),
                extraction_date_utc=datetime.now(timezone.utc).isoformat(),
                extraction_method='Manually checked exact note/current-column text; label/value guards; CI category reconciliation',
                transformation='none',verification_status='VALUE_VERIFIED_EXPENSE_COUNTERPARTY_SCOPE_UNRESOLVED'))
    target=ROOT/'data/raw/extracts/TCB_controls_expenses_transcription_v1.csv'
    if target.exists():
        old=list(csv.DictReader(target.open(encoding='utf-8-sig',newline='')))
        # Existing observations are skipped on subsequent runs; do not rewrite raw data.
        assert not rows,'Existing immutable extract and unexpected additional values'
        rows=old
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        target.chmod(0o444)
    norm=[dict(r,value_vnd_mn=int(r['raw_value'].strip('()').replace(',','')),
               transformation='remove comma thousands separators; expense parentheses converted to positive magnitude') for r in rows]
    with (ROOT/'data/processed/TCB_controls_expenses_pilot_values_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=norm[0]);w.writeheader();w.writerows(norm)
    scanned=[('total_assets_mn','615,270,328','TOTAL ASSETS',5,3,'B02 statement'),
             ('gross_loans_mn','365,742,636','Loans to customers before loan-loss provision',5,3,'9'),
             ('interbank_deposits_mn','60,349,404','Total deposits from other CIs; excludes borrowings',48,46,'17.1'),
             ('deposit_expense_ytd_mn','1,755,490','Interest expenses for deposits',54,52,'25')]
    meta=json.loads((ROOT/'data/raw/metadata/TCB_2022Q1_OFFICIAL_ARCHIVE.json').read_text(encoding='utf-8'))
    scan=record_images('TCB_2022Q1_OFFICIAL_ARCHIVE',scanned,'TCB_controls_expenses_scanned',
                       meta['publication_date'],'VERIFIED_OFFICIAL_ARCHIVE_TITLE')
    print(json.dumps(dict(text_lines=len(rows),image_lines=len(scan),total=len(rows)+len(scan))))


if __name__=='__main__':main()
