# Hồi quy thăm dò trên dữ liệu thật — 04/12/2026

Mã: `code/R/07_exploratory_public_pilot.R`. Lần chạy đã hoàn thành: `outputs/exploratory_public_pilot/20261204T055635Z/`. Đầu vào là panel công khai v6, MD5 `759b8705b0e2000149f8e1a4242d05c6`.

Đây là sáu phép ước lượng điểm trên dữ liệu thật, tách khỏi 11 nhánh kiểm định chính vẫn chưa đủ điều kiện. Không thay đổi ngưỡng mẫu của pipeline chính và không công bố p-value, khoảng tin cậy hay kết luận ý nghĩa thống kê cho bài thăm dò bốn ngân hàng.

Biến phụ thuộc: log số dư tiền gửi không kỳ hạn; hiệu ứng cố định ngân hàng và quý. Mẫu đầy đủ: 64 quan sát của ACB, MBB, TCB, VPB, 2021Q1–2024Q4. Biến giải thích chính: CASA trung bình 2020 (đơn vị điểm phần trăm) nhân giai đoạn tăng/giảm lãi suất. Mốc so sánh của mô hình gộp giai đoạn là giai đoạn trước thắt chặt; không đồng nhất với mốc quý 2022Q2 của event-study/phân rã.

| Đặc tả | Hệ số tương tác giai đoạn thắt chặt | Số dòng | Ngân hàng |
|---|---:|---:|---:|
| Đủ bốn ngân hàng; kiểm soát quy mô và LDR trễ | 0,001049 | 64 | 4 |
| Đủ bốn ngân hàng; không có hai kiểm soát | -0,000921 | 64 | 4 |
| Bỏ ACB; có kiểm soát | 0,000904 | 48 | 3 |
| Bỏ MBB; có kiểm soát | -0,001593 | 48 | 3 |
| Bỏ TCB; có kiểm soát | 0,005569 | 48 | 3 |
| Bỏ VPB; có kiểm soát | 0,002309 | 48 | 3 |

Đơn vị hệ số là chênh lệch log số dư trên mỗi một điểm phần trăm CASA ban đầu, có điều kiện theo đặc tả. Đây không phải mức tăng phần trăm CASA, không phải hệ số nhân quả và không phải hệ số của biến chi phí H1.

Hệ số đổi dấu khi thay đặc tả hoặc bỏ MBB. Điều này cho thấy độ nhạy trong mẫu hiện có; không đủ cơ sở nhận hay bác H2. H1 vẫn chưa ước lượng vì phạm vi chi phí chưa được xác minh. Tỷ trọng tiền gửi doanh nghiệp và các cú sốc riêng ngân hàng vẫn có thể gây nhiễu.

Cả sáu mô hình được đối chiếu R fixed effects với R lm, sau đó tái tính độc lập bằng Python/NumPy với biến giả ngân hàng/quý. Sai lệch hệ số lớn nhất khoảng `1,6e-12`; tất cả khóa mẫu và số dòng khớp. Đây là kiểm tra phép tính, không phải bằng chứng nhận diện. Bảng, mẫu ước lượng, đồ thị và log thật được giữ cùng thư mục đầu ra.
