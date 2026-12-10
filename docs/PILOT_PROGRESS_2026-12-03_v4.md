# Tiến độ hiện hành — phần chuẩn bị trước khi có mẫu lớn

Bản này bổ sung phần chuẩn bị vào trạng thái dữ liệu v3, không bổ sung ngân hàng hoặc quan sát mới. Người nghiên cứu chưa cần cung cấp gì thêm; xác nhận thầy đồng ý làm cá nhân đã được ghi nhận.

## Đã hoàn thành trong đợt này

- Công cụ tiếp nhận số dư CSV/XLSX với mapping tường minh, lưu bản gốc chỉ đọc và hash, kiểm tra đơn vị/khóa và đối chiếu từng trường với mẫu công khai. Kiểm thử dùng định dạng giả lập chứa số công khai; chưa phải kiểm thử trên file FiinPro thật. Chưa hỗ trợ tự hiểu mọi dạng export, chi phí lãi hoặc lãi suất.
- Phân rã chi phí hai nhóm bằng R: công thức gốc và Shapley, kiểm tra đồng nhất thức, phạm vi và bằng chứng. Kiểm thử số giả lập đã qua; chạy trên panel thật báo thiếu trường, không sinh hệ số phân rã.
- Lưu bốn PDF nghiên cứu từ tác giả/NBER/FTU với hash và phiên bản; xem ảnh gốc bảng nền tảng và abstract FTU. Hồ sơ đọc ghi rõ những phần chưa đọc, lỗi font FTU và khác biệt working paper/proof/bản xuất bản. Chưa coi là hoàn thành tổng quan tối thiểu năm bài.
- Ghi quy trình khi dữ liệu đến và quy tắc diễn giải H1/H2, robustness, phạm vi chi phí và điều kiện đưa kết quả vào báo cáo.
- Word nháp v6: 2.811 từ phần văn bản theo bộ đếm của script, chín tài liệu tham khảo, bảng 80 quan sát; cập nhật đúng trạng thái mã phân rã và hồ sơ tài liệu. Chưa đủ bài cuối 6.000–8.000 từ, chưa kiểm tra bản render.

## Kiểm tra thực sự đã chạy

`code/Run-Replication.ps1` hoàn thành với `CASA_WORKING_REPLICATION_OK`, gồm môi trường R đã khóa phiên bản, manifest gốc, dựng panel, kiểm tra nguồn, đối soát ACB, hàng đợi chi phí, phân tích/hình mô tả và preflight phân rã. Chạy R thật và giữ stdout/stderr/return code. Kiểm tra bổ sung: importer CSV/XLSX, toán phân rã, hash/số trang bốn PDF và đầu ra pipeline đều qua.

Trạng thái dữ liệu giữ nguyên: **80 quý-ngân hàng / bốn ngân hàng**, 722 giá trị raw, 105 PDF tài chính. Panel v6 MD5 `759b8705b0e2000149f8e1a4242d05c6`. Lần R thật mới nhất `outputs/R_analysis/20261203T125822Z/`; **0 mô hình suy luận thực thi**, 11 nhánh bỏ qua vì điều kiện dữ liệu. Kiểm thử giả lập 11 nhánh được giữ riêng và không phải phát hiện nghiên cứu. Preflight phân rã thật mới nhất `outputs/R_decomposition/20261203T125832Z/` có `executed=false`.

## Còn phụ thuộc dữ liệu và việc nghiên cứu chưa xong

H2 có 64 dòng hoàn chỉnh nhưng mới bốn ngân hàng; mẫu dự kiến 15–20 chưa có. H1 chưa có quan sát chi phí được xác minh đúng phạm vi/mẫu số; chưa có realized bucket rates và số dư bình quân cho phân rã. Những điều kiện này không tự được giải quyết chỉ vì có tài khoản FiinPro. Có thể tiếp tục mở rộng từ nguồn công khai và tìm thuyết minh phạm vi chi phí.

Sau khi dữ liệu đủ: đối soát file nguồn, tạo panel có phiên bản, chạy hồi quy/robustness và đọc log, rồi mới viết kết quả, thảo luận, kết luận và hoàn thiện báo cáo theo rubric. Còn cần hoàn thiện tổng quan tài liệu và kiểm tra Word khi render. Chưa tuyên bố bài sẵn sàng nộp.

Các tệp hướng dẫn chính: `DATA_ARRIVAL_RUNBOOK_v1.md`, `COST_DECOMPOSITION_METHOD_v1.md`, `ESTIMATION_REVIEW_CONTRACT_v1.md`, `LITERATURE_READING_STATUS_v1.md`. Dữ liệu và bản nháp trước được giữ nguyên. Không push GitHub trong đợt này.

Checkpoint triển khai: `0933478`; cả 71 Git blob thay đổi đã đối chiếu byte với file tại máy và trùng khớp. Gói làm việc mới `outputs/replication/Group2_Phase2_WORKING_REPLICATION_v6.zip` gồm 1.616 file, 483.443.007 byte; CRC và hash từng mục đã kiểm tra. SHA-256 `7dd807f984c6d729fe897df75de886c4f3b1a3d5a2f9b8455273acdb2cf155ba`. Gói chụp trạng thái tại checkpoint, trước ghi chú đóng gói này; không phải bộ nộp cuối và chưa thử cài trên máy mới.
