# Thu thập và đối soát dữ liệu — 07/12/2026

## Bổ sung theo yêu cầu gọi AGY tìm nốt dữ liệu

Bản hiện hành là `outputs/submission/Group2_Phase2_Package_20261207_v4.zip`,
bài v15: 30 trang, 6.761 từ nội dung, 7 bảng, 3 hình; R run
`outputs/submission/20261207T165620Z`, frozen input
`data/processed/vendor/submission_20261207T165601055181Z`.

- Đã gọi AGY CLI thật với nhiệm vụ đọc nguồn TCB/MBB/VPB/VCB và tìm lãi suất
  thực trả theo nhóm. Giữ giới hạn240s và một lượt text-only60s; kết quả là
  báo cáo một phần, không coi toàn bộ bốn ngân hàng đã được rà hết.
- AGY xác định cảnh báo không tương đương phạm vi giữa VCB6M và9M2022.
  Phép trừ8.500.175 triệu trước đó bị loại khỏi dữ liệu chi phí có thể sử dụng,
  giữ nguyên raw và nhật ký; chỉ còn133 dòng chi phí quý trong collection.
  Main COF TTM và các kết quả hồi quy chính không đổi.
- STB2022H1/2023H1/2024H1 có nhãn chi phí bao gồm khách hàng và các TCTD khác,
  cùng số dư tiền gửi tương ứng tách khỏi tiền vay. 33 giá trị raw được lưu;
  chi phí kế toán6M quy năm lần lượt3,6031%,6,3710%,3,9826%. Đây không phải
  realized demand/term rates hay quarterly customer-only rates. TableS1 và
  mục5.5 trình bày minh họa này, không dùng ba quan sát làm kiểm định nhân quả.
- Gói gồm báo cáo AGY, nguồn/trang/note của ba case, script R tái tính200×chi
  phí6M/bình quân số dư đầu-cuối kỳ, CSV và sheetExcel Matched_scope_6M.
- Chưa quan sát được realized rates theo loại tiền gửi trong các trang VCB
  đã kiểm tra. Không suy ra kết luận không có dữ liệu ở tất cả các nguồn.

Các mốc v3/v2 bên dưới được giữ làm lịch sử.

## Chốt bản nộp theo dữ liệu hiện có

Theo chỉ đạo mới của người nghiên cứu: hoàn thiện bài trong ngày 07/12 để nộp
trước hạn tối 08/12; dùng dữ liệu đã có và không mở rộng thu thập trước khi
hoàn thành bài. Đây là thay đổi ưu tiên trực tiếp, thay cho lịch 14/12 trước đó.

- Gói nộp: `outputs/submission/Group2_Phase2_Package_20261207_v3.zip`.
- Bài Word/PDF v13, 28 trang, 6.507 từ nội dung, 6 bảng và 3 hình; đã kiểm tra
  bản render. Không còn là draft chờ kết quả. Chưa nộp LMS/email thay người dùng.
- Đóng băng dữ liệu ở `data/processed/vendor/submission_20261207T163757275777Z`:
  20 ngân hàng, 320 quan sát 2021–2024; VAB không đủ baseline, Agribank loại theo
  chỉ đạo. Main input giữ 504 dòng gồm năm hỗ trợ và ngân hàng ngoài mẫu.
- R đã thực thi 60 fits, gồm 3 mô hình outcome và 40 leave-one-bank-out fits;
  wild-cluster bootstrap 9.999 lượt cho tương tác chính. Kết quả tại
  `outputs/submission/20261207T163835Z`. Không tuyên bố Stata đã chạy.
- Kết quả H1 proxy: hệ số tightening +0,0881 điểm phần trăm cho 10 điểm CASA
  baseline, wild p=0,318; H2 log số dư: +0,0250, wild p=0,424. Không có bằng
  chứng rõ cho dự đoán bảo vệ chi phí/giữ số dư. Cost pretrend p=0,0078.
