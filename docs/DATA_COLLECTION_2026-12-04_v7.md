# Thu thập nguồn cho 22 ngân hàng — 04/12/2026

Đã bổ sung **Agribank và ABBank (ABB)** theo yêu cầu, giữ nguyên 20 ngân hàng trước đó. Danh sách thu thập hiện có **22 ngân hàng**: ACB, BID, CTG, EIB, HDB, LPB, MBB, MSB, NAB, OCB, SSB, SHB, STB, TCB, TPB, VAB, VCB, VIB, VPB, BVB, ABB và AGRB. `AGRB` là định danh nội bộ của Agribank, không phải mã cổ phiếu. Không dùng mã AGR của Agriseco. BVB được sửa tên thành BVBank/Bản Việt, không phải BaoViet Bank; các inventory lịch sử được giữ nguyên.

Phạm vi này áp dụng tiêu chí người nghiên cứu đã xác nhận: ngân hàng thương mại có chi nhánh vẫn được giữ dù cung cấp ứng dụng số, bao gồm TPBank. Timo, Cake và các thương hiệu thuần số không được tính thành ngân hàng độc lập. Việc đưa vào danh sách thu thập chưa phải quyết định đưa vào mẫu hồi quy cuối cùng. Không gán nhóm quy mô hay tỷ trọng khách hàng bằng suy đoán; sẽ phân nhóm theo số liệu cùng thời điểm khi có dữ liệu so sánh được.

## Đã thực hiện

- Lưu registry mới tại `data/bank_collection_registry_v4.csv` và bảng kiểm tra 528 vị trí ngân hàng/quý: 22 ngân hàng × 24 quý, từ 2019Q1 đến 2024Q4.
- Lấy và lưu phản hồi danh mục công khai cho 21 mã giao dịch × sáu năm, gồm 1.468 phiên bản báo cáo. Đây là danh mục từ CafeF, được ghi rõ là nguồn lưu bản công bố của doanh nghiệp, không phải website ngân hàng. Các bản chính thức đã tải từ trước được ưu tiên tái sử dụng.
- Tải hoặc tái sử dụng **504 báo cáo được chọn cho 21 ngân hàng có mã giao dịch**, mỗi ngân hàng 24 kỳ. VIB 2024Q3 không có trong phản hồi danh mục CafeF đã lấy; đã bổ sung bản công bố trên Vietstock, lưu URL và nguồn riêng.
- Với Agribank, duyệt các trang danh mục BCTC chính thức và hồ sơ chào bán trái phiếu, ghi nhận **30 phiên bản/đường dẫn**, chọn và tải **13 báo cáo**: 2019Q2/Q4, 2020Q2/Q4, 2021Q2/Q4, 2022Q2/Q4, 2023Q2/Q4, 2024Q1/Q2/Q4. Còn **11 kỳ chưa tìm thấy** trong các nguồn đã duyệt; không kết luận ngân hàng không công bố ở nơi khác.
- Riêng ABBank có **24 báo cáo được chọn cho 2019–2024**, tải từ nguồn lưu bản công bố và còn chờ kiểm tra nội dung/đối soát nguồn chính thức.

Như vậy có **517 báo cáo được chọn đã tải hoặc tái sử dụng**, tương ứng 517/528 vị trí cần tìm tài liệu. Toàn thư mục raw hiện có **565 PDF tài chính**, gồm cả các phiên bản đã thu thập trước đó; không cộng số PDF này thành số quan sát thống kê. Bản Excel `outputs/data/CASA_22_Bank_Source_Collection_v1.xlsx` có registry, tổng hợp theo ngân hàng, coverage từng kỳ, nguồn đã tải và các phiên bản Agribank.

Queue nguồn mới `data/source_queue_v5.csv` giữ 1.696 ứng viên/phiên bản, gồm cả nguồn cũ: 96 `PARTIAL_SCOPE_UNRESOLVED`, 469 `REPORT_FOUND_NOTE_PENDING`, 1.100 `PENDING` và 31 `UNAVAILABLE_AT_LISTED_URL` từ các lần thử nguồn trước. Các phiên bản chưa tải không bị coi là kỳ thiếu nếu đã chọn và tải được phiên bản khác cho cùng kỳ. Queue v4 được giữ nguyên.

## Kiểm tra và giới hạn

`code/51_review_expanded_collection.py` kiểm tra tính duy nhất ngân hàng × kỳ, SHA-256 của các PDF được chọn so với metadata, đầu tệp PDF, số trang đã ghi nhận, định danh Agribank/ABB/BVB, đọc lại workbook và bảo toàn panel chính. Kết quả lưu tại `qa/results/public_22_source_collection_v1.json`. Chưa kiểm tra trực quan toàn bộ workbook.

**Đây là mở rộng bộ tài liệu nguồn, chưa phải panel 22 ngân hàng đã làm sạch.** Đợt này chưa bổ sung giá trị đã đối chiếu ảnh/trang vào panel. Các nhãn hợp nhất/riêng lẻ, kiểm toán/soát xét trên danh mục chỉ là ứng viên để kiểm tra. Một số PDF Agribank có thể gộp báo cáo riêng lẻ và hợp nhất; phải chọn đúng phần trước khi trích số. Ngày công bố chưa xác minh được để trống hoặc ghi rõ là ngày ứng viên trên danh mục.

Báo cáo năm được gắn kỳ cuối Q4 để tìm số dư cuối năm; **chi phí cả năm không phải chi phí riêng Q4**. Báo cáo giữa niên độ cũng không tự chứng minh luồng chi phí là quý riêng. Các phạm vi tiền gửi, tiền gửi không kỳ hạn, tiết kiệm không kỳ hạn và chi phí lãi phải tiếp tục đối chiếu thuyết minh.

Panel dùng cho mô hình vẫn **80 dòng / bốn ngân hàng**, MD5 `759b8705b0e2000149f8e1a4242d05c6`. Các kết quả hồi quy thăm dò và bản Word/PDF v9 chưa thay đổi. Các bộ giá trị đã kiểm tra HDB/EIB vẫn giữ riêng như báo cáo v6. Chưa có kết quả thực nghiệm cho Agribank hoặc ABBank.

## Việc tiếp theo

Trích và kiểm tra các trường cần thiết từ bộ báo cáo đã tải, ưu tiên baseline 2020 và các quý quanh 2022Q2–Q3, rồi mở rộng chuỗi có định nghĩa nhất quán. Giữ tách dữ liệu đọc máy chưa kiểm chứng với dữ liệu đã đối chiếu. Khi có FiinPro, đối soát từng ngân hàng/kỳ/phạm vi/đơn vị; không mặc định dữ liệu từ nhà cung cấp đã giải quyết được phạm vi chi phí lãi tiền gửi. Với Agribank, tiếp tục tìm 11 kỳ thiếu và chỉ đưa vào hồi quy nào có dữ liệu đáp ứng thiết kế.

Mã tái lập: `code/49_collect_expanded_sample.py`, `code/50_collect_agribank_sources.py`, `code/51_review_expanded_collection.py`. Các PDF và phản hồi danh mục được giữ nguyên byte, kèm metadata/hash. Không đăng nhập FiinPro, không dùng thông tin cá nhân và không push Git remote trong đợt này.
