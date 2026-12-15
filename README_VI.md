# Bản sửa Phase 2 - Vũ Đức Huy

Bản hiện hành ngày 15/12/2026 nằm trong [deliverables/2026-12-15-revised](deliverables/2026-12-15-revised). Đây là bài cá nhân; tác giả xác nhận không có thành viên khác cung cấp hay cùng thu thập dữ liệu.

Đã sửa theo nhận xét của thầy: tiêu chí loại Agribank dựa trên thiếu dữ liệu, ba giai đoạn lãi suất riêng, chi phí quý làm biến kết quả chính, kiểm tra quy mô và sở hữu, loại các ngân hàng nhà nước chi phối, Holm và kiểm định trực tiếp Hike trừ Adjust. [Bảng đối chiếu nhận xét](docs/JOINT_REVISION_20261215.md).

PDF 38 trang, Word 39 trang; phần chính 6.958 từ, cộng bìa 7.013 từ. Giữ thiết kế Fin-1, khung bìa và disclosure đã duyệt. Các kết quả vẫn không cho phép kết luận nhân quả hoặc phân rã cơ cấu và tái định giá.

Đã chạy R thực tế, 26 kiểm định wild bootstrap với 9.999 lần mỗi kiểm định. Chạy lại từ ZIP giải nén thành công, tám CSV chính khớp từng byte. Kết quả tổng hợp ở `results/revision_20261215_v2`; kiểm tra ở `verification/revision_20261215_v2`.

Gói nộp riêng trên máy gồm PDF, Word, Excel và ZIP tái lập; không có slide, LaTeX hay tài liệu học. Dữ liệu FiinPro có giấy phép và panel từng ngân hàng/quý không công khai trên Git. Muốn chạy lại toàn bộ cần đầu vào được cấp quyền hợp lệ.

Slide và tài liệu học ngày 10/12 được giữ làm bản cũ, chưa cập nhật kết quả mới. Chưa nộp LMS hay gửi email.

Bản chốt bổ sung diễn giải tương tác quy mô/sở hữu, ba placebo từ R15, bootstrap đủ ba giai đoạn cho mẫu 16 ngân hàng, sửa nhãn Hình 2 và phân biệt đầu vào 480 dòng với đầu ra 320 dòng.