- COF TTM RT0287 là proxy chi phí vốn, không đổi tên thành customer-only rate
  theo quý. NB121 là số dư không kỳ hạn do nhà cung cấp báo cáo, không khẳng
  định đã đồng nhất toàn bộ savings-inclusive CASA. Các giới hạn được viết rõ.
- Bổ sung song song: 10 Q4 CTG/MSB/SSB và 14 flows NAB/MSB/STB từ agent Codex,
  cùng 5 quý OCB từ ảnh gốc. Sau khi nhập thêm 8 quý BID từ Antigravity,
  frozen collection có 134 dòng chi phí quý, vẫn giữ nhãn phạm vi chi phí.
- Đã cài/chạy Antigravity CLI 1.5.25 qua `agy`; nhận ACK thật. Xuất CSV trong
  headless bị quyền command chặn; không chạy lại lệnh bị chặn hay bỏ qua quyền.
  Nhánh text-only trả 8 quý BID 2023–2024; parent lưu báo cáo và nhập audit với
  kiểm tra hash/phép trừ. Không đọc lại toàn bộ BCTC. Các số chi phí bổ sung
  này không được đổi thành customer-only rate hoặc đưa vào outcome TTM.
- Sửa 7 ô secondary NAB đã bị chia đơn vị hai lần bằng số đọc trực tiếp từ
  BCTC hợp nhất 2020Q3,2021Q2,2022Q3. Raw cũ và gói v2 được bảo toàn. Hệ số
  tightening trong sensitivity có controls nay là +0,0893 cho COF TTM(p=0,189)
  và +0,0194 cho log số dư(p=0,545). Ba mô hình baseline không đổi.
- Thêm 1.600 liên kết trực tiếp tới ô Excel nguồn của 20 ngân hàng 2020–2024,
  từ điển đủ 24 trường, bảng độ phủ và kiểm tra dependency/trình chạy Windows.
  Thống kê exposure trong Table1 dùng 20 giá trị bank-level, không dùng 320
  bản lặp để tính SD; các thống kê outcome vẫn dựa trên 320 quan sát.
- Gói ZIP 393 file, khoảng 7,66 MB; giải nén sang thư mục riêng và chạy R từ
  chính các file trong gói thành công. Sáu CSV kết quả khớp từng byte, với thư
  viện R đã cài của máy. Chưa kiểm thử cài dependency trên máy hoàn toàn mới.

Các mục dưới là lịch sử thu thập trước khi chốt bài, không phải trạng thái hiện hành.

## Cập nhật mới nhất: hoàn thành đợt bổ sung số dư

Bảng hiện hành: `outputs/vendor_intake/20261207T094801784113Z/CASA_21_Bank_Collected_Data_v2.xlsx`.
Các phần dưới ghi lại đợt thu thập trước; dùng số liệu cập nhật tại mục này để đánh giá hiện trạng.

- Mẫu thu thập 21 ngân hàng, không có Agribank, 2019Q1–2024Q4: 504 lượt ngân hàng–quý.
- Đã lưu thêm 485 trang bảng tài chính công khai từ CafeF; mỗi trang có URL,
  hash, thời điểm tải và tiêu đề kỳ thực tế. Không suy kỳ quan sát từ URL yêu cầu.
- Cả bốn số dư (tổng tài sản, tiền gửi khách hàng, dư nợ cho vay gộp, tiền gửi
  của TCTD khác) đều có giá trị báo cáo cho 504/504 kỳ khi kết hợp PDF và bảng
  công khai. Đây là mức bao phủ **thu thập**, chưa phải 504 kỳ đã xác minh hoàn toàn.
- Số ô đối soát nguồn PDF lần lượt: tiền gửi khách hàng 359, tổng tài sản 348,
  dư nợ gộp 297, tiền gửi TCTD 128. Ba ô trong nhóm này còn cần chứng minh phạm
  vi tương đương giữa báo cáo ngân hàng đơn lẻ và hợp nhất (LPB 2024Q2: hai ô;
  TPB 2019Q1: một ô). Các ô đối soát tự động và đọc trực tiếp có nhãn riêng.
