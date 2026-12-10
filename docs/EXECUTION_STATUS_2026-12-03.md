> CURRENT STATUS: see [PILOT_PROGRESS_2026-12-03_v3.md](PILOT_PROGRESS_2026-12-03_v3.md). Notes below are historical. Current: 722 raw values, 105 PDFs, 80 bank-quarters / 4 banks, 64 main-window quantity/control rows, 17 Q4 derivations, draft v5 and review workbook v2. No genuine-data inference. Researcher confirms instructor accepted individual Group 2 submission.

# Cập nhật mới nhất — nguồn công khai, 03/12/2026

Đã có 60 ngân hàng–quý (TCB, VPB, MB, mỗi ngân hàng đủ 20 quý 2020–2024),
375 giá trị có dòng audit, 83 PDF lưu nguyên bản. Pilot này chưa phải mẫu 15–20
ngân hàng. Mỗi ngân hàng đã đủ bốn quý baseline 2020 và Q2/Q3 2022.

Bộ chạy R thực tế đã qua: restore package, manifest gốc 72 file, dựng panel,
kiểm tra hash/lineage, kiểm soát điều kiện mô hình, và xuất biểu đồ mô tả. Cả 11
nhánh suy luận vẫn bỏ qua trên dữ liệu thật vì chưa đủ ngân hàng/controls và scope
chi phí. Không có kết quả hồi quy thật để diễn giải. Log mới:
`outputs/R_analysis/20261202T192318Z/` (UTC).

Bản Word v3 đã cập nhật bảng 60 quan sát và ba biểu đồ; 2.232 từ, chưa đủ bài
6.000–8.000 từ, chưa hoàn thiện Results/Discussion, chưa duyệt phân trang Word.
Hướng thu thập hiện tại là báo cáo công khai; không chờ FiinPro.

Chi tiết nguồn, phạm vi kiểm tra và các việc còn lại:
`docs/PUBLIC_SOURCE_ACQUISITION_2026-12-03.md`.

---

## Bản ghi trước đợt mở rộng nguồn công khai — số lượng bên dưới là lịch sử

# Trạng thái CASA Phase 2 — 03/12/2026

Tài liệu này cập nhật trạng thái cũ ngày 02/12; không thay đổi đề tài được duyệt.
Tên đề tài: **When Interest Rates Rise, Does CASA Still Matter? Evidence from
Vietnamese Commercial Banks**. Mốc giờ trong log là UTC; ngày địa phương là UTC+7.

## Đã hoàn thành và kiểm chứng

- Truy cập trực tiếp workspace v3 AUDITED; manifest gốc 72 file qua kiểm tra, không
  sửa bộ bàn giao gốc. Git giữ các mốc trước thay đổi lớn.
- R 4.6.2 và RStudio đã có; thư viện dự án và 54 package được chốt trong renv.lock.
  Chạy thật Rscript; chưa xác minh thao tác GUI trong RStudio.
- Lưu 6 PDF và metadata/hash: bốn bản từ host TCB/VPB, hai bản BCTC của ngân hàng
  lưu tại CafeF (MB Q3/2022, VPB Q4/2024). Hai bản sao chưa đối chiếu byte với host
  ngân hàng. Đây là hạn chế provenance, không tự đánh dấu VERIFIED.
- 49 giá trị gốc có dòng audit; 6 ngân hàng–quý thuộc 3 ngân hàng trong
  `data/processed/pilot_bank_quarter_input_v3.csv`. Đủ hai kỳ Q2/Q3 chỉ cho TCB/VPB;
  MB mới có Q3. VPB có thêm kỳ cuối 2024. Mẫu pilot vẫn chưa hoàn chỉnh.
- Python đối chiếu hash PDF, ảnh đã xem, khóa dữ liệu, giá trị raw/normalized,
  lineage panel và phép trừ YTD: tất cả qua. 49 dòng vẫn thiếu ngày công bố đã
  lưu bằng chứng đầy đủ. Ngày thư công bố MB 27/10/2022 không tự coi là ngày đăng.
- R chuẩn hóa và lập coverage; lags nối theo đúng quý lịch, không nối qua quý thiếu;
  chặn sai scope, số âm, flow mâu thuẫn và dữ liệu không hợp lệ.
- Pipeline R có FE ngân hàng/quý, SE cụm ngân hàng, Webb wild bootstrap, balanced
  panel, year-on-year, exposure 2021, cửa sổ hẹp, placebo và event-study/pretrend.
  Mỗi mô hình đếm mẫu complete-case riêng. Ngưỡng số dòng/ngân hàng kế thừa từ
  do-file là hàng rào vận hành, không phải bảo đảm nhận diện hay đủ power.
