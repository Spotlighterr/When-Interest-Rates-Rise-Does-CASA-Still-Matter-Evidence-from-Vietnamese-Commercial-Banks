# Tiến độ hiện hành — 03/12/2026, sau khi bổ sung ACB

Bản này thay các số đếm hiện hành trong ghi chú v2. Giữ nguyên đề tài đã duyệt.
Nguồn công khai tiếp tục là hướng chính, không chờ FiinPro.

## Thông tin người nghiên cứu vừa xác nhận

Ngày 03/12/2026, người nghiên cứu xác nhận **thầy đã đồng ý việc làm bài cá nhân
dưới tên Nhóm 2**. Đây là xác nhận trực tiếp của người nghiên cứu; không phải
agent đã xem thư hay tin nhắn của thầy. Không hỏi lại việc này. Hạn nộp 14/12 và
mong muốn hoàn thành trong tuần là thông tin người nghiên cứu đã cung cấp.
Hiện chưa cần tài khoản, OTP hoặc thao tác xuất dữ liệu từ người nghiên cứu.

## Phần vừa làm xong

- Bổ sung **198 giá trị gốc của ACB**, mỗi giá trị gắn PDF, ảnh trang đã xem,
  hash, thuyết minh, trang in, đơn vị, kỳ và cột số liệu.
- Pilot hiện có **722 giá trị gốc, 80 ngân hàng–quý của ACB/MBB/TCB/VPB**;
  mỗi ngân hàng đủ 20 quý 2020Q1–2024Q4 và bốn quý baseline 2020.
- Biến kiểm soát trễ đủ cho **64 quan sát H2 chính trong 2021–2024**.
- Có **64 chi phí lãi tiền gửi theo quý trong cửa sổ 2021–2024**, cộng bốn quý
  ACB 2020. **18 số cả năm** lưu riêng; **17 quý IV** được tính từ cả năm trừ
  chín tháng, gồm 16 quý IV chính và một quý IV baseline ACB 2020.
- Kho có **105 PDF**, trong đó 20 tài liệu ACB mới. Một bản ACB năm 2020 trên
  kho ngân hàng chỉ có 12 trang, chưa dùng để lấy thuyết minh. Số 2020Q4 được
  lấy từ cột so sánh đúng kỳ trong báo cáo kiểm toán hợp nhất 2021. Không coi
  mọi PDF tải được là tài liệu đầy đủ hoặc đã đọc toàn bộ.
- Giữ 24 đối soát phiên bản trước đó; không thay giá trị gốc của ba ngân hàng cũ.
- Cập nhật inventory 20 ngân hàng và hàng đợi 136 nguồn. Bốn ngân hàng mới ở
  trạng thái pilot, **chưa có quyết định chọn mẫu cuối cùng**.

## Kiểm tra định nghĩa ACB

Chuỗi chính giữ dòng được ghi riêng là “Tiền gửi không kỳ hạn”. Khoản “Tiền gửi
tiết kiệm không kỳ hạn” công bố riêng trong báo cáo 2024 được lưu riêng, không
tự cộng vào chuỗi chính hoặc điền bằng 0 ở các kỳ chưa tách.

Đã đối chiếu ảnh báo cáo kiểm toán 2023 với cột so sánh 31/12/2023 trong báo cáo
Q3/2024: tiết kiệm tổng **274.083.407** = có kỳ hạn **269.599.658** + không kỳ
hạn **4.483.749** triệu đồng. Dòng tiền gửi không kỳ hạn **103.970.539** triệu
đồng không đổi. Vì vậy đây là tách chi tiết dòng tiết kiệm, không phải lý do để
đổi âm thầm số dư dòng demand-account. Định nghĩa hẹp này không được trình bày
như bằng mọi định nghĩa CASA ngân hàng tự công bố.

`data/processed/ACB_numerator_definition_audit_v1.csv` giữ cả 20 kỳ, trong đó
chỉ năm kỳ có dữ liệu đủ để tính phương án cộng thêm tiết kiệm không kỳ hạn.
Các kỳ trước để thiếu. Bằng chứng raw của số so sánh ghi đúng báo cáo nguồn và
kỳ quan sát; không giả làm dữ liệu công bố ở thời điểm 2023.

