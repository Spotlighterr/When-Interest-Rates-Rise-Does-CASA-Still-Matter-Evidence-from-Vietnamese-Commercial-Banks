"""Reconcile inventoried candidates with downloads and immutable transcriptions."""
from pathlib import Path
import csv,json

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    inventories=['data/source_inventory_v5.csv','data/TCB_official_archive_inventory_v1.csv',
                 'data/VPB_official_archive_inventory_v1.csv','data/MBB_later_source_inventory_v1.csv',
                 'data/MBB_panel_source_inventory_v1.csv','data/MBB_panel_source_inventory_v2.csv',
                 'data/MBB_exchange_source_inventory_v1.csv','data/MBB_archive_source_inventory_v1.csv',
                 'data/MBB_reviewed_source_inventory_v1.csv','data/MBB_audited_source_inventory_v1.csv',
                 'data/ACB_official_archive_inventory_v1.csv','data/ACB_gap_source_inventory_v1.csv',
                 'data/HDB_official_archive_inventory_v1.csv','data/EIB_official_archive_inventory_v1.csv',
                 'data/public_21_archive_variants_v1.csv','data/AGRB_official_archive_inventory_v1.csv',
                 'data/public_22_supplemental_sources_v1.csv']
    sources=[row for path in inventories for row in read(ROOT/path)]
    assert len({s['source_id'] for s in sources})==len(sources)
    extracts=[]
    for path in (ROOT/'data/raw/extracts').glob('*transcription_v1.csv'):extracts.extend(read(path))
    for path in (ROOT/'data/raw/feasibility').glob('*.csv'):extracts.extend(read(path))
    last_attempt={}
    for path in sorted((ROOT/'logs').glob('source_acquisition_*.json')):
        for result in json.loads(path.read_text(encoding='utf-8')):last_attempt[result['source_id']]=result
    rows=[]
    for source in sources:
        sid=source['source_id'];values=[r for r in extracts if r['source_id']==sid]
        downloaded=(ROOT/f'data/raw/reports/{sid}.pdf').exists()
        status='PARTIAL_SCOPE_UNRESOLVED' if values else 'REPORT_FOUND_NOTE_PENDING' if downloaded else 'PENDING'
        if not downloaded and last_attempt.get(sid,{}).get('status')=='ACQUISITION_FAILED':status='UNAVAILABLE_AT_LISTED_URL'
        rows.append(dict(source_id=sid,bank=source['bank'],period=source['period'],status=status,
          report_scope_candidate=source.get('report_scope',''),
          downloaded=downloaded,visually_or_text_verified_values=len(values),
          source_host_class=source['source_host_class'],source_url=source['source_url'],
          verified_publication_date='',publication_date_candidate=source['publication_date'],
          expense_scope='unknown' if values else '',last_attempt=last_attempt.get(sid,{}).get('message',''),
          next_action='Resolve publication/expense scope and official mirror equivalence if relevant' if values else 'Inspect report contents/notes' if downloaded else 'Locate actual official report link; failed filename is not evidence that period data do not exist'))
    with (ROOT/'data/source_queue_v5.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps({s:sum(r['status']==s for r in rows) for s in sorted({r['status'] for r in rows})},indent=2))


if __name__=='__main__':main()
