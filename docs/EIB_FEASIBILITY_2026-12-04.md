# Eximbank: đợt thu thập nguồn công khai 04/12/2026

Đã lập danh mục **30 phiên bản báo cáo hợp nhất** trên website Eximbank và tải **20 bản** bao phủ 2020Q1–2024Q4 trực tiếp từ `media.eximbank.com.vn`. Các bản năm/bán niên được ưu tiên làm ứng viên kiểm tra; nhãn assurance trong inventory không thay cho việc đọc ý kiến kiểm toán/soát xét. Ngày `published_start` của website được giữ là ngày ứng viên, không tự coi là ngày công bố gốc đã xác minh.

Đã đối chiếu ảnh gốc **77 giá trị** từ bốn báo cáo pilot: 2020Q1, 2022Q2, 2022Q3 và năm 2024. Các cột so sánh bổ sung ngày cuối năm 2021/2023, nên bảng coverage có sáu ngày quan sát; không phải sáu báo cáo mới hay chuỗi 20 quý đã nhập đủ số liệu. Raw nằm ở `data/raw/feasibility/EIB_source_note_review_v1.csv`; bản Excel là `outputs/data/EIB_Source_Review_v1.xlsx`.

## Cầu nối định nghĩa đã kiểm chứng

Tại 31/12/2021, bản soát xét 6M/2022, note 16.1, trang in 46, ghi:

| Thành phần | Triệu VND |
|---|---:|
| Tiền gửi không kỳ hạn VND, chưa gồm tiết kiệm không kỳ hạn | 16.883.587 |
| Tiền gửi không kỳ hạn ngoại tệ, chưa gồm tiết kiệm không kỳ hạn | 3.394.503 |
| Tiết kiệm không kỳ hạn VND | 4.829 |
| Tiết kiệm không kỳ hạn ngoại tệ | 243.867 |
| Tổng bốn thành phần | 20.526.786 |

Bản Q3/2022, note 9, trang in 18, ghi cùng tổng **20.526.786**, gồm VND **16.888.416** và ngoại tệ **3.638.370**. Hai cầu nối tiền tệ đều khớp chính xác: `16.883.587 + 4.829 = 16.888.416` và `3.394.503 + 243.867 = 3.638.370`.

Do đó, số tổng không kỳ hạn trong mẫu báo cáo quý này gồm cả tiết kiệm không kỳ hạn. Số dư tài khoản không kỳ hạn riêng là **20.278.090**. Đây là khác biệt định nghĩa được đối soát bằng các thành phần thực sự công bố, không phải suy ra một thành phần còn thiếu để ép khớp.

Ở 2022Q2, cả hai định nghĩa được quan sát: tài khoản không kỳ hạn **21.293.578**, toàn bộ không kỳ hạn **21.574.018**, tổng tiền gửi khách hàng **141.494.760** triệu VND. Ở Q3/2022 chỉ có tổng không kỳ hạn **21.976.131**; không có tách tiết kiệm không kỳ hạn cùng thời điểm trên trang đã kiểm tra. Phần tài khoản hẹp vì thế được để thiếu. Không dùng số cuối năm hoặc quý trước để điền.

Bản năm 2024 lại trình bày dòng tiết kiệm riêng, chưa tách có/không kỳ hạn tại note đã xem. Các thành phần có nguồn được giữ riêng. Không coi các nhãn giống nhau là đảm bảo cùng phạm vi. EIB chưa ghép vào panel chính v6.

## Luồng chi phí

- Q1/2020: **2.085.272** triệu VND, ghi trực tiếp ở cột quý.
- 6M/2022: **2.956.678** triệu VND, lũy kế sáu tháng.
- Q3/2022: **1.645.146** triệu VND, ghi trực tiếp tại note 15, trang in 22, cột “Quý III/2022”. **Không phải 9M YTD; không trừ số 6M lần nữa.**
- Năm 2024: **6.973.403**; cột năm 2023 **10.045.815** triệu VND. Giữ là annual total, không coi là quý IV.

Phạm vi đối tác của nhãn trả lãi tiền gửi vẫn chưa tách rõ khách hàng/liên ngân hàng. Chưa tính chi phí huy động khách hàng và chưa kiểm định H1. Các khoảng lãi suất tại ngày báo cáo không thay cho lãi suất thực trả bình quân quý.

## Kiểm tra và phần còn lại

Đã kiểm hash PDF/ảnh, khóa raw, tổng thành phần, cầu nối từng loại tiền tệ, kỳ của chi phí và việc panel chính không thay đổi. Bản Excel đã reopen và kiểm ô thiếu/cấu trúc; chưa kiểm trực quan Excel. OCR chỉ dùng để tìm trang, không tự xác nhận số liệu.

Còn phải đối chiếu các quý khác và tìm chi tiết tài khoản/tiết kiệm cùng kỳ để xây chuỗi có định nghĩa nhất quán. Có thể nghiên cứu một biến tổng không kỳ hạn rộng hơn, nhưng cần định nghĩa tương thích cho các ngân hàng khác và ghi rõ việc thay đổi; không tự thay thế biến chính đã chọn.