## File hiện hành

- `outputs/data/CASA_Public_Pilot_v2.xlsx`: 12 sheet; 80 dòng panel, 722 dòng
  raw, 24 kiểm tra phiên bản, 17 phép tách quý IV, coverage và audit ACB.
- `outputs/drafts/2026-12-03/Group2_Phase2_DRAFT_v5.docx`: bản thảo 2.775 từ
  phần văn bản, chín tài liệu tham khảo, bảng pilot 80 dòng và bốn hình.
- `data/processed/pilot_bank_quarter_input_v6.csv`: đầu vào hiện hành.
- `data/processed/data_dictionary_v3.csv`: định nghĩa cập nhật; v1/v2 giữ lại.
- `data/processed/annual_to_quarter_flow_audit_v2.csv`: hai nguồn của mỗi Q4.
- `data/bank_inventory_v3.csv` và `data/quarterly_expense_feasibility_v5.csv`:
  hiện trạng mẫu và tám quan sát quanh sự kiện của bốn ngân hàng.
- `outputs/R_analysis/20261203T092006Z/`: lần R dùng cho workbook và bản thảo;
  `outputs/R_analysis/20261203T092817Z/` là lần kiểm tra lại trọn pipeline,
  cùng input MD5 và vẫn không có mô hình suy luận đủ điều kiện.
- `outputs/public_pilot_figures_v2/`: CSV, PNG và SVG của năm biểu đồ mô tả.

## Kiểm tra và giới hạn

Pipeline đầy đủ kết thúc `CASA_WORKING_REPLICATION_OK`. Kiểm tra hash 105 PDF,
ảnh đối soát, giá trị raw → normalized → panel, tổng hai thành phần tiền tệ,
khóa ngân hàng–quý và phép tách dòng đều đạt. Không nội suy hoặc điền thiếu.
Input MD5: `759b8705b0e2000149f8e1a4242d05c6`.
Đã so sánh toàn bộ trường dữ liệu của 60 dòng v5 với v6: giữ nguyên từng trường,
chỉ thêm 20 dòng ACB. Test R về quý liền kề, phạm vi và phép tách cả năm đạt.

Workbook mở lại thành công, số dòng khớp, ô thiếu giữ trống, không có công thức
Excel. Word được kiểm tra cấu trúc A4/TNR12/giãn dòng và hash; chưa duyệt toàn
bộ dàn trang bằng Office. Hai hình tổng hợp mới đã được xem trực quan.

**Chưa có mô hình suy luận chạy trên dữ liệu thật:** bốn ngân hàng vẫn dưới
ngưỡng mẫu của code. Cả 11 nhánh giữ `executed=false`. Không giảm ngưỡng chỉ để
có kết quả. Fixture tổng hợp chỉ là kiểm tra phần mềm.

**H1 chưa mở được:** cả bốn ngân hàng có số tiền chi phí công bố, nhưng nhãn
khoản mục chưa xác lập phạm vi đối tác và mẫu số phù hợp. Không lấy chi phí
chung chia cho tiền gửi khách hàng rồi gọi là chi phí khách hàng. Chưa có lãi
suất thực trả theo nhóm để nhận diện phân rã composition/repricing.

459 dòng raw chưa có ngày công bố được xác minh; register bổ sung còn 423 dòng
chưa có ngày từ alias ngân hàng tương đương. Ngày CMS của kho ACB cũ có dấu hiệu
di chuyển dữ liệu vào tháng 4/2023, nên không dùng làm ngày công bố gốc 2020–2022.

## Việc còn tiếp tục

Mở rộng từng ngân hàng từ inventory, bắt đầu bằng kiểm tra định nghĩa và các
kỳ quanh sự kiện; đồng thời tìm bằng chứng phạm vi chi phí. Phần lượng có thể
tiếp tục thu thập độc lập, nhưng không coi đó là đã giải quyết H1 hoặc tự đổi
câu hỏi đã duyệt. Báo cáo chưa đủ 6.000–8.000 từ và chưa đủ điều kiện nộp.
