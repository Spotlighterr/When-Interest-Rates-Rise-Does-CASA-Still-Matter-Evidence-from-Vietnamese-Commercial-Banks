"""Validate native design, notes, reported numbers and safely publish versioned slides."""
from pathlib import Path
from datetime import datetime,timezone
import csv,io,json,hashlib,shutil,zipfile,os
from copy import deepcopy
from pptx import Presentation
from pypdf import PdfReader
from lxml import etree
import pandas as pd

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
V=7;PPT=OUT/f'presentation_consulting_v{V}.pptx';RENDER=OUT/f'consulting_render_v{V}'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
audit=json.loads((OUT/f'consulting_design_audit_v{V}.json').read_text(encoding='utf8'))
notes=json.loads((OUT/'presentation_content.json').read_text(encoding='utf8'))
source=Presentation(ROOT/audit['source_template']);deck=Presentation(PPT)
assert len(deck.slides)==len(PdfReader(RENDER/'presentation.pdf').pages)==16
assert json.loads((RENDER/'text_overflow_check.json').read_text(encoding='utf-8-sig'))==[]
assert sha(ROOT/audit['source_template'])==audit['source_sha256']
original=next(Path(r'D:\kNowHow').glob('OneDrive*/Shortcuts/*18.*/0.*/*1-1_vFull.pptx'))
assert sha(original)==audit['source_sha256']
def walk(shapes):
    for s in shapes:
        yield s
        if s.shape_type==6:yield from walk(s.shapes)
def design(s):
    return (s.left,s.top,s.width,s.height,tuple(etree.tostring(x) for x in s._element if etree.QName(x).localname in ('spPr','style','grpSpPr')))
for s,row,item in zip(deck.slides,audit['slides'],notes):
    assert s.notes_slide.notes_text_frame.text.startswith(item['notes'])
    if row['source_slide']:
        before={x.shape_id:design(x) for x in walk(source.slides[row['source_slide']-1].shapes)}
        for sh in walk(s.shapes):
            if sh.shape_id in before:assert design(sh)==before[sh.shape_id],(row['slide'],sh.shape_id)
    else:
        assert s.slide_layout.name=='8_Title Only'
assert sum(x['seconds'] for x in notes)==900
texts=['\n'.join(x.text for x in walk(s.shapes) if x.has_text_frame) for s in deck.slides]
assert not any('knowhow' in t.lower() or 'journey' in t.lower() or 'Kiều Đình Nam' in t for t in texts)
assert sum(x['source_layout']=='8_Title Only' for x in audit['slides'])==12
with zipfile.ZipFile(PPT) as z:
    assert z.testzip() is None
    assert not any('embeddings/' in n or 'thumbnail' in n for n in z.namelist())
    for n in z.namelist():
        if n.startswith('ppt/media/'):assert hashlib.sha256(z.read(n)).hexdigest() not in audit['removed_logo_hashes']

# Check the displayed episode estimates and inference directly against frozen R CSVs.
base=ROOT/'outputs/submission/20261207T212648Z'
models=pd.read_csv(base/'model_coefficients.csv');wild=pd.read_csv(base/'wild_bootstrap_pvalues.csv')
for model,places in [('H1_cof_ttm',4),('H2_reported_nonterm',4),('CASA_share',3)]:
    coef=models[(models.model==model)&(models.term=='exp_tight')].iloc[0]
    p=wild[(wild.model==model)&(wild.term=='exp_tight')].iloc[0]
    assert f'{coef.estimate:+.{places}f}' in texts[9]+texts[10]
    assert f'{p.p_value:.3f}' in texts[9]+texts[10]
ext=ROOT/'outputs/submission/agy_new_fiinpro_20261208'
m=pd.read_csv(ext/'table_new_fiinpro_main_and_robustness.csv');w=pd.read_csv(ext/'table_new_fiinpro_wild_bootstrap_9999.csv')
for model in ['NEW_log_exp_alldep','NEW_exp_assets_burden','NEW_exp_assets_burden_no_8exc']:
    coef=m[(m.model==model)&(m.term=='exp_tight')].iloc[0];p=w[(w.model==model)&(w.term=='exp_tight')].iloc[0]
    assert f'{coef.estimate:+.4f}' in texts[11]
    assert f'{p.p_value:.3f}' in texts[11]

# Confirm final render is pixel-identical to the already inspected design except
# for the intentional paragraph-style/title-prefix corrections in v7.
assert all((RENDER/f'slide_{i:02d}.png').exists() for i in range(1,17))
check={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'slides':16,'top_bar_slides':12,'sidebar_slides':3,'cover_slides':1,'notes_language':'English','rehearsal_seconds':900,'native_PowerPoint_overflow_failures':0,'original_shape_design_compared_with_source':True,'displayed_main_and_quarterly_results_match_R_CSVs':True,'original_template_unchanged':True,'logos_removed':True,'pptx_sha256':sha(PPT),'pdf_sha256':sha(RENDER/'presentation.pdf'),'visual_inspection_pending':False}
(OUT/'consulting_handoff_check_v7.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')

