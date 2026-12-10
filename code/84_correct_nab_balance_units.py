"""Replace seven mis-scaled secondary cells with independently read PDF amounts."""
from pathlib import Path
import csv,json,hashlib,stat
from transcription import record_images
ROOT=Path(__file__).resolve().parents[1]
def main():
    facts=[('NAB_2020Q3_MIRROR_3ba3f7a2d2c5','2020Q3',[
        ('total_assets_mn','119.474.211','Tong tai san',1,'1',''),
        ('gross_loans_mn','86.016.678','Cho vay khach hang gross',1,'1','VI.1'),
        ('customer_deposits_mn','92.453.219','Tien gui cua khach hang',2,'2','III')]),
      ('NAB_2021Q2_MIRROR_b41d5c106b0a','2021Q2',[
        ('gross_loans_mn','95.890.673','Cho vay khach hang gross',8,'6','8')]),
      ('NAB_2022Q3_MIRROR_159f3a6bc39f','2022Q3',[
        ('total_assets_mn','173.970.650','Tong tai san',1,'1',''),
        ('gross_loans_mn','113.697.149','Cho vay khach hang gross',1,'1','V.3'),
        ('customer_deposits_mn','118.819.067','Tien gui cua khach hang',2,'2','V.9')])]
    rows=[]
    for sid,period,specs in facts:
        rows.extend(record_images(sid,specs,f'NAB_unit_correction_{period}'))
    target=ROOT/'data/processed/NAB_balance_unit_corrections_20261207_v1.csv'
    if not target.exists():
        with target.open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary=dict(corrected_cells=len(rows),cause='Secondary HTML amounts were already in VND million; unconditional VND-to-million conversion divided by1e6 again',action='Use seven newly read consolidated PDF values; preserve earlier frozen inputs, HTML and models',main_provider_outcomes_or_exposure_changed=False,affected_models='Lagged-size/LDR controlled sensitivity only')
    (ROOT/'logs/NAB_balance_unit_corrections_20261207_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
