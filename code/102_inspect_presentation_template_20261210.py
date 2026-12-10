"""Preserve and inspect the local Mentoring template for the CASA handoff."""
from pathlib import Path
import hashlib,json,shutil
from pptx import Presentation
from PIL import Image,ImageDraw
import io
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/handoff/20261210_v1'
SOURCE=Path(r'D:/kNowHow/OneDrive - MB11077565_Cong ty Co phan Tu van va Dao tao Knowhow_knowhowvn/01/[CH] Mentoring.pptx')
OUT.mkdir(parents=True,exist_ok=False)
copy=OUT/'Mentoring_template_original.pptx';shutil.copy2(SOURCE,copy)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SOURCE)==sha(copy)
prs=Presentation(copy);records=[];pics=[];seen=set()
def inspect(shapes,owner):
    for s in shapes:
        item=dict(owner=owner,id=s.shape_id,name=s.name,type=int(s.shape_type),box=[round(x/914400,3) for x in [s.left,s.top,s.width,s.height]])
        if s.has_text_frame:
            item['text']=s.text
            item['fonts']=[dict(name=r.font.name,size=r.font.size.pt if r.font.size else None,bold=r.font.bold) for p in s.text_frame.paragraphs for r in p.runs][:4]
        try:
            img=s.image;h=hashlib.sha256(img.blob).hexdigest()
            item.update(image_sha256=h,image_size=img.size)
            if h not in seen:
                seen.add(h);pics.append((owner,s.name,img.blob,h))
        except (AttributeError,ValueError):pass
        records.append(item)
        if s.shape_type==6:inspect(s.shapes,owner+'/'+s.name)
for i,m in enumerate(prs.slide_masters):inspect(m.shapes,f'master{i}')
for i,l in enumerate(prs.slide_layouts):inspect(l.shapes,f'layout{i}:{l.name}')
for i in [0,1,5,6]:inspect(prs.slides[i].shapes,f'slide{i+1}')
(OUT/'template_shapes.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
thumbs=Image.new('RGB',(1200,250*((len(pics)+3)//4)),'#ddd');draw=ImageDraw.Draw(thumbs)
for i,(owner,name,blob,h) in enumerate(pics):
    im=Image.open(io.BytesIO(blob)).convert('RGBA');im.thumbnail((280,205));x=i%4*300+10;y=i//4*250+28
    thumbs.paste(im,(x,y),im);draw.text((x,y-22),f'{i}: {owner} {name[:15]}',fill='black')
    (OUT/f'template_image_{i:02d}.png').write_bytes(blob)
thumbs.save(OUT/'template_images_contact.png')
manifest=dict(source=str(SOURCE),sha256=sha(SOURCE),snapshot=str(copy),slides=len(prs.slides),
              width_inches=prs.slide_width/914400,height_inches=prs.slide_height/914400,original_unchanged=True)
(OUT/'template_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps(manifest,indent=2));print(json.dumps([r for r in records if r['owner'].startswith(('master','layout1:','slide6'))],ensure_ascii=False,indent=2))
