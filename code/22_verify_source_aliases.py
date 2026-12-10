"""Supplement immutable extracts with exact-file or reviewed-page equivalence.

A rendered-page match proves equivalence only of the specific checked page,
never the whole report. Dates retain issuer-versus-mirror meaning.
"""
from pathlib import Path
import csv,json,hashlib
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def page_digest(sid,page):
    doc=pdfium.PdfDocument(ROOT/f'data/raw/reports/{sid}.pdf');p=doc[page-1];bm=p.render(scale=1)
    original=bm.to_pil();rgb=original.convert('RGB');digest=hashlib.sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest()
    rgb.close();original.close();bm.close();p.close();doc.close();return digest


def main():
    metadata={p.stem:json.loads(p.read_text(encoding='utf-8')) for p in (ROOT/'data/raw/metadata').glob('*.json')}
    official=[m for m in metadata.values() if m.get('source_host_class')=='official_bank' and m.get('publication_date')]
    rows=[]
    for file in sorted((ROOT/'data/raw/extracts').glob('*transcription_v1.csv')):
        for r in read(file):
            sid=r['source_id'];meta=metadata[sid]
            match=next((m for m in official if m['sha256']==meta['sha256'] and m['bank']==r['bank'] and m['period']==r['period']),None)
            kind='EXACT_PDF_BYTES' if match else ''
            pixel=''
            if not match and sid=='VPB_2020Q1_YEARPATH_MIRROR':
                candidate=metadata['VPB_2020Q1_OFFICIAL_QUARTER'];page=int(r['pdf_page'])
                first=page_digest(sid,page);second=page_digest(candidate['source_id'],page)
                if first==second:match=candidate;kind='EXACT_REVIEWED_PAGE_RENDER_ONLY';pixel=first
            rows.append(dict(bank=r['bank'],period=r['period'],variable=r['variable'],raw_source_id=sid,
              raw_report_sha256=meta['sha256'],official_source_id=match['source_id'] if match else '',
              official_source_url=match['source_url'] if match else '',
              equivalence=kind or 'NO_EXACT_EQUIVALENCE_ESTABLISHED',
              pdf_page=r['pdf_page'],page_render_sha256=pixel,
              issuer_publication_date=match['publication_date'] if match else '',
              issuer_date_evidence=match.get('publication_date_evidence','') if match else '',
              original_transcription_publication_date=r['publication_date'],
              original_publication_date_status=r['publication_date_status']))
    with (ROOT/'data/processed/source_alias_publication_register_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print(json.dumps(dict(extracted_lines=len(rows),exact_pdf_equivalence_lines=sum(r['equivalence']=='EXACT_PDF_BYTES' for r in rows),
       exact_page_only_equivalence_lines=sum(r['equivalence']=='EXACT_REVIEWED_PAGE_RENDER_ONLY' for r in rows),
       unresolved_issuer_dates=sum(not r['issuer_publication_date'] for r in rows))))


if __name__=='__main__':main()
