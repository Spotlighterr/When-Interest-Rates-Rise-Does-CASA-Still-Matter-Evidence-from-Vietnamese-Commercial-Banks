# HDBank: official-source pilot and unresolved comparability

Đã tải 20 báo cáo hợp nhất 2020Q1–2024Q4 trực tiếp từ CDN ngân hàng, trong 31 phiên bản đã lập inventory. Toàn bộ 20 file đã có OCR cục bộ để tìm trang; OCR không đồng nghĩa đã đối chiếu toàn bộ báo cáo. Đã xem ảnh gốc các thuyết minh được ghi ở `data/raw/feasibility/HDB_source_note_review_v1.csv`, gồm **57 giá trị**. Các số này chưa ghép vào panel bốn ngân hàng.

## Chênh lệch cần giải quyết

Cùng ngày 31/12/2021:

- Báo cáo hợp nhất Q3/2022, thuyết minh 9, trang in 34: tiền gửi không kỳ hạn **23.949.408** triệu đồng; tổng tiền gửi khách hàng **183.283.117**.
- Báo cáo soát xét 6M/2022, thuyết minh 15.1, trang in 49: tiền gửi không kỳ hạn VND **22.714.987** cộng ngoại tệ **1.210.120** = **23.925.107** triệu đồng; cùng tổng tiền gửi khách hàng.

Chênh lệch tử số là **24.301 triệu đồng**. Báo cáo quý gộp các khoản theo không kỳ hạn/có kỳ hạn; bản soát xét trình bày riêng tiền gửi tiết kiệm. Đây là khác biệt trình bày quan sát được. Chưa đủ bằng chứng để khẳng định toàn bộ chênh lệch là tiết kiệm không kỳ hạn, hay loại trừ việc điều chỉnh số liệu. Không suy ra một khoản tiết kiệm chưa công bố bằng cách ép khớp số.

Nếu dùng tự động nhãn giống nhau của các phiên bản này, chuỗi có thể thay đổi định nghĩa ngay cả khi số dư kinh tế không đổi. HDB vì thế đang ở trạng thái `PARTIAL_SCOPE_AND_NUMERATOR_DEFINITION_UNRESOLVED`, không phải ngân hàng thứ năm đã đủ điều kiện hồi quy.

## Chi phí và lãi suất

Đã đối chiếu ảnh: chi phí lãi tiền gửi 6M/2022 **5.034.268**, 9M/2022 **7.992.981** triệu đồng. Hiệu số là **2.958.713**; đây là phép tính luồng quý từ hai kỳ liền nhau, chưa phải chi phí tiền gửi khách hàng đã xác minh. Nhãn nguồn không tách rõ tổ chức tín dụng/khách hàng.

Chi phí năm 2024 **20.578.179** triệu đồng được giữ riêng là annual total. Không coi là Q4. Các khoảng lãi suất áp dụng cho số dư tại ngày báo cáo trong note không phải lãi suất thực trả bình quân quý, nên không dùng cho phân rã.

Thuyết minh 6M/2022 có nhóm khách hàng cá nhân và các loại hình doanh nghiệp; đã giữ các dòng nhìn thấy trong raw. Không gọi toàn bộ phần ngoài cá nhân là “doanh nghiệp”: phần đó còn có cơ quan hành chính, hợp tác xã và nhóm khác.

Bước tiếp theo: đối chiếu phiên bản cùng kỳ và chính sách phân loại để tìm cầu nối có nguồn; chỉ khi giải quyết được định nghĩa mới đưa các trường vào panel có phiên bản. Raw, ảnh và inventory được giữ để tiếp tục việc này mà không tải lại.
