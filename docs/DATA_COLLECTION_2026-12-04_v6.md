# Cập nhật thu thập dữ liệu — đợt Eximbank

Bản này bổ sung trạng thái nghiên cứu ngày 04/12 trong `PILOT_PROGRESS_2026-12-04_v5.md`; không thay dữ liệu đã dùng cho hồi quy thăm dò hoặc bản Word/PDF v9.

Đã tải **20 BCTC hợp nhất Eximbank** cho 2020–2024 từ website ngân hàng, trong 30 phiên bản được lập inventory. Đã đối chiếu ảnh **77 giá trị** ở bốn báo cáo pilot và lập bảng coverage cho sáu ngày quan sát, gồm cả số so sánh cuối năm. Đây chưa phải 20 dòng ngân hàng/quý hoàn chỉnh. Chi tiết và các bằng chứng nằm trong `EIB_FEASIBILITY_2026-12-04.md`.

Hai kết quả kiểm tra có ích:

1. Cùng ngày cuối năm 2021, tổng không kỳ hạn ở mẫu quý gồm cả tiết kiệm không kỳ hạn; cầu nối VND và ngoại tệ với bản soát xét đều khớp. Chỉ tiêu tài khoản hẹp chưa được công bố riêng ở trang Q3 đã xem, nên không ghép thành chuỗi hẹp bằng cách đoán.
2. Chi phí lãi Q3/2022 là **luồng quý riêng được báo cáo trực tiếp**, không phải lũy kế chín tháng. Phạm vi đối tác vẫn chưa xác minh thành customer-only.

Tệp xem trực tiếp: `outputs/data/EIB_Source_Review_v1.xlsx` — năm sheet, gồm 77 dòng raw, sáu ngày coverage, 20 bản được chọn và 30 phiên bản nguồn. Ô thiếu được giữ trống, không tạo công thức hoặc sửa dữ liệu gốc.

Toàn dự án hiện có **145 PDF tài chính** được kiểm hash; **722 giá trị raw chính + 57 HDB + 77 EIB = 856 giá trị đã đối chiếu theo các bộ kiểm tương ứng**. Hai bộ HDB/EIB vẫn giữ riêng; không tính chúng là các dòng của panel hồi quy. Queue nguồn v4 có 197 ứng viên/phiên bản với trạng thái rõ ràng.

Panel chính vẫn **80 dòng / bốn ngân hàng**, MD5 `759b8705b0e2000149f8e1a4242d05c6`. Sáu hồi quy thăm dò và 11 nhánh suy luận chính giữ nguyên trạng thái trước. Mở rộng mẫu chính và H1 chưa hoàn thành; file FiinPro cũng phải qua các kiểm tra định nghĩa này nếu nhận được.

Đã tìm và ghi lại hai đường đăng ký FiinPro-X trong `FIINPRO_REGISTRATION_2026-12-04.md`: đăng ký ca qua thư viện FTU hoặc form dùng thử riêng của FiinGroup. Không gửi form hay thông tin cá nhân thay người nghiên cứu. Mã, nguồn và kết quả đợt này được lưu trong repo; không push remote. Gói snapshot v8 trước đó vẫn là bản chụp trước đợt Eximbank, không chứa phần mới này.
