# Tiến độ hiện hành — 04/12/2026

## Kết quả mới thực sự có

**Đã chạy sáu hồi quy thăm dò trên dữ liệu thật**, gồm hai đặc tả đầy đủ và bốn lần bỏ từng ngân hàng. Mẫu đầy đủ có 64 dòng / bốn ngân hàng. Hệ số tương tác giai đoạn tăng lãi suất đổi dấu giữa đặc tả và khi bỏ MBB; kết quả chưa ổn định. Đây là ước lượng điểm mô tả, không phải kiểm định chính. Cả sáu đã được kiểm tra độc lập R/lm/NumPy; sai lệch tối đa khoảng `1,6e-12`. Không công bố p-value hoặc khoảng tin cậy từ bốn ngân hàng. Xem `EXPLORATORY_PUBLIC_FITS_2026-12-04.md`.

Đã tải **20 báo cáo hợp nhất HDBank** từ kho ngân hàng cho 2020–2024, lập inventory 31 phiên bản và OCR cục bộ toàn bộ 20 bản để tìm trang. Đã đối chiếu ảnh gốc **57 giá trị** ở các thuyết minh chọn lọc. Phát hiện tử số không kỳ hạn của cùng 31/12/2021 lệch 24.301 triệu đồng giữa bản quý và bản soát xét, trong khi tổng tiền gửi khớp. Nguyên nhân phân loại/điều chỉnh chưa giải quyết nên HDB được giữ riêng, chưa ghép vào panel. Xem `HDB_FEASIBILITY_2026-12-04.md`.

Kho tài liệu có **năm full text hợp lệ**; đã bổ sung ma trận phương pháp với locators, nhật ký truy vấn công khai và kiểm tra trực quan trang phương pháp của bài FTU. Không coi việc có PDF là đã đọc kỹ mọi trang, không khẳng định tìm kiếm hệ thống hay truy cập Scopus.

## Các tệp để xem ngay

- `outputs/drafts/2026-12-04/Group2_Phase2_DRAFT_v9.docx` và `.pdf`: bản nháp hiện hành, có bảng hồi quy thăm dò và đồ thị độ nhạy; 3.338 từ phần văn bản theo bộ đếm script, chín tài liệu tham khảo. PDF Word 16 trang; đã xem mẫu các trang 1, 9, 10, 16. Sửa phông theme và khoảng cách bảng/hình sau lần render đầu; không tuyên bố toàn bộ trang đã được đọc kiểm bản cuối.
- `outputs/data/CASA_Public_Pilot_v3.xlsx`: 15 sheet, gồm panel 80 dòng, raw 722 giá trị, HDB riêng 57 giá trị, 167 nguồn trong queue, bảng hệ số/độ nhạy thăm dò. Kiểm tra cấu trúc, ô thiếu và 0 công thức qua; chưa kiểm trực quan Excel.
- `outputs/exploratory_public_pilot/20261204T055635Z/`: sáu fitted models, mẫu, CSV và đồ thị thật.
- `docs/LITERATURE_METHOD_MATRIX_v2.md`, `docs/PUBLIC_SEARCH_LOG_2026-12-04.md` và `docs/literature_source_manifest_v2.csv`.

## Kiểm tra và giới hạn

Toàn bộ `Run-Replication.ps1` đã chạy với `CASA_WORKING_REPLICATION_OK`: môi trường đã khóa, 72 file bàn giao gốc, 125 PDF tài chính, lineage panel, 20 bản HDB, năm PDF nghiên cứu, R phân tích/mô tả, preflight phân rã và hồi quy thăm dò kèm đối chiếu NumPy. Kiểm thử riêng cho runner phân rã dùng hai ngân hàng giả lập phát hiện/xử lý rủi ro trùng tên biến với cột `bank`; các fixture nằm hoàn toàn trong `qa/`. R phân rã trên dữ liệu thật vẫn báo thiếu trường, không ước lượng. Các lần chạy lỗi trong quá trình sửa được giữ log; chỉ thư mục có run-status hoàn thành mới được đưa vào bản nháp.

Panel chính vẫn **80 dòng / bốn ngân hàng**, MD5 không đổi. Lần phân tích chính hiện hành `outputs/R_analysis/20261204T055626Z/`: **0 trong 11 nhánh suy luận chạy**, vì chưa đủ mẫu/phạm vi chi phí. Tình trạng này tách biệt với sáu hồi quy thăm dò thật vừa bổ sung.

Bài chưa đủ 6.000–8.000 từ và chưa sẵn sàng nộp. Còn mở rộng mẫu có định nghĩa nhất quán, xác minh chi phí đúng phạm vi/mẫu số, tìm lãi suất thực trả/số dư bình quân nếu muốn nhận diện phân rã, hoàn thiện tổng quan và phần kết quả cuối. Quyền FiinPro dự kiến 05/12 chưa chứng minh các biến đó có sẵn hoặc agent điều khiển được UltraViewer. Tiếp tục nguồn công khai khi có thể; không yêu cầu người nghiên cứu gửi thông tin đăng nhập. Thầy đã xác nhận làm cá nhân theo thông tin người nghiên cứu cung cấp; không hỏi lại. Chưa push GitHub.

Checkpoint: `1852b10`; toàn bộ 282 Git blob thay đổi đã khớp byte với file local. Gói `outputs/replication/Group2_Phase2_WORKING_REPLICATION_v7.zip` có 1.884 file, 656.092.765 byte; CRC và hash mọi mục đã qua. SHA-256 `9d36a30ae67e8b5fe414214847a3823acdcfdedff4f12e24397bd88e617f331d`. Gói chứa trạng thái tại checkpoint, trước dòng ghi chú đóng gói này; không phải bộ nộp cuối, chưa thử cài trên máy mới.

Trong lúc đóng gói, `FIRST_CODEX_PROMPT.txt` có thêm dòng `r ` từ thay đổi ngoài các thao tác của agent. Đã giữ nguyên, không commit hoặc hoàn tác thay đổi đó. Bản trong Git vẫn trùng nguồn gốc, nhưng ZIP v7 đã bắt cả thay đổi này nên không đạt manifest bàn giao gốc dù CRC/hash nội bộ đúng. **V7 bị thay thế; không dùng làm gói tái lập hiện hành.** Bộ đóng gói đã sửa để lấy toàn bộ byte từ một Git commit cố định và kiểm thêm manifest gốc bên trong ZIP. Dữ liệu nghiên cứu không thay đổi bởi chỉnh sửa prompt này.

**Gói hiện hành là v8:** `outputs/replication/Group2_Phase2_WORKING_REPLICATION_v8.zip`, lấy từ commit `16a0b5356c19340c2888d5f74f115ec92474cc92`. Có 1.884 file, 656.093.694 byte; CRC, hash mọi mục và cả 72 mục manifest bàn giao gốc đều qua. SHA-256 `aad0f724cd519188d22eb6b31a335d2b197adf84e72b7b20c29a4456658a548e`. Ghi chú đóng gói này nằm sau snapshot. Thay đổi prompt ở workspace được giữ nguyên ngoài gói.
