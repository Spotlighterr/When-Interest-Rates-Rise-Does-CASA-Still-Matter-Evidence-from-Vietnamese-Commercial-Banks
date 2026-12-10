# Tiếp nhận dữ liệu khi có quyền truy cập

Hiện chưa cần người nghiên cứu cung cấp thêm thông tin. Việc thầy chấp thuận làm cá nhân đã được xác nhận. Không gửi mật khẩu, OTP hoặc cookie.

## Phần đã sẵn sàng

`code/40_import_vendor_panel.py` đọc CSV hoặc một sheet XLSX có một dòng/ngân hàng/quý. Agent phải xem cấu trúc file thực tế rồi viết mapping rõ tên cột, đơn vị, phạm vi hợp nhất và định nghĩa chỉ tiêu. Ví dụ cấu trúc ở `VENDOR_MAPPING_EXAMPLE_v1.json`; các ô REPLACE phải được thay bằng bằng chứng thật. Đây chưa phải mapping đã xác minh của FiinPro.

Công cụ hỗ trợ số dư cuối quý: tiền gửi không kỳ hạn, tổng tiền gửi khách hàng, tiền gửi liên ngân hàng, ký quỹ, tiền gửi chuyên dùng, tổng tài sản và dư nợ gộp. Nó giữ bản gốc có hash ở chế độ chỉ đọc trong `data/raw/vendor/<thời điểm>/`, tạo bảng ứng viên, vết kiểm toán từng ô và so sánh với 80 quan sát công khai. Kết quả nằm trong `outputs/vendor_intake/<thời điểm>/`; cả hai thư mục được loại khỏi Git để tránh vô ý đưa dữ liệu có giấy phép lên remote. Bản công khai v6 không bị ghi đè.

Lệnh sau chỉ dùng sau khi mapping đã được kiểm tra:

```powershell
.\.venv\Scripts\python.exe -B code/40_import_vendor_panel.py <export.csv-hoặc.xlsx> <mapping.json>
```

Số liệu bằng nhau vẫn cần kiểm tra định nghĩa. Số khác nhau phải truy ngược báo cáo, thời điểm và bản điều chỉnh; không chọn nguồn tự động. Công cụ từ chối dòng trùng, đơn vị không khai báo, số không hữu hạn và định dạng số có dấu phân cách chưa được giải thích. Giá trị thiếu giữ trống; số 0 thật vẫn là 0. File nhiều sheet hoặc dạng quý nằm ngang cần adapter sau khi xem file; không yêu cầu sinh viên tự dọn dữ liệu.

## Chi phí và lãi suất cần kiểm tra riêng

Importer hiện không nhập luồng chi phí lãi, tỷ lệ CASA hoặc lãi suất: chưa thể chứng minh ý nghĩa các trường của nguồn chưa truy cập. Agent sẽ đối chiếu metadata trước khi bổ sung adapter. Chi phí cả năm, lũy kế 6M/9M và quý riêng phải nằm ở các trường riêng. Chỉ lấy chênh lệch hai kỳ lũy kế liền nhau trong cùng năm; Q4 cần annual trừ 9M và hai nguồn được ghi nhận.

“Lãi tiền gửi” chưa đủ để kết luận chỉ gồm tiền gửi khách hàng. Cần ghi nhận nguồn cho biết có/không gồm tổ chức tín dụng khác và chọn mẫu số tương ứng. Nếu chưa rõ thì giữ `unknown`, không tính ra chi phí khách hàng rồi đem hồi quy.

Phân rã cần lãi suất thực trả của cả hai nhóm tiền gửi và số dư bình quân cùng kỳ, cùng phạm vi. Số dư cuối quý, lãi suất niêm yết, khoảng lãi suất và trần pháp lý không thay thế được. Có FiinPro chưa đồng nghĩa có đủ các trường này.

## Trình tự sau khi nhận file

1. Kiểm tra sheet/cột, đơn vị, hợp nhất/riêng lẻ và kỳ dữ liệu; giữ bản gốc và hash.
2. Chạy intake, đọc toàn bộ các chênh lệch với mẫu công khai; kiểm tra định nghĩa CASA của từng ngân hàng.
3. Chỉ đưa các trường đã xác minh vào panel mới có phiên bản; giữ v6 làm mốc đối chiếu.
4. Kiểm tra khóa ngân hàng/quý, thiếu dữ liệu, quý gián đoạn, ngoại lệ, baseline và số ngân hàng đủ biến.
5. Chạy R bằng wrapper có log/return code; đọc bảng điều kiện chạy trước khi diễn giải hệ số. Ngưỡng 150 dòng/12 ngân hàng hiện là quy tắc thận trọng của dự án, không phải giới hạn kỹ thuật của R hay định luật về suy luận.
6. Chạy robustness khi đủ dữ liệu, ghi rõ mô hình bỏ qua; cập nhật bảng, hình và kết quả Word bằng đầu ra thật.

Phiên FiinPro qua UltraViewer dự kiến 05/12/2026 do người nghiên cứu cung cấp. Chưa xác minh agent có công cụ điều khiển phiên đó. Nếu gặp rào cản truy cập thực tế thì báo đúng rào cản, tiếp tục nguồn công khai.
