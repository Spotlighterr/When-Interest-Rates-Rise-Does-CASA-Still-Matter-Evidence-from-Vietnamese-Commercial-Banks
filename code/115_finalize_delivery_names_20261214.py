"""Archive superseded slides and synchronize current handoff instructions and ZIPs."""
from pathlib import Path
from datetime import datetime, timezone
import json,hashlib,shutil,zipfile,csv,io,os
from docx import Document
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/handoff/20261214_cleanup_v1';OUT.mkdir(exist_ok=False)
OLD=ROOT/'outputs/handoff/20261210_v1/named_delivery_manifest.json'
manifest=json.loads(OLD.read_text(encoding='utf8'));DEST=Path(manifest['delivery_directory']).resolve()
NAME='When Interest Rates Rise, Does CASA Still Matter - Evidence from Vietnamese Commercial Banks'
assert DEST.name==NAME+' - Vũ Đức Huy'
sha=lambda b:hashlib.sha256(b).hexdigest()
before={p.relative_to(DEST).as_posix():sha(p.read_bytes()) for p in DEST.rglob('*') if p.is_file()}
BACK=OUT/'backups';BACK.mkdir()
readme=DEST/(NAME+' - Đọc trước.txt');inner=DEST/(NAME+' - Tái lập.zip');outer=Path(manifest['outer_zip'])
for p,n in [(readme,'readme_before.txt'),(inner,'replication_before.zip'),(outer,'delivery_before.zip'),(OLD,'manifest_before.json')]:shutil.copy2(p,BACK/n)
archived=[]
for ext in ['pptx','pdf']:
    p=(DEST/(NAME+' - Thuyết trình.'+ext)).resolve()
    assert p.parent==DEST and p.is_file()
    target=(BACK/('superseded_slides.'+ext)).resolve();assert target.parent==BACK.resolve() and not target.exists()
    p.rename(target);assert sha(target.read_bytes())==before[p.name]
    archived.append(p.name)

