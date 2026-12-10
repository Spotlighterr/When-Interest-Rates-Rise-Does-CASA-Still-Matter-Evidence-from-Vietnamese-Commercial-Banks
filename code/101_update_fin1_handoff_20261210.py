"""Publish local handoff pointers for the checked Fin-1-style derivative."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
for name in ['README.md','README_VI.md']:
    p=ROOT/name;backup=ROOT/'code/_archive/20261210'/('before_fin1_layout_'+name)
    assert not backup.exists();shutil.copy2(p,backup)
    text=p.read_text(encoding='utf-8')
    if name=='README.md':
        start=text.index('## Current submission');end=text.index('## Version 6 execution evidence')
        new='''## Current submission - 10 December 2026

Use `outputs/submission/Group2_Phase2_Package_20261207_v14.zip` (article v31).
The print PDF is compiled directly from LaTeX and has 36 physical pages including
the unnumbered cover and the contents page. It follows the user's Fin-1 project:
https://github.com/Spotlighterr/Fin-1-project at commit
`74d3e3c38424a1b331233aa1feb0bf534e498111`.

A4; Times New Roman 12pt; one-and-a-half spacing; first-line indent 1.27cm;
left/right margins 3.5cm/2cm; top/bottom 2.5cm with includeheadfoot.
The FTU logo, cover hierarchy, headings, centered footers and contents follow
the reference. Bold headings follow this latest instruction. Course, instructor,
research title, group and date remain CASA-specific.

The editable Word companion uses the same body font and page-margin settings;
Word and LaTeX paginate differently. Use the native PDF as the print version.
The package contains the buildable `LaTeX/` sources and compilation/check records.
Source article: `outputs/drafts/2026-12-07/Group2_Phase2_v31.docx` and `.pdf`.
Layout checks: `outputs/latex/2026-12-10_fin1_v7/final_layout_check.json`.
All 166 source-content records, eight numerical tables, and four unchanged plot
image files were checked. All 36 PDF pages were visually inspected; no overfull
boxes or missing content. The author contribution and ChatGPT note remain as supplied.

Data, estimation code and numerical outputs are unchanged from the replicated v6.
See `outputs/submission/editorial_delivery_check_20261209_v14.json`.
Three pre-event p-values remain supported by the root evidence README/CSV and logs.
Claude review bundle: `outputs/submission/Claude_Review_20261209_v8.zip`.
The composition/repricing and corporate-deposit-control limits remain disclosed.
Nothing has been uploaded to an LMS or emailed.

'''
    else:
        start=text.index('## Bộ nộp bài hiện hành');end=text.index('## Bản v6')
        new='''## Bộ nộp bài hiện hành - 10/12/2026

Dùng `outputs/submission/Group2_Phase2_Package_20261207_v14.zip`, bài v31.
PDF nộp được biên dịch trực tiếp từ LaTeX, có 36 trang kể cả bìa và mục lục.
Mẫu trình bày lấy từ https://github.com/Spotlighterr/Fin-1-project,
commit `74d3e3c38424a1b331233aa1feb0bf534e498111`.

A4, Times New Roman 12, giãn dòng 1,5; thụt đầu dòng 1,27cm; lề trái 3,5cm,
phải 2cm, trên/dưới 2,5cm với includeheadfoot. Logo, bố cục bìa, kiểu tiêu đề,
số trang giữa chân trang và mục lục theo mẫu. Tiêu đề dùng đậm theo chỉ đạo mới.
Thông tin đề tài, môn TCHE442, giảng viên, nhóm và ngày tháng theo bài CASA.

Word là bản chỉnh sửa được với cùng thông số phông và lề; ngắt trang có thể khác
LaTeX. Dùng PDF làm bản in/nộp. Gói có thư mục `LaTeX/` để biên dịch lại.
Nguồn Word/PDF: `outputs/drafts/2026-12-07/Group2_Phase2_v31.docx` và `.pdf`.
Đã soát trực quan 36 trang; 166 bản ghi nội dung đủ, 8 bảng số liệu không đổi,
4 hình giữ nguyên từng byte; không có lỗi tràn hộp LaTeX. Phần đóng góp và
khai báo ChatGPT giữ đúng nội dung tác giả vừa cung cấp.

Dữ liệu, code định lượng và kết quả giữ nguyên so với v6 đã chạy kiểm chứng.
Xem `outputs/submission/editorial_delivery_check_20261209_v14.json` và
`outputs/latex/2026-12-10_fin1_v7/final_layout_check.json`.
Bộ gửi Claude: `outputs/submission/Claude_Review_20261209_v8.zip`.
Giới hạn về phân rã và tiền gửi doanh nghiệp vẫn nêu rõ. Chưa nộp LMS/email.

'''
    p.write_text(text[:start]+new+text[end:],encoding='utf-8')
print('Current handoff points to package v14 and the native LaTeX article v31.')
