# Bản ghi nhớ thẩm định khả thi tìm kiếm dữ liệu bổ sung lần cuối (CASA: Cơ cấu so với định giá lại)

- **Ngày thực hiện:** 2026-12-09
- **Mô hình thực hiện:** Gemini 4 Neon (Medium)
- **Mục tiêu có giới hạn:** Kiểm tra xem có tìm thấy nguồn dữ liệu tải xuống được và đủ điều kiện lập bảng đa ngân hàng quanh `2022Q2–2022Q3` cho: (1) lãi suất thực tế hoặc chi phí lãi thực tế tách riêng theo tiền gửi khách hàng **không kỳ hạn (CASA)** và **có kỳ hạn**; (2) số dư bình quân tương thích; và (3) tổng chi phí lãi tiền gửi **xác nhận rõ chỉ gồm khách hàng (customer-only)**. Không thay đổi bản thảo, mã nguồn, dữ liệu gốc hay gói nộp v6.
- **Quyết định:** **STOP — Giữ nguyên và nộp gói nghiên cứu v6 hiện hành.** Quyết định dừng dựa trên việc **chưa tìm thấy bộ dữ liệu tải được và đủ điều kiện lập bảng đa ngân hàng trong phạm vi lượt tìm có giới hạn này** (không khẳng định tuyệt đối rằng dữ liệu đó không tồn tại ở bất kỳ nguồn nội bộ hoặc bản quyền nào khác).

---

## 1. Kế thừa kiểm toán nội bộ đã mở trực tiếp (tránh trùng lặp)

Từ `outputs/submission/agy_new_fiinpro_20261208/audit_20bank_expense_scope_and_savings.csv`, `CONTEXT/FACT_CHECK_AND_CONFLICTS.md` và hai tệp FiinPro đã trích xuất (`fiinpro/New folder/FiinProX_DE_Doanh_nghiep_20261208 (6).xlsx`, `(7).xlsx`):
- **`[ĐÃ MỞ TRỰC TIẾP]`** Trong các tài liệu BCTC và bản trích xuất FiinPro đã kiểm tra của 20 ngân hàng chính, **chưa xác minh được** ngân hàng nào công bố chi phí lãi tiền gửi theo quý tách riêng **chỉ gồm khách hàng (customer-only)** hay tách riêng **không kỳ hạn so với có kỳ hạn**.
- **`[ĐÃ MỞ TRỰC TIẾP]`** 19/20 ngân hàng trong tập hồ sơ đã kiểm tra dùng nhãn chung (`Trả lãi tiền gửi` / `Chi phí lãi tiền gửi` / `Interest expenses for deposits`), chưa rõ phạm vi đối tác; riêng VCB thay đổi nhãn mục giữa B05a soát xét `2022Q2` và B05 tự lập `2022Q3`. Chỉ **STB** ghi rõ phạm vi **toàn bộ tiền gửi (khách hàng + TCTD khác)** trong các báo cáo bán niên soát xét và kiểm toán năm `2020–2024` đã kiểm tra (không phải customer-only và không tách theo kỳ hạn).

---

## 2. Kết quả rà soát có giới hạn (phân tách rõ bằng chứng đã mở trực tiếp vs đầu mối tìm kiếm web)

