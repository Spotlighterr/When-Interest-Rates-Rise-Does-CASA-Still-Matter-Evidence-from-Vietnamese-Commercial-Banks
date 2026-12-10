"""Point the working handoff to the preserved final-review artifacts."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1]
archive=ROOT/'code/_archive/20261210'
for name in ['README.md','README_VI.md']:
    src=ROOT/name;backup=archive/name
    assert not backup.exists()
    shutil.copy2(src,backup)
    text=src.read_text(encoding='utf-8-sig')
    for old,new in [('Group2_Phase2_Package_20261207_v10','Group2_Phase2_Package_20261207_v11'),('editorial_delivery_check_20261209_v10','editorial_delivery_check_20261209_v11'),('Claude_Review_20261209_v4','Claude_Review_20261209_v5'),('Group2_Phase2_v27.docx','Group2_Phase2_v28.docx'),('article v27','article v28'),('bài v27','bài v28')]:
        text=text.replace(old,new)
    if name=='README.md':
        text=text.replace('Current submission - 9 December 2026','Current submission - 10 December 2026')
        note=('Final review: the three exact conventional bank-clustered p-values were\n'
              'checked in actual R against the saved covariance and two-sided t(19).\n'
              'READ_ME_PVALUES.txt and VERIFY_THREE_PVALUES.csv are at each new bundle root;\n'
              'Inference_Evidence/ contains stdout/stderr, settings, hashes and URL checks.\n'
              'The Figure 4 interpretation is a separate Appendix C paragraph.\n'
              'See docs/claude_v4_final_response_20261210.md and the separate AGY audit.\n\n')
        at=text.index('## Version 6 execution evidence')
    else:
        text=text.replace('hiện hành - 09/12/2026','hiện hành - 10/12/2026')
        note=('Đã xác minh ba p-value bằng R thực tế và t(19), có CSV, log và thiết lập sai số cụm.\n'
              'Mở READ_ME_PVALUES.txt ở đầu gói mới để đối chiếu. Phần diễn giải Hình 4 đã\n'
              'chuyển thành đoạn riêng trong Phụ lục C. Xem docs/claude_v4_final_response_20261210.md.\n\n')
        at=text.index('## Bản v6')
    text=text[:at]+note+text[at:]
    src.write_text(text,encoding='utf-8')
print('Updated README pointers; originals preserved in code/_archive/20261210/.')