text=f'''BỘ BÀN GIAO CỦA VŨ ĐỨC HUY
Kiểm tra tên file và đồng bộ hướng dẫn: 14/12/2026.

Đề tài: When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks

FILE BÁO CÁO VÀ THUYẾT TRÌNH
- {NAME}.pdf: bản báo cáo để in/nộp, 36 trang, bìa có khung.
- {NAME}.docx: bản Word chỉnh sửa được; có thể ngắt trang khác PDF LaTeX.
- {NAME} - Dữ liệu.xlsx: 19 sheet dữ liệu, kết quả và truy vết; panel chính 320 quan sát.
- {NAME} - Thuyết trình v2.pptx: bản slide hiện hành, 16 slide cho khoảng 15 phút.
- {NAME} - Thuyết trình v2.pdf: bản xem slide, không hiện Notes.

FILE ĐỂ HỌC
- {NAME} - Học bài.pdf: 22 trang giải thích tiếng Việt, câu hỏi phản biện và kịch bản tiếng Anh.
- {NAME} - Học bài.docx: cùng nội dung, chỉnh sửa được.

LỜI NHẮC THUYẾT TRÌNH VÀ THIẾT KẾ
Bật Slide Show > Use Presenter View trong PowerPoint để xem lời nhắc tiếng Anh.
Mỗi slide có Notes riêng. Các mốc thời gian cộng thành 900 giây; không tự chuyển slide.
12 trang dùng master thanh ngang phía trên. Bố cục lấy từ Tài liệu 1-1_vFull;
tham khảo cách trình bày phân tích trong bài Vua Nệm. Logo kNowHow đã được bỏ.
Các mẫu nội bộ gốc không bị sửa và không nằm trong bộ nộp.
Các slide phiên bản cũ được lưu ngoài thư mục bàn giao; ở đây chỉ giữ slide v2.

NGUỒN LATEX
- {NAME}.tex: file chính.
- {NAME} - Bìa.tex: nguồn bìa.
Giữ thư mục figures bên cạnh hai file nguồn. Các hình và logo FTU là đầu vào cần thiết.
Biên dịch với Times New Roman và Tectonic hoặc XeLaTeX; PDF đã được biên dịch sẵn.
Tên file bỏ dấu hỏi theo giới hạn Windows; tên đề tài trong nội dung vẫn giữ dấu hỏi.

SỐ TỪ VÀ DISCLOSURE
Phần chính gồm abstract, keywords, tiêu đề/chú thích, bảng chính và khai báo: 7.897 từ.
Tính thêm bìa: 7.952 từ. Không tính mục lục, tài liệu tham khảo và phụ lục trong giới hạn này.
Toàn bộ DOCX nếu cộng các phần đó: 9.330 từ theo cách đếm tách khoảng trắng.
Disclosure dùng tên Codex; giữ nguyên nội dung đã chốt, khớp Word/PDF/LaTeX.

DỮ LIỆU VÀ CODE
{NAME} - Tái lập.zip chứa input, code R, log thực thi, kết quả và LaTeX hiện hành.
Nên giải nén vào đường dẫn ngắn như C:\\CASA. Giữ các tên kỹ thuật bên trong
để không làm gãy code, tên cột, định danh nguồn và kiểm tra SHA256.
Chạy lại toàn bộ cần R, thư viện và đầu vào hợp lệ; không tuyên bố đã chạy bằng Stata.
Dữ liệu ngân hàng, kết quả, nội dung báo cáo và thiết kế slide giữ nguyên trong lần dọn này.
Giới hạn về phân rã cơ cấu/lãi suất và kiểm soát tiền gửi doanh nghiệp vẫn được nêu trong bài.

BẢN GIT VÀ PHẠM VI CHIA SẺ
Báo cáo, slide v2, tài liệu học, code và kết quả tổng hợp đã được push lên nhánh main:
https://github.com/Spotlighterr/When-Interest-Rates-Rise-Does-CASA-Still-Matter-Evidence-from-Vietnamese-Commercial-Banks
Bản Git không có Excel dữ liệu FiinPro, panel vendor từng ngân hàng/quý, ZIP tái lập riêng
hoặc mẫu nội bộ gốc. Các file đó được giữ ở máy theo phạm vi truy cập dữ liệu.
Việc push Git không đồng nghĩa với nộp bài lên LMS hoặc gửi email cho giảng viên.
'''
readme.write_text(text,encoding='utf-8-sig')
doc=Document(DEST/(NAME+'.docx'))
ai=next(p.text for p in doc.paragraphs if p.text.startswith('AI-use disclosure:'))
latex=(DEST/(NAME+'.tex')).read_text(encoding='utf8')
assert ai in latex
assert 'Codex assisted with reference verification' in ai and all(x not in ai for x in ['ChatGPT','Claude','Antigravity'])
assert len(PdfReader(DEST/(NAME+'.pdf')).pages)==36
check={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'archived_superseded_slides':archived,'public_root_file_count':11,'current_slide_suffix':'Thuyết trình v2','disclosure_unchanged':True,'disclosure_text':ai,'report_data_guide_and_current_slide_hashes_unchanged':True,'technical_internal_filenames_preserved':True,'local_readme_updated':True}
checkpath=OUT/'delivery_cleanup_check_20261214.json';checkpath.write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
newinner=OUT/'replication_updated.zip';entries=[]
additions={'READ_ME_FIRST.txt':readme.read_bytes(),'HUONG_DAN_NOP_BAI.txt':readme.read_bytes(),'handoff/delivery_cleanup_check_20261214.json':checkpath.read_bytes()}
with zipfile.ZipFile(inner) as old,zipfile.ZipFile(newinner,'x',zipfile.ZIP_DEFLATED) as new:
    for n in old.namelist():
        if n=='MANIFEST_SHA256.csv' or n in additions:continue
        b=old.read(n);new.writestr(n,b);entries.append({'path':n,'bytes':len(b),'sha256':sha(b)})
    for n,b in additions.items():new.writestr(n,b);entries.append({'path':n,'bytes':len(b),'sha256':sha(b)})
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=['path','bytes','sha256'],lineterminator='\n');w.writeheader();w.writerows(entries);new.writestr('MANIFEST_SHA256.csv','\ufeff'+f.getvalue())
with zipfile.ZipFile(newinner) as z,zipfile.ZipFile(inner) as old:
    assert z.testzip() is None
    for row in entries:assert sha(z.read(row['path']))==row['sha256']
    for n in old.namelist():
        if n not in additions and n!='MANIFEST_SHA256.csv':assert z.read(n)==old.read(n)
os.replace(newinner,inner)
newouter=OUT/'delivery_updated.zip'
with zipfile.ZipFile(newouter,'x',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(DEST.rglob('*')):
        if p.is_file():z.write(p,p.relative_to(DEST.parent).as_posix())
with zipfile.ZipFile(newouter) as z:
    assert z.testzip() is None
    assert len(z.namelist())==16
    for n in z.namelist():assert z.read(n)==(DEST/Path(*Path(n).parts[1:])).read_bytes()
os.replace(newouter,outer)
for p in DEST.rglob('*'):
    if p.is_file() and p not in [readme,inner]:assert sha(p.read_bytes())==before[p.relative_to(DEST).as_posix()]
assert len(list(DEST.glob('*.*')))==11
assert all(not (DEST/n).exists() for n in archived)
manifest.update({'updated_at_utc':datetime.now(timezone.utc).isoformat(),'outer_zip_sha256':sha(outer.read_bytes()),'public_files':[p.name for p in sorted(DEST.iterdir()) if p.is_file()],'inner_manifest_files_checked':len(entries),'superseded_slides_archived_outside_delivery':True,'prior_slide_files_preserved':True,'posted_to_external_service':True,'git_published_branch':'main','cleanup_check':str(checkpath.relative_to(ROOT))})
OLD.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'delivery':str(DEST),'root_files':11,'archived':archived,'inner_manifest_verified':len(entries),'outer_archive_sha256':manifest['outer_zip_sha256'],'content_changes':'Readme and package metadata only; report/disclosure/data/current slides unchanged.'},ensure_ascii=False,indent=2))
