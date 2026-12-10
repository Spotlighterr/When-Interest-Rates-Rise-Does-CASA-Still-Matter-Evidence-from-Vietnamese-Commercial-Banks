"""Transcribe checked current-column deposit tables in official TCB reports.

Searchable-PDF text is checked against the exact note and current-period column.
The scanned Q1 2022 page was additionally reviewed as an image. No OCR-only values.
"""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json,re

ROOT=Path(__file__).resolve().parents[1]
SPECS=[
 ('2021Q1',41,39,'18',[122684357,160271351,4490218,287445926]),
 ('2021Q2',49,46,'18.1',[123663985,155925661,9745085,289334731]),
 ('2021Q3',41,39,'18',[120464122,161366732,34545193,316376047]),
 ('2021Q4',54,52,'18.1',[147861145,155894254,10997126,314752525]),
 ('2022Q1',49,47,'18',[154046058,163168920,11699046,328914024]),
 ('2022Q4',57,55,'19.1',[123079324,225941947,9382514,358403785]),
 ('2023Q1',50,48,'19',[118200380,263233223,5864288,387297891]),
 ('2023Q2',57,55,'19.1',[125420908,248570993,7954618,381946519]),
 ('2023Q3',52,50,'19',[130935907,271464395,6644270,409044572]),
 ('2023Q4',57,55,'19.1',[172755713,273186988,8718078,454660779]),
 ('2024Q1',47,45,'18',[178880256,272687509,6472925,458040690]),
 ('2024Q2',54,52,'18.1',[173434311,301766288,6659640,481860239]),
 ('2024Q3',47,45,'18',[172862051,314110027,7981939,494954017])]


def main():
    rows=[]
    for period,page,printed,note,values in SPECS:
        assert sum(values[:3])==values[3],period
        sid=f'TCB_{period}_OFFICIAL_ARCHIVE';meta=json.loads((ROOT/f'data/raw/metadata/{sid}.json').read_text(encoding='utf-8'))
        assert hashlib.sha256((ROOT/f'data/raw/reports/{sid}.pdf').read_bytes()).hexdigest()==meta['sha256']
        textfile=ROOT/f'outputs/source_text/{sid}_pages.json'
        pages=json.loads(textfile.read_text(encoding='utf-8'));text=pages[page-1]['text']
        scanned=period=='2022Q1'
        if not scanned:
            assert 'CONSOLIDATED FINANCIAL STATEMENTS' in text.upper()
            assert 'DEPOSITS FROM CUSTOMERS' in text.upper()
            relevant=text[text.upper().index('DEPOSITS FROM CUSTOMERS'):]
            relevant=relevant.split('Interest rates per annum')[0]
            label='Demand deposits' if period in ['2021Q1','2021Q3'] else 'Current accounts'
            first=re.search(re.escape(label)+r'\s+([\d,]+)',relevant)
            assert first and int(first[1].replace(',',''))==values[0],period
            for amount in values:assert f'{amount:,}' in relevant, (period,amount)
        image=ROOT/f'outputs/source_pages/{sid}_page_{page}.png' if scanned else None
        if image:assert image.exists()
        q=int(period[-1]);end={1:'03-31',2:'06-30',3:'09-30',4:'12-31'}[q]
        for variable,value,label in zip(['demand_deposits_mn','term_deposits_mn','margin_deposits_mn','customer_deposits_mn'],values,
            ['Demand deposits' if period in ['2021Q1','2021Q3'] else 'Current accounts','Term deposits','Margin deposits','Total deposits from customers']):
            rows.append(dict(bank='TCB',period=period,variable=variable,raw_value=f'{value:,}',raw_unit='VND million',raw_source_label=label,
              report_scope='consolidated',flow_basis='quarter_end_stock',expense_scope='',source_id=sid,
              report_title=meta['report_title'],report_period_end=f'{period[:4]}-{end}',publication_date=meta['publication_date'],
              publication_date_status='VERIFIED_OFFICIAL_ARCHIVE_TITLE',note=note,printed_page=printed,pdf_page=page,
              source_url=meta['source_url'],source_host_class='official_bank',report_sha256=meta['sha256'],
              source_text_file=textfile.relative_to(ROOT).as_posix(),source_text_sha256=hashlib.sha256(textfile.read_bytes()).hexdigest(),
              reviewed_image=image.relative_to(ROOT).as_posix() if image else '',reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest() if image else '',
              extraction_date_utc=datetime.now(timezone.utc).isoformat(),
              extraction_method='Visual page review; OCR not accepted automatically' if scanned else 'Manually checked exact PDF note text and current-period column; exact-value guards and category reconciliation',
              transformation='none',verification_status='SOURCE_VALUES_CURRENT_COLUMN_AND_OFFICIAL_PUBLICATION_CHECKED'))
    target=ROOT/'data/raw/extracts/TCB_quantity_series_transcription_v1.csv'
    if target.exists():
        with target.open(encoding='utf-8-sig',newline='') as f:old=list(csv.DictReader(f))
        keys=['period','variable','raw_value','report_sha256','source_text_sha256','reviewed_image_sha256']
        assert [[r[k] for k in keys] for r in rows]==[[r[k] for k in keys] for r in old];rows=old
    else:
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        target.chmod(0o444)
    norm=[dict(r,value_vnd_mn=int(r['raw_value'].replace(',','')),transformation='remove comma thousands separators') for r in rows]
    with (ROOT/'data/processed/TCB_quantity_series_pilot_values_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=norm[0]);w.writeheader();w.writerows(norm)
    print(json.dumps(dict(new_raw_lines=len(rows),new_bank_quarters=len(SPECS),tcb_quarters_now=20)))


if __name__=='__main__':main()
