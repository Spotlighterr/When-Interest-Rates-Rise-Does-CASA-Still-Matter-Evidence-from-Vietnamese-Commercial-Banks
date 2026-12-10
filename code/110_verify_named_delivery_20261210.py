"""Verify that the renamed LaTeX source still builds from the delivered folder."""
from pathlib import Path
from datetime import datetime,timezone
import json,subprocess,hashlib,zipfile,shutil,re
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
m=json.loads((OUT/'named_delivery_manifest.json').read_text(encoding='utf-8'))
folder=Path(m['delivery_directory']);revision=json.loads((OUT/'final_article_revision.json').read_text(encoding='utf-8'));name=revision['filename_title']
target=OUT/'renamed_source_compile_check';target.mkdir(exist_ok=False)
cmd=[str(ROOT/'outputs/tools/tectonic_0.17.0/tectonic.exe'),'--outdir',str(target),'--keep-logs',name+'.tex']
r=subprocess.run(cmd,cwd=folder,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
(target/'execution_stdout.log').write_text(r.stdout,encoding='utf-8');(target/'execution_stderr.log').write_text(r.stderr,encoding='utf-8')
assert r.returncode==0,r.stderr[-1500:]
compiled=PdfReader(target/(name+'.pdf'));delivered=PdfReader(folder/(name+'.pdf'))
assert len(compiled.pages)==len(delivered.pages)==36
assert [p.extract_text() for p in compiled.pages]==[p.extract_text() for p in delivered.pages]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(Path(m['outer_zip']))==m['outer_zip_sha256']
with zipfile.ZipFile(m['outer_zip']) as z:
    for p in folder.rglob('*'):
        if p.is_file():assert z.read(p.relative_to(folder.parent).as_posix())==p.read_bytes()
assert all(p.name.startswith(name) for p in folder.iterdir() if p.is_file())
check=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),renamed_source_compile_return_code=0,
           compiled_from_actual_delivery_folder=True,renamed_cover_and_figure_paths_resolve=True,
           recompiled_PDF_text_identical=True,outer_archive_bytes_match_all_delivered_files=True,
           all_public_filenames_start_with_topic=True,max_public_file_path_length=max(len(str(p)) for p in folder.iterdir() if p.is_file()),
           command=cmd,delivery_directory=str(folder))
(OUT/'final_named_delivery_check.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')

# Preserve historical README sections, but make the current delivery unambiguous.
for filename in ['README.md','README_VI.md']:
    p=ROOT/filename;backup=ROOT/'code/_archive/20261210'/('before_named_handoff_'+filename)
    assert not backup.exists();shutil.copy2(p,backup)
    text=p.read_text(encoding='utf-8')
    if filename=='README.md':
        start=text.index('## Current submission');end=text.index('## Version 6 execution evidence')
        header=f'''## Current delivery - 10 December 2026

The complete named folder is `{folder}`.
The complete ZIP is `{m['outer_zip']}`.
Every public-facing file starts with the research topic. Windows filenames replace
the question mark with a dash; the approved title inside the report is unchanged.

Report source snapshot: `outputs/drafts/2026-12-07/Group2_Phase2_v32.docx` and `.pdf`.
The native LaTeX print PDF has 36 pages, an outlined cover and Individual submission
without a group number on the cover. The author contribution and 50-word Codex
note are revised; every other rendered page is pixel-identical to v31.
Line spacing is 1.5, paragraph skip 0pt and first-line indent 1.27cm, as in Fin-1.

Word count: 7,897 for the main article including abstract, keywords, main tables
and disclosure; 7,952 including the cover. TOC, references and appendices are
excluded from those limits. The full DOCX including all of them has 9,330 tokens.
Detailed count: `outputs/handoff/20261210_v1/article_word_count.json`.

The handoff includes a 16-slide, 15-minute English presentation with English
speaker notes on every slide, plus a 22-page Vietnamese study guide and the
English scripts. The Mentoring template was copied; all logo images were removed
from the derivative, and the original file is unchanged. PowerPoint 16 opened and
exported the deck; native text-bound checks found no overflows.

The data workbook and all previous R data/code/results remain unchanged in the
renamed replication archive. Both renamed LaTeX source files and their figures
resolve and compile from the actual delivery folder. The design limitations remain
disclosed. Nothing has been uploaded or emailed.

Checks and paths: `outputs/handoff/20261210_v1/named_delivery_manifest.json` and
`outputs/handoff/20261210_v1/final_named_delivery_check.json`.

'''
    else:
        start=text.index('## Bộ nộp bài hiện hành');end=text.index('## Bản v6')
        header=f'''## Bộ bàn giao hiện hành - 10/12/2026

Thư mục đầy đủ: `{folder}`.
ZIP toàn bộ: `{m['outer_zip']}`.
Các file bàn giao đều mang tên đề tài. Dấu hỏi trong tên file được thay bằng dấu
gạch ngang theo giới hạn Windows; tên đề tài bên trong bài giữ nguyên.

Báo cáo v32 có 36 trang, bìa có khung, chỉ ghi Individual submission thay số nhóm.
Phần đóng góp và khai báo Codex 50 từ được cập nhật. Ngoài bìa và trang khai báo,
các trang còn lại giống v31 cả nội dung và ảnh render. Giãn dòng 1,5, khoảng cách
đoạn 0pt, thụt đầu dòng 1,27cm theo mẫu Fin-1.

Đếm phần chính, gồm abstract, keywords, bảng và khai báo: 7.897 từ; tính thêm bìa
là 7.952. Không tính mục lục, tham khảo và phụ lục. Nếu cộng cả các phần này,
toàn bộ DOCX là 9.330 token theo cách đếm tách khoảng trắng; không tuyên bố toàn
bộ mọi chữ trong file dưới 8.000. Chi tiết: `outputs/handoff/20261210_v1/article_word_count.json`.

Bộ có 16 slide/15 phút, nội dung và Notes tiếng Anh; tài liệu học tiếng Việt 22
trang kèm kịch bản nói. Đã bỏ logo kNowHow trên bản sao và giữ nguyên mẫu gốc.
PowerPoint 16 đã mở, render và xuất PDF; kiểm tra khung chữ không có tràn.

Dữ liệu, code R và kết quả giữ nguyên trong ZIP tái lập. Nguồn LaTeX đã đổi tên
và được biên dịch thử ngay từ thư mục bàn giao; mọi tham chiếu bìa/hình hợp lệ.
Chưa gửi email, nộp LMS hoặc đăng công khai. Hai giới hạn về phân rã và tiền gửi
doanh nghiệp vẫn được công khai trong bài.

Đường dẫn và kiểm tra cuối: `outputs/handoff/20261210_v1/named_delivery_manifest.json`
và `outputs/handoff/20261210_v1/final_named_delivery_check.json`.

'''
    p.write_text(text[:start]+header+text[end:],encoding='utf-8')
print(json.dumps(check,ensure_ascii=False,indent=2))