- Ghi thêm 57 ô số dư đã đọc từ ảnh gốc; raw và số chuẩn hóa lưu riêng trong
  `balance_completion_20261207_v1.csv` và `public_scale_outlier_review_20261207_v1.csv`.
  Giá trị MBB 2019Q1/Q3 là tổng các thành phần tiền gửi ghi rõ trong nguồn,
  không bao gồm tiền vay TCTD. Không nội suy hay điền số 0.
- ABB có bộ 20 quý 2020–2024 về tổng không kỳ hạn và tiền gửi khách hàng,
  gồm 148 giá trị đọc trực tiếp. Phần cộng thành phần được ghi rõ. Bản nhập
  nhầm ABB 2024Q2 được giữ ở raw, bản processed đưa vào quarantine; bản đúng
  có hậu tố `corrected_v2` và nhật ký thay thế.
- Thay nguồn MSB 2024Q1 đã chọn nhầm báo cáo riêng lẻ bằng bản hợp nhất 58
  trang. Ảnh PDF trang 6–7 xác nhận phạm vi và bốn số dư. Danh mục lựa chọn
  mới là `data/public_21_selected_reports_v2.csv`; nguồn cũ được giữ nguyên.
  Loại số chi phí lấy từ nguồn riêng lẻ này khỏi bảng kết hợp mới.
- Sửa lỗi nhập cũ ACB 2023Q3: tiền gửi khách hàng là **445.499.845 triệu đồng**,
  không phải 445.989.845. Ảnh BCTC chính thức trang PDF 19, trang in 17, note
  10 xác nhận. Đây là lỗi nhập trước đây, không phải lỗi toàn bộ FiinPro.
  Bảng v6 cũ được giữ nguyên làm bằng chứng; bảng thu thập mới dùng số đúng.
- Cách ly 110 giá trị nguồn tổng hợp do lệch nguồn PDF hoặc sai thang đo.
  Một số ô BID/CTG có thêm nhiều nhóm số 0 trong HTML; không tự chia hệ số
  để biến thành số được gọi là quan sát. Đọc số độc lập từ BCTC để thay vào.
- Có 100 giá trị chi phí lãi tiền gửi theo quý từ các đầu vào đã kiểm tra mức
  độ khác nhau. Còn 404 kỳ chưa có số quý đủ bằng chứng. Phạm vi customer-only
  của 100 giá trị cũng chưa được chốt; không coi chúng là 100 quan sát đã đủ
  điều kiện hồi quy chính. Xem sheet `Expense_queue` cho từng kỳ. Trong
  giai đoạn chính 2021–2024 có 92/336 giá trị quý. ABB 2022Q4 vừa bổ sung:
  3.831.132 triệu đồng cả năm trừ 2.542.335 triệu đồng 9 tháng bằng 1.288.797
  triệu đồng riêng Q4; note 27 trang PDF 61, trang in 59 xác nhận số năm.
  Cả nguồn và phép trừ được giữ riêng; phạm vi đối tượng tiền gửi vẫn unknown.
- Bảng kết hợp tiếp tục giữ riêng dữ liệu FiinPro và nguồn tổng hợp chưa nêu
  rõ phạm vi/đơn vị. COF TTM không được đổi tên thành chi phí lãi tiền gửi
  khách hàng trong quý. Không đảo tỷ số để tạo số dư được gọi là báo cáo.
- Đã chạy 15 kiểm tra Python: đạt toàn bộ, gồm tính duy nhất của panel,
  số dư hợp lý, hash PDF/ảnh, đơn vị VND/triệu VND, sáu workbook FiinPro gốc
  không đổi, cộng thành phần MBB, sửa nguồn MSB, lỗi ACB và cách ly số tổng hợp.
  Chưa chạy hồi quy mới trong đợt thu thập này.

