"""Prepare source-image strips for remaining balance-sheet cells; no values added."""
from pathlib import Path
from collections import defaultdict
import csv
import json
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
import importlib.util

spec=importlib.util.spec_from_file_location('locate',Path(__file__).resolve().parent/'54_locate_statement_values.py')
locate=importlib.util.module_from_spec(spec);spec.loader.exec_module(locate)

ROOT=Path(__file__).resolve().parents[1]


def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    gap=read(ROOT/'outputs/vendor_intake/20261207T091701546676Z/missing_balance_cells_v1.csv')
    sources={(r['bank'],r['period']):r for r in read(ROOT/'data/processed/public_native_source_coverage_v1.csv')}
    facts=read(ROOT/'outputs/public_gap_collection/20261207T085236610516Z/public_statement_cell_candidates.csv')
    grouped=defaultdict(list)
    for r in gap:grouped[r['bank'],r['period']].append(r['variable'])
    out=ROOT/'outputs/source_review/completion_20261207';(out/'pages').mkdir(parents=True,exist_ok=True)
    cards=[];manifest=[]
    for index,(key,variables) in enumerate(sorted(grouped.items()),1):
        source=sources[key];sid=source['source_id'];rr=[r for r in facts if r['bank']==key[0] and r['period']==key[1]]
        allowances=[r for r in rr if r['variable']=='loan_loss_allowance' and locate.score(r['raw_label'],['du phong rui ro cho vay khach hang'])>=.82]
        assets=[r for r in rr if r['variable']=='total_assets']
        deps=[r for r in rr if r['variable']=='customer_deposits' and locate.score(r['raw_label'],['tien gui cua khach hang'])>=.80]
        loans=[r for r in rr if r['variable']=='loan_balance_requires_gross_net_review' and locate.score(r['raw_label'],['cho vay khach hang'])>=.80]
        a=min(allowances or assets or loans,key=lambda r:int(r['pdf_page'])) if allowances or assets or loans else None
        d=min(deps,key=lambda r:int(r['pdf_page'])) if deps else None
        ap=int(a['pdf_page']) if a else None
        dp=int(d['pdf_page']) if d else ap+1 if ap else None
        card=Image.new('RGB',(1200,850),'white');draw=ImageDraw.Draw(card)
        draw.text((12,8),f'{index:02d} {key[0]} {key[1]} | '+', '.join(v.replace('_mn','') for v in variables),fill='black')
        pdf=pdfium.PdfDocument(ROOT/f'data/raw/reports/{sid}.pdf')
        cursor=38
        page_images={}
        for num in sorted({n for n in (ap,dp) if n and n<=len(pdf)}):
            path=out/'pages'/f'{sid}_p{num}.png'
            if not path.exists():
                page=pdf[num-1];bm=page.render(scale=2);im=bm.to_pil();im.save(path);im.close();bm.close();page.close()
            page_images[num]=Image.open(path).convert('RGB')
        def paste_strip(num,top,bottom,height):
            nonlocal cursor
            if num not in page_images:return
            im=page_images[num];strip=im.crop((0,max(0,top),im.width,min(im.height,bottom)))
            strip.thumbnail((1180,height));card.paste(strip,(10,cursor));cursor+=height+5;strip.close()
        if ap:
            draw.text((12,cursor),f'Assets page PDF {ap}',fill='blue');cursor+=22
            paste_strip(ap,0,350,230)
        if 'gross_loans_mn' in variables and a:
            y=float(a['row_y']);paste_strip(ap,y-155,y+110,190)
        if 'total_assets_mn' in variables:
            aa=[r for r in assets if int(r['pdf_page'])==ap]
            if aa:
                total=max(aa,key=lambda r:locate.score(r['raw_label'],['tong tai san','tong tai san co','tong cong tai san']))
                paste_strip(ap,float(total['row_y'])-40,float(total['row_y'])+50,75)
        if any(v in variables for v in ('interbank_deposits_mn','customer_deposits_mn')) and dp:
            draw.text((12,cursor),f'Liabilities page PDF {dp}',fill='blue');cursor+=22
            if d:paste_strip(dp,float(d['row_y'])-280,float(d['row_y'])+65,240)
            else:paste_strip(dp,0,850,300)
        if not ap:draw.text((30,80),'No reliable locator: inspect full report',fill='red')
        pdf.close()
        for im in page_images.values():im.close()
        cards.append(card);manifest.append(dict(index=index,bank=key[0],period=key[1],source_id=sid,variables=';'.join(variables),asset_page=ap,liability_page=dp))
    for start in range(0,len(cards),4):
        sheet=Image.new('RGB',(2400,1700),'white')
        for offset,card in enumerate(cards[start:start+4]):sheet.paste(card,((offset%2)*1200,(offset//2)*850))
        sheet.save(out/f'review_{start//4+1:02d}.png')
    with (out/'manifest.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(manifest[0]));w.writeheader();w.writerows(manifest)
    print(json.dumps(dict(review_cards=len(cards),sheets=(len(cards)+3)//4,output=str(out.relative_to(ROOT)))))


if __name__=='__main__':main()
