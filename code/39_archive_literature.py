"""Archive legitimate public author/publisher copies; preserve version evidence."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,io,json,requests
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
SOURCES=[
 ('DSSW_2026_author_proof','Deposit Franchise Runs','10.1111/jofi.70034',
  'https://pages.stern.nyu.edu/~asavov/alexisavov/Alexi_Savov_files/DSSW.pdf',
  'Author-hosted journal-formatted March 2026 proof; proof pagination differs from final issue'),
 ('DSS_2017_NBER_revision','The Deposits Channel of Monetary Policy','10.1093/qje/qjx019',
  'https://www.nber.org/system/files/working_papers/w22152/w22152.pdf',
  'NBER working-paper revision; do not attribute its table/page numbers to the final QJE article'),
 ('DSS_2021_published_author_copy','Banking on Deposits','10.1111/jofi.13013',
  'https://pages.stern.nyu.edu/~asavov/alexisavov/Alexi_Savov_files/BankingOnDeposits.pdf',
  'Author-hosted published journal-formatted copy; printed journal pages checked separately'),
 ('Le_2023_FTU_publisher','Factors affecting the level of customer deposit','10.38203/jiem.023.1.0061',
  'https://jiem.ftu.edu.vn/index.php/jiem/article/download/299/202/2245',
  'Open-access FTU publisher PDF; CC BY-NC 4.0 per article landing page'),
 ('EHM_2016_NBER_conference','Deposit Competition and Financial Fragility: Evidence from the US Banking Sector','10.1257/aer.20150342',
  'https://conference.nber.org/confer/2016/SI2016/CF/Egan_Hortacsu_Matvos.pdf',
  'Public NBER 2016 conference manuscript; do not attribute its estimates or pagination to the final AER 2017 version'),
]


def main():
    raw=ROOT/'data/raw/literature';raw.mkdir(exist_ok=True)
    out=ROOT/'outputs/literature_text';out.mkdir(exist_ok=True)
    rows=[]
    for sid,title,doi,url,version in SOURCES:
        pdf=raw/f'{sid}.pdf';meta_file=raw/f'{sid}.json'
        if pdf.exists():
            meta=json.loads(meta_file.read_text(encoding='utf-8'));content=pdf.read_bytes()
            assert hashlib.sha256(content).hexdigest()==meta['sha256']
        else:
            response=requests.get(url,timeout=(10,25));response.raise_for_status();content=response.content
            assert content.startswith(b'%PDF-') and len(content)<25*1024*1024
            reader=PdfReader(io.BytesIO(content))
            meta=dict(source_id=sid,title=title,published_article_doi=doi,source_url=url,
                      resolved_url=response.url,version=version,sha256=hashlib.sha256(content).hexdigest(),
                      fetched_at_utc=datetime.now(timezone.utc).isoformat(),pdf_pages=len(reader.pages))
            pdf.write_bytes(content);pdf.chmod(0o444)
            meta_file.write_text(json.dumps(meta,indent=2),encoding='utf-8');meta_file.chmod(0o444)
        reader=PdfReader(io.BytesIO(content))
        pages=[dict(pdf_page=i,text=p.extract_text() or '') for i,p in enumerate(reader.pages,1)]
        (out/f'{sid}_pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2),encoding='utf-8')
        rows.append(dict(meta,local_pdf=pdf.relative_to(ROOT).as_posix(),
                         text_characters=sum(len(p['text']) for p in pages)))
        print(json.dumps(dict(source_id=sid,pages=len(pages),sha256=meta['sha256'])),flush=True)
    with (ROOT/'docs/literature_source_manifest_v2.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


if __name__=='__main__':main()