- Chạy đầy đủ 11 nhánh mô hình/diagnostic trên fixture **SYNTHETIC_TEST_ONLY**
  20 ngân hàng × 20 quý, bootstrap 199 lần: return code 0. Fixture và kết quả chỉ ở
  `qa/`, không trong data nghiên cứu. FE được kiểm tra với OLS dummy; clustered
  SE được đối chiếu độc lập; kiểm tra RNG lặp lại qua. Joint pretrend dùng clustered
  Wald; chưa có joint wild-bootstrap. Mặc định chạy nghiên cứu là 9.999 bootstrap.
- Chạy pipeline trên **6 dòng dữ liệu thật**: audit qua, **0 mô hình thực nghiệm
  được ước lượng** vì thiếu exposure/controls/coverage/scope. Không có kết quả
  kiểm định giả thuyết hoặc kết luận tác động cho bài nghiên cứu.
- Mỗi lần chạy bằng `code/09_run_R.py` có stdout, stderr, return code và timestamp.

## Phần chưa thể kết luận

CASA hẹp = tiền gửi không kỳ hạn / tổng tiền gửi khách hàng. Không tự nhập định
nghĩa CASA do ngân hàng công bố nếu khác tử số. Ký quỹ giữ thành biến riêng.

Chi phí lãi tiền gửi TCB/VPB/MB hiện chưa tách rõ đối tượng gửi tiền. Do đó chưa
tính chi phí riêng tiền gửi khách hàng và chưa mặc định là toàn bộ tiền gửi. Q3
TCB/VPB có thể trừ YTD về số quý, nhưng phép trừ không xác định lại phạm vi.
Chi phí VPB 2024 là **cả năm**, giữ riêng trong extract; không đưa thành chi phí Q4.

Chưa có lãi suất thực hiện theo nhóm tiền gửi để tách composition/repricing.
Chưa có baseline 2020; chưa có panel 15–20 ngân hàng. Không điền thiếu và chưa
chốt mẫu. Các URL thử không tải được chỉ là URL thất bại, không chứng minh kỳ
báo cáo không tồn tại. Xem `data/source_queue_v1.csv`.

## Tiếp theo và phần cần người nghiên cứu

Ưu tiên tìm đúng nguồn baseline/later và MB Q2, bổ sung ngày công bố, hoàn tất
pilot comparability trước mở rộng mẫu. Trường chi phí chưa rõ cần đối chiếu định
nghĩa và thuyết minh trong phiên FiinPro; việc có quyền truy cập không bảo đảm
nền tảng cung cấp biến cần thiết.

Người nghiên cứu **chưa cần làm thêm ngay**. Thứ Bảy 05/12 có thể cần mở phiên
UltraViewer hợp lệ và hỗ trợ xuất file nếu agent không điều khiển được. Checklist:
`docs/FIINPRO_SESSION_2026-12-05.md`. Không cần mua Stata cho pipeline R này.

Sau dữ liệu: chọn mẫu theo coverage, ước lượng thật, kiểm tra diagnostics và viết
Results/Discussion từ outputs. Nếu biến H1 vẫn không khả thi, cần người nghiên
cứu quyết định phạm vi kiểm định; chưa tự đổi câu hỏi hay tên đề tài.

Chưa hoàn tất báo cáo Phase 2 và chưa có bản đủ điều kiện nộp.

## Bổ sung theo yêu cầu tiến độ gấp

Người nghiên cứu xác nhận hạn nộp 14/12 và muốn toàn bộ xong trong tuần này;
mốc nội bộ 06/12. Đã tạo `outputs/drafts/2026-12-03/Group2_Phase2_DRAFT_v1.docx`,
khoảng 2.100 từ, 9 tài liệu tham khảo, phần mở đầu/literature/H1-H2/Data-Methods,
phép phân rã dự kiến và phụ lục feasibility. Không viết kết quả kiểm định hoặc
kết luận tác động. Kiểm tra cấu trúc A4/TNR12/giãn dòng 1,5 và trường số trang qua;
chưa kiểm tra bản render/pagination bằng Word hoặc PDF.

Đã xác minh metadata/abstract hoặc trích đoạn từ nguồn publisher/author cho 9 tài
liệu; không tuyên bố đã thẩm định toàn văn mọi bài hoặc hoàn tất systematic review.
Ma trận nguồn ở `docs/literature_verification_v1.csv`.

Thêm restore package đúng lockfile, xác minh đủ 54 version đang cài và bảo vệ
lockfile khỏi script setup ghi lại. `code/Run-Replication.ps1` đã chạy trọn chuỗi
trên máy hiện tại: restore check, manifest gốc, source audit và real-data runner;
return code 0. Chưa chứng minh cài mới trên máy sạch. Real-data models vẫn bị
skip đúng vì thiếu dữ liệu. Bản replication đóng gói là WORKING, không phải final.
