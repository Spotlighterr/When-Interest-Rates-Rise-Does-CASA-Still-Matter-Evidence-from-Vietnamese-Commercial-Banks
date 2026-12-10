# Tiến độ hiện tại — 03/12/2026

Đây là bản trạng thái hiện hành, thay cho các số đếm ở những ghi chú đầu phiên.
Giữ nguyên đề tài đã duyệt. Nguồn công khai là đường thu thập chính; FiinPro chỉ
là nguồn bổ sung nếu phiên truy cập hợp lệ cung cấp thêm thông tin cần thiết.

## Đã hoàn thành trong đợt làm tiếp

- Tăng số giá trị gốc đã trích từ 375 lên **524**; giữ nguyên số gốc và bằng chứng.
- Giữ **85 PDF**, gồm cả bản thay thế, alias và tài liệu chưa đọc hết thuyết minh.
  Không coi số PDF này là 85 nguồn độc lập đã được kiểm tra toàn bộ.
- Pilot gồm **TCB, VPB, MBB; 60 ngân hàng–quý, 2020Q1–2024Q4**.
- Đủ bốn quý baseline 2020 cho cả ba ngân hàng. Tài sản và dư nợ gộp có từ
  2020Q4 đến 2024Q4, đủ biến kiểm soát trễ cho **48 dòng H2 chính, 2021–2024**.
- Có **48 giá trị chi phí lãi tiền gửi theo quý** trong 2021–2024. Trong đó
  **12 quý IV** được tính từ số cả năm trừ số lũy kế chín tháng ngay trước,
  cùng ngân hàng/năm/phạm vi. **13 số cả năm** vẫn được lưu riêng, bao gồm
  TCB 2020 chưa đủ dữ liệu chín tháng để tính quý IV.
- Kiểm tra độc lập bằng Python và R cho phép tách quý IV. Không nội suy hoặc
  điền thiếu. Test chặn thiếu quý III, sai năm, sai phạm vi và số âm đã chạy qua.
- Lưu riêng **24 đối soát phiên bản**: 21 giá trị MB khớp báo cáo kiểm toán;
  ba tổng tài sản cuối năm VPB khác giữa báo cáo quý và kiểm toán. Panel chọn
  rõ số kiểm toán VPB; cả số thay thế và lý do chọn đều được giữ lại.
- Đã chạy R trên dữ liệu thật, tạo bảng coverage và năm biểu đồ. Biểu đồ chi
  phí ghi rõ đây là số tiền, không phải lãi suất hay tỷ lệ chi phí vốn.
- Tạo workbook 11 sheet và bản thảo v4, 2.537 từ phần văn bản, chín tài liệu
  tham khảo, bảng pilot 60 dòng và bốn hình. Bản thảo đã có mô tả số liệu thật.

## File nên mở

- `outputs/data/CASA_Public_Pilot_v1.xlsx`: bảng xem và đối soát; ô thiếu để trống.
- `outputs/drafts/2026-12-03/Group2_Phase2_DRAFT_v4.docx`: bản thảo đang làm.
- `data/processed/pilot_bank_quarter_input_v5.csv`: đầu vào hiện hành.
- `data/processed/annual_to_quarter_flow_audit_v1.csv`: phép tính và hai nguồn
  cấu thành từng chi phí quý IV.
- `data/processed/data_dictionary_v2.csv` và `R_derived_data_dictionary_v2.csv`:
  định nghĩa đầu vào và biến tính ra; giữ lại dictionary v1.
- `outputs/R_analysis/20261203T083148Z/`: lần chạy dữ liệu thật đã kiểm tra.
- `qa/results/all_source_integrity_v2.json`: hash PDF/ảnh, raw-normalized-panel,
  phiên bản báo cáo và tính duy nhất đều đạt.

## Số liệu thật hiện nói được gì

Từ Q2 sang Q3/2022, tiền gửi không kỳ hạn giảm 11,24% ở MBB, 2,93% ở TCB và
5,46% ở VPB. Tỷ lệ CASA thay đổi lần lượt −2,76, −0,91 và +0,12 điểm phần trăm.
Đây là mô tả từ bảng R `three_bank_Q2_Q3_2022_descriptive.csv`; chưa phải tác
động của tăng lãi suất hoặc kết quả kiểm định H2. VPB cho thấy tỷ lệ CASA có thể
tăng dù số dư không kỳ hạn giảm, vì mẫu số cũng thay đổi.

## Còn thiếu để có bài thực nghiệm hoàn chỉnh

1. Mẫu vẫn chỉ ba ngân hàng, chưa đạt 15–20 ngân hàng dự kiến hoặc ngưỡng của
   code phân tích. **11 nhánh suy luận đều bị skip, chưa có hồi quy dữ liệu thật**.
2. Nhãn chi phí lãi tiền gửi chưa chứng minh chỉ bao gồm khách hàng, hoặc khớp
   chính xác mẫu số khách hàng cộng liên ngân hàng. Cả hai tỷ lệ chi phí vốn đều
   giữ thiếu. Không lấy số tiền chi phí chia tùy ý để tạo kết quả H1.
3. Chưa có lãi suất thực trả của từng nhóm tiền gửi và trọng số bình quân phù
   hợp. Phân rã composition/repricing chưa xác định được; trần hoặc khoảng lãi
   suất trong thuyết minh không thay thế được biến này.
4. Tiền gửi liên ngân hàng MBB/VPB chưa đủ chuỗi; một số ngày công bố và quan hệ
   giữa bản mirror với bản ngân hàng vẫn chưa xác minh. Ngày công bố trống ở
   261 dòng raw được giữ nguyên; register bổ sung tách bằng chứng alias riêng.
5. Chưa hoàn thành toàn văn báo cáo, kiểm định độ bền trên mẫu thật hoặc bản
   cuối đủ điều kiện nộp. Word/Excel đã kiểm tra cấu trúc, chưa duyệt toàn bộ
   trình bày bằng ứng dụng Office. Cài mới trên máy sạch chưa được thử.

## Kiểm tra đã thực chạy

`code/Run-Replication.ps1` kết thúc `CASA_WORKING_REPLICATION_OK`: kiểm tra 54
phiên bản package R, manifest gốc 72 file, dựng panel, audit nguồn, chạy R và
vẽ hình. `qa/test_R_panel_integrity.R` và `qa/verify_R_pipeline_outputs.py` đạt.
Input MD5 của lần chạy hiện hành: `1520aca113ce02d3c6052cfc98bd12e8`.
Các nhánh suy luận đã được thử trước đó bằng fixture tổng hợp; kết quả fixture
không được đưa vào phần kết quả nghiên cứu.

Workbook mở lại thành công; số dòng các sheet khớp CSV, ô thiếu được bảo toàn,
không có công thức Excel. Bốn hình được nhúng vào Word; hình chi phí mới đã được
kiểm tra trực quan về tiêu đề, chú giải và cảnh báo phạm vi.

## Bước nghiên cứu kế tiếp

Pilot đã chứng minh khả năng so sánh biến lượng và kiểm soát cho ba ngân hàng.
Cần mở rộng nguồn công khai cho phần lượng theo cùng quy tắc, đồng thời đối
chiếu phạm vi khoản chi phí với thuyết minh và mẫu số tiền gửi trước khi mở H1.
Chưa tự thay câu hỏi, tên đề tài hoặc diễn giải ba ngân hàng như mẫu cuối.
Chưa cần người nghiên cứu cung cấp tài khoản hoặc tự xuất dữ liệu ở giai đoạn này.
