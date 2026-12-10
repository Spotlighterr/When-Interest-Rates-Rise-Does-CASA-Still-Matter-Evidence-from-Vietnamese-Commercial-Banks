"""Candidate list from the preserved export guide; no invented final sample."""
from pathlib import Path
from docx import Document
import csv,json,argparse

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',default='data/processed/pilot_bank_quarter_input_v6.csv')
    parser.add_argument('--output',default='data/bank_inventory_v3.csv')
    args=parser.parse_args()
    source='02_ACTIVE_WORK/notes/CASA_FiinPro_Export_Guide_v1.docx'
    document=Document(ROOT/source)
    table=next(t for t in document.tables if t.rows[0].cells[0].text=='Ticker')
    with (ROOT/args.input).open(encoding='utf-8-sig',newline='') as f:
        pilot=list(csv.DictReader(f))
    rows=[]
    for r in table.rows[1:]:
        bank,name=r.cells[0].text,r.cells[1].text
        found=[p for p in pilot if p['bank_code']==bank]
        periods=sorted({f"{p['year']}Q{p['quarter']}" for p in found})
        rows.append(dict(bank_code=bank,bank_name=name,candidate_list_source=source,
          pilot_rows=len(found),pilot_periods=';'.join(periods),
          baseline_2020_quarters=sum(p['year']=='2020' for p in found),
          candidate_status='PILOT_PARTIAL_NOT_FINAL_SAMPLE' if found else 'DEFERRED_UNTIL_PILOT_COMPARABLE',
          final_inclusion_decision='PENDING',
          reason='Comparable cost scope and full model coverage pending; baseline stocks present for pilot banks; no final sample chosen'))
    with (ROOT/args.output).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    assert len(rows)==20
    print(json.dumps(dict(candidates=len(rows),banks_with_partial_pilot=sum(bool(r['pilot_rows']) for r in rows),final_inclusions=0)))


if __name__=='__main__':main()
