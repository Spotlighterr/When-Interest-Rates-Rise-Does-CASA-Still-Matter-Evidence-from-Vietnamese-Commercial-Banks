"""Create the topic-named delivery folder without altering historical packages."""
from pathlib import Path
from datetime import datetime,timezone
import json,csv,io,hashlib,shutil,zipfile,re
from pptx import Presentation
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
revision=json.loads((OUT/'final_article_revision.json').read_text(encoding='utf-8'))
TITLE=revision['approved_title'];NAME=revision['filename_title']
DEST=Path('C:/Users/Spotlighter/Downloads')/(NAME+' - Vũ Đức Huy')
ARCHIVE=DEST.with_suffix('.zip')
assert not DEST.exists() and not ARCHIVE.exists(), 'Preserve existing deliveries'
article=json.loads((OUT/'article_check.json').read_text())
presentation=json.loads((OUT/'handoff_check_v4.json').read_text())
assert not article['visual_inspection_pending']
assert not presentation['slides_visual_inspection_pending'] and not presentation['guide_visual_inspection_pending']
assert presentation['native_PowerPoint_text_bounds_passed']
DEST.mkdir()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

files={
    NAME+'.pdf':ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v32.pdf',
    NAME+'.docx':ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v32.docx',
    NAME+' - Dữ liệu.xlsx':ROOT/'outputs/submission/Group2_Phase2_Package_20261207_v14/Group2_Phase2_Data.xlsx',
    NAME+' - Thuyết trình.pptx':OUT/'presentation_v4.pptx',
    NAME+' - Thuyết trình.pdf':OUT/'presentation_render_v4/presentation.pdf',
    NAME+' - Học bài.docx':OUT/'study_guide_vi.docx',
    NAME+' - Học bài.pdf':OUT/'study_tex/main.pdf',
    NAME+'.tex':ROOT/revision['latex_source'],
    NAME+' - Bìa.tex':ROOT/revision['cover_source'],
}
changes=[]
for name,source in files.items():
    target=DEST/name;assert len(str(target))<260,(len(str(target)),str(target))
    shutil.copy2(source,target);assert sha(source)==sha(target)
    changes.append(dict(action='COPIED_WITH_NEW_NAME',old_path=str(source),new_path=str(target),sha256=sha(target)))
shutil.copytree((ROOT/revision['latex_source']).parent/'figures',DEST/'figures')

readme=f'''BỘ BÀN GIAO CỦA VŨ ĐỨC HUY

Đề tài: {TITLE}

FILE ĐỂ NỘP VÀ THUYẾT TRÌNH
- {NAME}.pdf: báo cáo in/nộp chuẩn, 36 trang, bìa có khung.
- {NAME}.docx: bản Word chỉnh sửa được; có thể ngắt trang khác LaTeX.
- {NAME} - Dữ liệu.xlsx: dữ liệu, bảng kết quả và truy vết.
- {NAME} - Thuyết trình.pptx: 16 slide cho khoảng 15 phút.
- {NAME} - Thuyết trình.pdf: bản xem slide, không hiện Notes.

FILE ĐỂ HỌC
- {NAME} - Học bài.pdf: 22 trang giải thích tiếng Việt, câu hỏi phản biện và kịch bản tiếng Anh.
- {NAME} - Học bài.docx: cùng nội dung, chỉnh sửa được.

LỜI NHẮC KHI THUYẾT TRÌNH
Mở PowerPoint. Trong Slide Show, bật Use Presenter View để thấy lời nhắc tiếng Anh
ở phía người trình bày. Mỗi slide có Notes riêng; không chèn lời nhắc vào nội dung
chiếu cho người nghe. Khi tập một màn hình, mở khung Notes hoặc Notes Page.
Các mốc thời gian trong Notes cộng thành 900 giây; không tự chuyển slide.

NGUỒN LATEX
File chính là {NAME}.tex; file bìa là {NAME} - Bìa.tex.
Giữ thư mục figures bên cạnh hai file nguồn. Tên file bỏ dấu hỏi vì Windows
không cho dùng ký tự đó; tên đề tài trong nội dung vẫn giữ dấu hỏi.
Để biên dịch, cần Times New Roman và Tectonic hoặc XeLaTeX. Chạy Tectonic với
đường dẫn file chính đặt trong dấu ngoặc kép. PDF đã biên dịch sẵn là bản để nộp.

SỐ TỪ VÀ PHẠM VI ĐẾM
Phần chính, gồm abstract, keywords, tiêu đề/chú thích, bảng chính và khai báo: 7.897 từ.
Nếu cộng thêm bìa: 7.952 từ. Hai số này đều dưới 8.000.
Nếu cộng cả mục lục, tài liệu tham khảo và toàn bộ phụ lục: 9.330 từ.
Không tuyên bố toàn bộ mọi chữ trong file nằm dưới 8.000; bản đếm chi tiết ở gói tái lập.
Không rút hoặc sửa nội dung phân tích khác để đạt giới hạn. Chỉ bìa và phần
đóng góp/AI disclosure thay đổi so với bản LaTeX trước. Disclosure ghi Codex.

DỮ LIỆU VÀ CODE
{NAME} - Tái lập.zip chứa code R, input, kết quả, nguồn kiểm tra và LaTeX hiện hành.
Để chạy lại trên Windows, nên giải nén vào một đường dẫn ngắn như C:\\CASA,
vì một số đường dẫn kỹ thuật vốn đã dài. Tên kỹ thuật bên trong được giữ để
không làm gãy code, tên cột, định danh nguồn hoặc các kiểm tra SHA256.
Những bản nháp có tên cũ được giữ làm bằng chứng lịch sử, không phải bản để nộp.

Mẫu Mentoring gốc không bị sửa. Logo kNowHow đã được bỏ trong bản thuyết trình.
Dữ liệu ngân hàng và kết quả định lượng giữ nguyên. Hai giới hạn về phân rã
cơ cấu/lãi suất và kiểm soát tiền gửi doanh nghiệp vẫn được nêu rõ trong bài.
Chưa gửi email, tải lên LMS hoặc đăng công khai.
'''
(DEST/(NAME+' - Đọc trước.txt')).write_text(readme,encoding='utf-8-sig')

