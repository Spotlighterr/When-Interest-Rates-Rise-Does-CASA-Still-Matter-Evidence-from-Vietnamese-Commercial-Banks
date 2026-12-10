"""Extract PDF-native character geometry without OCR or numeric corrections.

Creates separate immutable page caches. Missing/misaligned character indices are
reported, not repaired by guessing. These remain machine extraction candidates.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
import csv
import hashlib
import importlib.util
import json
import re
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('locate',ROOT/'code/54_locate_statement_values.py')
locate=importlib.util.module_from_spec(spec)
spec.loader.exec_module(locate)


def worker(source):
    sid=source['source_id']
    data=json.loads((ROOT/source['text_file']).read_text(encoding='utf-8'))
    selected=[p['pdf_page'] for p in data['pages'] if len(p['text'])>100 and
        (p['pdf_page']<=15 or any(t in locate.fold(p['text']) for t in ('tra lai tien gui','chi phi lai tien gui')))]
    if not selected:
        return dict(source_id=sid,pages_written=0,index_mismatch_pages=[])
    report=ROOT/f'data/raw/reports/{sid}.pdf'
    assert hashlib.sha256(report.read_bytes()).hexdigest()==source['report_sha256']
    pdf=pdfium.PdfDocument(report)
    cache=ROOT/f'outputs/native_page_cache/{sid}'
    cache.mkdir(parents=True,exist_ok=True)
    written=0
    bad=[]
    for num in selected:
        path=cache/f'page_{num:03d}_layout_v1.json'
        if path.exists():
            assert json.loads(path.read_text(encoding='utf-8'))['report_sha256']==source['report_sha256']
            continue
        page=pdf[num-1]
        tp=page.get_textpage()
        text=tp.get_text_range()
        if len(text)!=tp.count_chars():
            bad.append(num)
            tp.close();page.close()
            continue
        width,height=page.get_size()
        lines=[]
        for line in re.finditer(r'[^\r\n]+',text):
            words=[]
            for match in re.finditer(r'\S+',line[0]):
                start=line.start()+match.start()
                boxes=[tp.get_charbox(i) for i in range(start,start+len(match[0]))]
                left=min(b[0] for b in boxes);right=max(b[2] for b in boxes)
                bottom=min(b[1] for b in boxes);top=max(b[3] for b in boxes)
                if right>left and top>bottom:
                    words.append(dict(text=match[0],x=left*2,y=(height-top)*2,width=(right-left)*2,height=(top-bottom)*2))
            if words:
                lines.append(dict(text=line[0],words=words))
        record=dict(source_id=sid,report_sha256=source['report_sha256'],pdf_page=num,
            text=text,lines=lines,image_width=width*2,image_height=height*2,
            engine='PDFium native character geometry; no OCR',language='source PDF text',
            verification_status='NATIVE_MACHINE_TEXT_REQUIRES_REVIEW',
            extraction_date_utc=datetime.now(timezone.utc).isoformat())
        with path.open('x',encoding='utf-8') as f:
            json.dump(record,f,ensure_ascii=False)
        tp.close();page.close();written+=1
    pdf.close()
    return dict(source_id=sid,pages_written=written,index_mismatch_pages=bad)


def main():
    with (ROOT/'data/processed/public_native_source_coverage_v1.csv').open(encoding='utf-8-sig') as f:
        sources=[r for r in csv.DictReader(f) if r['bank']!='AGRB' and int(r['native_text_characters'])>1000]
    results=[]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for r in pool.map(worker,sources):
            results.append(r)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    (ROOT/f'logs/native_geometry_{stamp}.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps(dict(sources=len(results),pages_written=sum(r['pages_written'] for r in results),
        index_mismatch_pages=sum(len(r['index_mismatch_pages']) for r in results)),indent=2))


if __name__=='__main__':
    main()