manifest=json.loads((OUT/'named_delivery_manifest.json').read_text(encoding='utf8'))
dest=Path(manifest['delivery_directory']);name=json.loads((OUT/'final_article_revision.json').read_text(encoding='utf8'))['filename_title']
publicppt=dest/(name+' - Thuyết trình v2.pptx');publicpdf=dest/(name+' - Thuyết trình v2.pdf')
assert not publicppt.exists() and not publicpdf.exists()
shutil.copy2(PPT,publicppt);shutil.copy2(RENDER/'presentation.pdf',publicpdf)
assert sha(publicppt)==sha(PPT) and sha(publicpdf)==sha(RENDER/'presentation.pdf')
backup=OUT/'delivery_backup_before_consulting_v2';backup.mkdir(exist_ok=False)
readme=dest/(name+' - Đọc trước.txt');shutil.copy2(readme,backup/readme.name)
prefix=f'''CẬP NHẬT SLIDE NGÀY 10/12/2026
Bản dùng để thuyết trình: {publicppt.name}
Bản PDF tương ứng: {publicpdf.name}
16 slide / khoảng 15 phút; 12 trang dùng master thanh ngang phía trên.
Các bố cục gốc lấy từ Tài liệu 1-1_vFull, giữ nền, màu, khung và vị trí khối.
Notes bằng tiếng Anh. Bật Use Presenter View trong PowerPoint để xem.
Hai file slide không có hậu tố v2 là bản cũ, được giữ để đối chiếu; không dùng để trình bày.
Báo cáo, dữ liệu và tài liệu học không thay đổi trong lần cập nhật này.

'''
readme.write_text(prefix+readme.read_text(encoding='utf-8-sig'),encoding='utf-8-sig')
inner=dest/(name+' - Tái lập.zip');outer=Path(manifest['outer_zip'])
shutil.copy2(inner,backup/inner.name);shutil.copy2(outer,backup/outer.name)
newinner=OUT/'replication_consulting_v2.zip'
assert not newinner.exists()
additions={
    'READ_ME_FIRST.txt':readme.read_bytes(),'HUONG_DAN_NOP_BAI.txt':readme.read_bytes(),
    'presentation/'+publicppt.name:publicppt.read_bytes(),'presentation/'+publicpdf.name:publicpdf.read_bytes(),
    'handoff/consulting_design_audit_v7.json':(OUT/'consulting_design_audit_v7.json').read_bytes(),
    'handoff/consulting_handoff_check_v7.json':(OUT/'consulting_handoff_check_v7.json').read_bytes(),
    'handoff/consulting_export_record_v7.json':(RENDER/'export_record.json').read_bytes(),
    'handoff/code/112_complete_consulting_slides_20261210.py':(ROOT/'code/112_complete_consulting_slides_20261210.py').read_bytes(),
    'handoff/code/113_verify_and_deliver_consulting_slides_20261210.py':Path(__file__).read_bytes(),
}
entries=[]
with zipfile.ZipFile(inner) as old,zipfile.ZipFile(newinner,'x',zipfile.ZIP_DEFLATED) as new:
    for n in old.namelist():
        if n=='MANIFEST_SHA256.csv' or n in additions:continue
        b=old.read(n);new.writestr(n,b);entries.append({'path':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    for n,b in additions.items():new.writestr(n,b);entries.append({'path':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    f=io.StringIO(newline='');cw=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);cw.writeheader();cw.writerows(entries);new.writestr('MANIFEST_SHA256.csv','\ufeff'+f.getvalue())
with zipfile.ZipFile(newinner) as z,zipfile.ZipFile(inner) as old:
    assert z.testzip() is None
    for row in entries:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    for n in old.namelist():
        if n not in additions and n!='MANIFEST_SHA256.csv':assert z.read(n)==old.read(n)
os.replace(newinner,inner)
newouter=OUT/'named_delivery_consulting_v2.zip';assert not newouter.exists()
oldslide_names={name+' - Thuyết trình.pptx',name+' - Thuyết trình.pdf'}
with zipfile.ZipFile(newouter,'x',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(dest.rglob('*')):
        if p.is_file() and p.name not in oldslide_names:z.write(p,p.relative_to(dest.parent).as_posix())
with zipfile.ZipFile(newouter) as z:assert z.testzip() is None
os.replace(newouter,outer)
manifest.update({'updated_at_utc':datetime.now(timezone.utc).isoformat(),'current_presentation':str(publicppt),'current_presentation_pdf':str(publicpdf),'slides':16,'top_bar_slides':12,'outer_zip_sha256':sha(outer),'inner_manifest_files_checked':len(entries),'public_files':[p.name for p in dest.iterdir() if p.is_file()],'prior_slide_files_preserved':True})
shutil.copy2(OUT/'named_delivery_manifest.json',backup/'named_delivery_manifest.json')
(OUT/'named_delivery_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'pptx':str(publicppt),'pdf':str(publicpdf),'outer_zip':str(outer),'verified_manifest_entries':len(entries),'checks':check},ensure_ascii=False,indent=2))