# Rebuild the research ZIP with renamed public-facing files, keeping all frozen
# analysis inputs, code, results, hashes and original source identities intact.
previous=ROOT/'outputs/submission/Group2_Phase2_Package_20261207_v14'
rename={
    'Group2_Phase2.pdf':NAME+'.pdf','Group2_Phase2.docx':NAME+'.docx',
    'Group2_Phase2_Data.xlsx':NAME+' - Dữ liệu.xlsx',
}
payload={}
for p in previous.rglob('*'):
    if not p.is_file():continue
    rel=p.relative_to(previous).as_posix()
    if rel=='MANIFEST_SHA256.csv' or rel.startswith('LaTeX/') or rel in ['logs/article_build.json','logs/article_review.json','READ_ME_FIRST.txt','HUONG_DAN_NOP_BAI.txt'] or rel in rename:continue
    payload[rel]=p
for old,new in rename.items():payload[new]=DEST/new
payload['READ_ME_FIRST.txt']=readme.encode('utf-8')
payload['HUONG_DAN_NOP_BAI.txt']=readme.encode('utf-8')
payload['logs/article_build.json']=ROOT/'outputs/drafts/2026-12-07/article_build_v32.json'
payload['logs/article_review.json']=OUT/'article_check.json'
paper_source=ROOT/revision['latex_source'];paper_dir=paper_source.parent
for p in paper_dir.rglob('*'):
    if p.is_file():payload['LaTeX/'+p.relative_to(paper_dir).as_posix()]=p
for name in ['final_article_revision.json','article_word_count.json','article_check.json','presentation_build_v4.json','presentation_content.json','handoff_check_v4.json','study_build.json','study_content_check.json','study_guide_full_vi.md','template_manifest.json']:
    payload['handoff/'+name]=OUT/name
for p in sorted((OUT/'charts_v4').glob('*')):
    if p.is_file():payload['handoff/charts/'+p.name]=p
for name in ['102_inspect_presentation_template_20261210.py','103_export_presentation_20261210.ps1','104_write_presentation_content_20261210.py','105_build_casa_presentation_20261210.py','106_build_study_guide_20261210.py','107_package_named_handoff_20261210.py','108_update_final_cover_disclosure_20261210.py','109_compile_and_check_final_article_20261210.py']:
    payload['handoff/code/'+name]=ROOT/'code'/name
payload['handoff/qa/verify_casa_handoff_20261210.py']=ROOT/'qa/verify_casa_handoff_20261210.py'
payload['handoff/study_tex/main.tex']=OUT/'study_tex/main.tex'
payload['handoff/presentation_export.json']=OUT/'presentation_render_v4/export_record.json'
payload['handoff/presentation_text_bounds.json']=OUT/'presentation_render_v4/text_overflow_check.json'
payload['handoff/file_renames.json']=json.dumps(changes,ensure_ascii=False,indent=2).encode('utf-8')

manifest=[]
inner=DEST/(NAME+' - Tái lập.zip')
with zipfile.ZipFile(inner,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for rel,source in sorted(payload.items()):
        data=source.read_bytes() if isinstance(source,Path) else source
        z.writestr(rel,data);manifest.append(dict(path=rel,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(manifest)
    z.writestr('MANIFEST_SHA256.csv','\ufeff'+buf.getvalue())
with zipfile.ZipFile(inner) as z:
    assert z.testzip() is None
    for row in manifest:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256'],row['path']
    for sub in ['data','code','results','supplementary']:
        for p in (previous/sub).rglob('*'):
            if p.is_file():assert z.read(p.relative_to(previous).as_posix())==p.read_bytes()
    assert z.read(NAME+'.pdf')==(DEST/(NAME+'.pdf')).read_bytes()
    assert z.read('LaTeX/'+paper_source.name)==paper_source.read_bytes()

# The outer ZIP is convenient for handing over the entire named directory.
with zipfile.ZipFile(ARCHIVE,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(DEST.rglob('*')):
        if p.is_file():z.write(p,p.relative_to(DEST.parent).as_posix())
with zipfile.ZipFile(ARCHIVE) as z:assert z.testzip() is None
prs=Presentation(DEST/(NAME+' - Thuyết trình.pptx'))
assert len(prs.slides)==16 and all(s.notes_slide.notes_text_frame.text for s in prs.slides)
assert len(PdfReader(DEST/(NAME+'.pdf')).pages)==36
assert len(PdfReader(DEST/(NAME+' - Học bài.pdf')).pages)==22
check=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),delivery_directory=str(DEST),outer_zip=str(ARCHIVE),outer_zip_sha256=sha(ARCHIVE),
           public_files=[p.name for p in DEST.iterdir() if p.is_file()],file_rename_count=len(changes),
           main_words=7897,words_with_cover=7952,word_count_scope='Main article including abstract, keywords, main tables and disclosure; cover shown separately; TOC/references/appendices excluded.',
           slides=16,speaker_notes_language='English',study_guide_language='Vietnamese',study_guide_pages=22,
           inner_manifest_files_checked=len(manifest),all_prior_analysis_data_code_and_results_unchanged=True,
           old_submission_preserved=True,template_original_unchanged=True,posted_to_external_service=False)
(OUT/'named_delivery_manifest.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(check,ensure_ascii=False,indent=2))