Các thiếu hụt còn thực chất: chi phí lãi tiền gửi từng quý và phạm vi đối
tượng gửi tiền, một số kỳ CASA không có thuyết minh chi tiết, ngày công bố
chưa xác minh, và chứng cứ phạm vi các số lấy từ nguồn tổng hợp. Không thể
gọi bộ dữ liệu hoặc toàn bộ bài đã hoàn thành 100% chỉ từ việc số dư đủ ô.

## Quyết định và phạm vi

Theo chỉ đạo trực tiếp của người nghiên cứu, loại Agribank khỏi mẫu. Mẫu thu
thập còn 21 ngân hàng; xem `SAMPLE_DECISION_2026-12-07.md` và danh mục
`data/bank_collection_registry_v5.csv`. Không xóa báo cáo Agribank đã lưu.
Không thay đề tài, cửa sổ sự kiện, baseline 2020 hoặc định nghĩa CASA đã duyệt.

## Công việc đã thực hiện

- Đọc toàn bộ sáu workbook FiinPro, giữ bản sao nguyên trạng và hash từng file.
  Ba bảng (14), (15), (16) trùng dữ liệu. Có 15.410 ô chỉ tiêu được ghi nhận
  trong audit, bao gồm dữ liệu ngoài mẫu và các bản lặp; đây không phải số
  quan sát độc lập. Không đổi file người nghiên cứu cung cấp.
- Lập bảng staging 21 × 24 = 504 vị trí ngân hàng–quý, không có AGRB. Có 494
  số dư không kỳ hạn, 500 giá trị chi phí vốn TTM, 489 tỷ suất CASA sau khi
  cách ly 11 ô CASA bằng 0. Giữ các ô 0 trong audit gốc; không coi là số thật
  hay tự sửa nguyên nhân. Không đảo tỷ số để tạo số dư được gọi là báo cáo.
- Bổ sung 1.102 trang có tọa độ chữ từ PDF native và xử lý phần hình học trang
  đầu còn thiếu của 115 báo cáo; hoàn tất 115/115, không có lỗi OCR được ghi
  nhận. Kết quả đọc máy vẫn cần kiểm tra nội dung.
- Rà 504 báo cáo theo danh mục đã lưu. Có 2.668 ô ứng viên; 241 cặp tổng tài
  sản–tiền gửi khách hàng có tỷ số khớp FiinPro trong sai số làm tròn. Chưa
  chuyển các ô này thành dữ liệu đã xác minh. Chỉ tiêu chi phí đọc máy có thể
  trùng nhãn với bảng bên liên quan, nên không tự coi mọi ứng viên là tổng
  chi phí lãi của ngân hàng.
- Đọc trực tiếp ảnh trang gốc và ghi thêm 51 giá trị từ 11 nhóm trang của ABB,
  CTG, SSB, VCB và VAB. Kiểm tra tổng các khoản chi phí bằng tổng báo cáo ở cả
  tám bảng chi phí được đọc. Các ngày công bố chưa có bằng chứng vẫn để trống.
- Tính bốn dòng chi phí lãi tiền gửi riêng Q3/2022 từ 9M trừ 6M cùng năm;
  giữ nguyên số lũy kế và hai nguồn đầu vào. Phạm vi đối tượng tiền gửi còn
  được ghi là unknown, chưa coi là customer-only.

| Ngân hàng | 6M YTD | 9M YTD | Q3 riêng = 9M − 6M |
|---|---:|---:|---:|
| ABB | 1.564.188 | 2.542.335 | 978.147 |
| CTG | 21.739.446 | 33.551.300 | 11.811.854 |
| SSB | 2.822.782 | 4.567.742 | 1.744.960 |
| VCB | 14.507.925 | 23.008.100 | 8.500.175 |

Đơn vị: triệu VND. Đây là kết quả kế toán từ số gốc được đọc, không phải
kết quả hồi quy. ABB Q3 note ghi “kỳ này”; tổng chi phí 2.946.537 khớp cột
lũy kế trên PDF trang 6, không phải cột quý riêng 1.129.763.