| Nhóm nguồn / Đầu mối | Nguồn cụ thể hoặc đầu mối tìm kiếm | Mức độ bằng chứng | Phạm vi & Kỳ | Ghi chú bối cảnh & Kết luận khả dụng |
| --- | --- | --- | --- | --- |
| **1. Báo cáo thường niên VCB 2024** | `https://www.vietcombank.com.vn/-/media/Project/VCB-Sites/VCB/Nha-Dau-tu/Files/BC-dinh-ky/BC-thuong-nien/2024/EN_VCB-Annual-Report-2024_Full_250426_FN_compressed.pdf` (PDF page index `87`, trang in `174–175`) + đối chiếu `outputs/ocr_page_cache/VCB_2024Q4_MIRROR_c1545d996db9/page_057_layout_v1.json` & FiinPro `NB151` | **`[ĐÃ MỞ TRỰC TIẾP]`** (bên kiểm tra chính mở trực tiếp PDF VCB trang in `174–175`; đối chiếu khớp OCR trang 57 & FiinPro `NB151` trong dự án) | VCB tại 31/12/2023 & 31/12/2024 | Con số `13,096,349` (2024) và `18,776,726` (2023) là **tồn kho lãi phải trả (accrued interest payable — STOCK)** trên Bảng cân đối kế toán (Thuyết minh 21(a)), **không phải** dòng chi phí lãi cả năm (`NB151` của VCB là `36,034,158` và `52,314,736` triệu VND). Không dùng thay cho chi phí lãi phát sinh. |
| **2. Dữ liệu FiinPro đã cung cấp** | `fiinpro/New folder/FiinProX_DE_Doanh_nghiep_20261208 (6).xlsx` & `(7).xlsx` | **`[ĐÃ MỞ TRỰC TIẾP]`** | 20 ngân hàng chính, `2019Q1–2024Q4` | Cung cấp `NB121–NB125`, `NB151` (nhãn chung), `COF`; chưa có trường chi phí lãi khách hàng tách riêng theo không kỳ hạn/có kỳ hạn hoặc số dư bình quân ngày theo kỳ hạn. |
| **3. Niên giám tóm tắt Cục Thống kê (NSO 2024)** | `https://www.nso.gov.vn/wp-content/uploads/2026/01/Nien-giam-tom-tat-2024.pdf` | **`[ĐẦU MỐI TÌM KIẾM WEB — CHƯA MỞ TOÀN VĂN PDF]`** | Tổng hợp vĩ mô theo năm | Đầu mối cho thấy chỉ tiêu lãi suất tiền gửi bình quân là số liệu tổng hợp cấp hệ thống theo năm; không thay thế được bảng dữ liệu từng ngân hàng theo quý (`bank-quarter`). |
| **4. Biểu mẫu VAS (TT 49/2014 & TT 27/2021) & Pillar 3 (TT 41/2016)** | Đầu mối tìm kiếm trên `chinhphu.vn`, `luatvietnam.vn`, `thuvienphapluat.vn`, `div.gov.vn` | **`[ĐẦU MỐI TÌM KIẾM WEB — CHƯA MỞ TOÀN VĂN VĂN BẢN]`** | Khung trình bày BCTC & báo cáo rủi ro | Các trích đoạn tìm kiếm chỉ nêu cấu trúc mục chung (`Trả lãi tiền gửi`, `Trả lãi tiền vay`, `Phát hành giấy tờ có giá`) và bảng khe hở định giá lại (repricing gap); không tìm thấy bảng công bố công khai lãi suất thực tế theo nhóm không kỳ hạn/có kỳ hạn của đa ngân hàng. |
| **5. IFRS & Tài liệu IR ngân hàng** | Đầu mối tìm kiếm trên `techcombank.com`, `ocb.com.vn`, `bidv.com.vn` (đối chiếu riêng `TCB_2024Q4_OFFICIAL_ARCHIVE` trang 62 đã mở trực tiếp) | **`[ĐẦU MỐI TÌM KIẾM WEB]`** (trừ trang 62 TCB đã mở trực tiếp) | Chủ yếu cấp năm (IFRS TCB `2022–2023`) hoặc IR tổng hợp | Trích đoạn IFRS của TCB vẫn trình bày gộp `Interest expenses for deposits` (`9,212,164` năm 2022; `18,324,288` năm 2023). Tài liệu IR nêu COF tổng thể, CASA hoặc lãi suất niêm yết; một số trích đoạn nhắc chi phí lãi tiền gửi không kỳ hạn thường thuộc thuyết minh **giao dịch bên liên quan (related-party transactions)**. |
| **6. Thống kê NHNN (SBV) & IMF (IFS/FSI)** | Đầu mối tìm kiếm trên `sbv.gov.vn`, `imf.org`, `worldbank.org`, `baochinhphu.vn`, `vneconomy.vn` | **`[ĐẦU MỐI TÌM KIẾM WEB — CHƯA MỞ TOÀN VĂN]`** | Cấp hệ thống / quốc gia | Năm 2022 các trích đoạn công khai chủ yếu là quyết định trần lãi suất (`1607/QĐ-NHNN`, `1812/QĐ-NHNN`); IMF IFS/FSI là chỉ tiêu tổng hợp cấp hệ thống. Chưa tìm thấy chuỗi lãi suất thực tế cấp từng ngân hàng theo quý giai đoạn `2022Q2–Q3`. |
| **7. Nền tảng thương mại khác (ví dụ WiChart)** | Đầu mối tìm kiếm web chung (`fiinpro.com` v.v.) | **`[CHƯA TRUY CẬP / CHƯA XÁC THỰC]`** | Không kiểm tra trực tiếp | Không đăng nhập hay trích xuất thử các nền tảng thương mại ngoài các tệp FiinPro đã có sẵn; không kết luận về nội dung bên trong các hệ thống chưa truy cập. |

---

## 3. Kết luận và khuyến nghị: **STOP**

1. **Cơ sở dừng:** Trong phạm vi lượt tìm kiếm có giới hạn này, **chưa tìm thấy bộ dữ liệu tải được và đủ điều kiện** (công khai hoặc từ các bản xuất FiinPro hiện có) để lập bảng đa ngân hàng theo quý quanh `2022Q2–2022Q3` nhằm tách biệt hiệu ứng cơ cấu CASA và hiệu ứng định giá lại theo kỳ hạn.
2. **Tránh sai sót đo lường:** Đã loại trừ rõ các bẫy thay thế không hợp lệ (lãi suất trần/niêm yết, repricing gap, số liệu tổng hợp năm của NSO/IMF, thuyết minh giao dịch bên liên quan, và đặc biệt là khoản mục tồn kho *accrued interest payable* `13,096,349` / `18,776,726` triệu VND trong Báo cáo thường niên VCB 2024).
3. **Hành động:** **STOP** tìm kiếm dữ liệu mới và **nộp gói nghiên cứu v6 hiện hành** với ranh giới nhận diện dữ liệu minh bạch như đã hoàn thiện.
