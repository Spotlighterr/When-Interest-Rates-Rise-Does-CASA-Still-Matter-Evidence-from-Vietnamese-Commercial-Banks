# Phiên FiinPro qua UltraViewer — thứ Bảy 05/12/2026

Hiện tại người nghiên cứu chưa cần mua phần mềm hay tự xử lý số liệu. R/RStudio
đã chạy được. Không gửi mật khẩu, OTP hoặc thông tin điều khiển từ xa vào repo.
Khả năng agent thao tác trực tiếp UltraViewer chưa được xác minh; không hứa tự
điều khiển phiên từ xa. Phần người dùng có thể cần làm là đăng nhập/mở phiên hợp lệ
và, nếu agent không thao tác được, xuất các file theo checklist dưới đây.

Đọc cùng bản gốc `02_ACTIVE_WORK/notes/CASA_FiinPro_Export_Guide_v1.docx`.
Tên nút/menu trong hướng dẫn gốc chưa được đối chiếu với giao diện phiên thực tế.

## Thứ tự ưu tiên trong thời gian được cấp

1. Kiểm tra **TCB, MBB, VPB** ở **2022Q2 và 2022Q3** trước: tải thuyết minh BCTC
   hợp nhất, giữ nhãn gốc của chi phí lãi tiền gửi, đơn vị, kỳ 3 tháng/6 tháng/9 tháng.
   Cần biết khoản đó gồm khách hàng, liên ngân hàng hay cả hai. Nếu không có mô tả
   phạm vi, giữ `unknown`; tên chỉ tiêu tự nó không giải quyết vấn đề này.
2. Lấy số liệu quý **2020Q1–2020Q4** để lập CASA trước sự kiện; kiểm tra thêm
   **2024Q4** làm kỳ sau sự kiện. Không lấy một số cuối năm thay trung bình bốn quý.
3. Nếu pilot chứng minh được các biến có thể so sánh, xuất panel ứng viên
   **2019Q1–2024Q4**, tần suất quý, hợp nhất, Excel gốc, tất cả sheets và nhãn cột.
   Danh sách ứng viên từ hướng dẫn gốc: ACB, BID, CTG, EIB, HDB, LPB, MBB, MSB,
   NAB, OCB, SSB, SHB, STB, TCB, TPB, VAB, VCB, VIB, VPB, BVB.
   Đây là danh sách ứng viên, chưa phải mẫu cuối cùng.

Các chỉ tiêu ưu tiên: tiền gửi khách hàng; tiền gửi không kỳ hạn; tiền gửi có kỳ
hạn, ký quỹ, vốn chuyên dùng; tiền gửi của TCTD khác **tách khoản vay**; tổng tài
sản; dư nợ khách hàng trước dự phòng; cơ cấu tiền gửi tổ chức/cá nhân; chi phí lãi
tiền gửi; và định nghĩa các tỷ lệ CASA/cost of deposits có sẵn.

Nếu có lãi suất thực hiện bình quân riêng cho tiền gửi không kỳ hạn và phần còn
lại, giữ nguyên kỳ tính và định nghĩa. Khoảng lãi suất quảng cáo hoặc trần NHNN
không thay được các biến này. Không có thì ghi thiếu; không tự tính ngược.

## File cần giữ nguyên

Giữ Excel/PDF xuất ra, tên chỉ tiêu, đơn vị, basis, ngày xuất và bộ lọc đã chọn.
Không làm tròn, sửa ô trống thành 0, gộp hợp nhất/riêng lẻ hay trừ YTD bằng tay.
Giữ cả bản điều chỉnh và bản ban đầu nếu nền tảng cung cấp. Sau đó pipeline sẽ
băm file, lưu raw, lập ánh xạ trường, đối chiếu BCTC và báo cáo coverage.

**Chưa cần chạy hồi quy tại máy thư viện.** Ưu tiên lấy đúng nguồn và metadata.
Nếu chỉ có thời gian cho một việc, lấy chi tiết thuyết minh của ba ngân hàng pilot
ở Q2/Q3 2022, kèm định nghĩa trường chi phí và toàn bộ file xuất gốc.