## Lỗi được xác minh: VAB 2021Q1

Nguồn: `VAB_2021Q1_MIRROR_14874b9e6017`, BCTC do ngân hàng công bố được lưu
trên máy chủ bản sao công bố thông tin. Bảo toàn URL và hash trong metadata.

- FiinPro workbook (19) báo CASA bằng 0; workbook (14) báo số dư không kỳ hạn
  3.049.298 triệu VND. Không thể dùng ô CASA 0 như số liệu đã xác minh.
- PDF trang 23, trang in 13, thuyết minh 16: tiền gửi không kỳ hạn VND
  2.921.074 và vàng/ngoại tệ 128.224; tổng quan sát được 3.049.298.
- PDF trang 2, bảng cân đối: tiền gửi khách hàng 63.000.381. Tổng các thành
  phần trong thuyết minh cũng bằng 63.000.381, nhưng số tổng **in** trong
  thuyết minh là 63.001.381, lệch 1.000 triệu VND. Lỗi này nằm trong tài liệu
  báo cáo gốc, không thể quy cho FiinPro. Không sửa giá trị in ở raw.
- CASA tính từ các thành phần không kỳ hạn và tổng tiền gửi trên bảng cân
  đối khoảng 4,84%. Giữ là giá trị đối soát có ghi nguồn; chưa tự đưa VAB vào
  mẫu chính vì thiếu baseline và có chênh lệch nội bộ báo cáo.
- Tiêu đề thuyết minh ghi “hợp nhất”, nhưng mã mẫu góc trên có “RL”. Giữ
  dấu vết mâu thuẫn, không suy đoán rằng toàn bộ bảng là riêng lẻ hoặc hợp nhất
  chỉ dựa trên mã mẫu.

Điều này không chứng minh toàn bộ FiinPro sai. Kiểm tra trước đó ở 13 ngân
hàng cuối năm 2022 cho thấy CASA khớp số dư không kỳ hạn / tổng tiền gửi sau
làm tròn. Mỗi kết quả chỉ xác nhận phạm vi đã kiểm tra.

## File và kiểm tra

- Scripts `code/60_...py` đến `code/66_...py` ghi nhận quy trình lần này.
- Raw trích tay mới: `data/raw/extracts/*gap_review*_transcription_v1.csv`.
- Dòng Q3 đã tính: `data/processed/public_gap_verified_flows_20261207_v1.csv`.
- Audit VAB và kỳ tính: `data/processed/public_gap_visual_review_audit_20261207_v1.json`.
- Gói Excel tổng hợp (có dữ liệu vendor, chỉ lưu local):
  `outputs/vendor_intake/20261207T083521753603Z/CASA_21_Bank_Data_Review_2026-12-07.xlsx`.
- Các file vendor và đầu ra đối soát chứa tỷ số vendor được Git-ignore.
  Không push hoặc phát hành dữ liệu FiinPro.

Chạy kiểm tra trích bảng hiện có: 4/4 tests pass. Kiểm tra tính duy nhất 504
khóa, loại AGRB, hash sáu workbook gốc, tổng chi phí, đầu vào flow và việc
mở lại workbook đầu ra. Chưa chạy mô hình mới hay đổi panel v6.

## Những việc chưa hoàn tất

Mẫu 21 ngân hàng chưa có đủ bộ biến đã xác minh cho 504 quý. 241 cặp đọc máy
khớp tỷ số vẫn cần kiểm tra trang nguồn; các quý còn lại cần trích/đối soát
thêm. CASA rộng, phạm vi chi phí tiền gửi và quý riêng/lũy kế chưa được xác
minh đồng nhất trên toàn mẫu. Không có lãi suất thực nhận theo từng loại tiền
gửi nên chưa xác định được phân rã composition/repricing. Không trình bày dữ
liệu staging như panel đã hoàn thiện, và không viết kết quả nghiên cứu từ đó.
