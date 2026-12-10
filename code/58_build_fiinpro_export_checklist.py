"""Create a project-specific capture checklist, not a verified FiinPro field map."""
from pathlib import Path
import csv
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = Path(__file__).resolve().parents[1]


def main():
    wb = Workbook()
    wb.remove(wb.active)
    settings = [
        ['Phạm vi', '22 ngân hàng đã chốt; có thể xuất toàn ngành nếu thao tác nhanh hơn, lọc mẫu sau. Agribank tìm theo tên; AGR không phải Agribank.'],
        ['Kỳ chính', '2019Q1–2024Q4, đủ 24 quý; baseline 2020 đặc biệt quan trọng. Không chỉ lấy 2022.'],
        ['Phạm vi BCTC', 'Hợp nhất. Nếu không có, giữ phần thiếu; bản riêng lẻ xuất tệp riêng và ghi rõ.'],
        ['Số dư', 'Cuối từng quý, không lấy TTM. Giữ đơn vị và tên cột gốc.'],
        ['Luồng', 'Ưu tiên quý riêng; nếu chỉ có lũy kế thì xuất nguyên 3M/6M/9M/cả năm, không tự trừ hoặc đổi tên.'],
        ['CASA chính đã duyệt', 'Tổng tiền gửi không kỳ hạn của khách hàng, gồm tiết kiệm không kỳ hạn; không gồm tiền gửi TCTD. Lưu các cấu phần riêng nếu có.'],
        ['Đơn vị', 'Ưu tiên triệu VND nếu có tùy chọn; nếu không, giữ nguyên đơn vị đã ghi nhận. Ô thiếu không thay bằng 0.'],
        ['Không cần dọn file', 'Xuất Excel nguyên trạng; bảng ngang/dọc hoặc nhiều sheet đều được. Agent sẽ chuẩn hóa sau.'],
        ['Thứ tự', 'Số dư không kỳ hạn + tổng tiền gửi + tài sản + dư nợ; chi phí lãi tiền gửi và định nghĩa; sau đó tỷ số/biến bổ sung.'],
        ['Phân rã nếu có', 'Lãi suất thực trả bình quân và số dư bình quân cùng kỳ cho không kỳ hạn và phần tiền gửi khách hàng còn lại. Không thay bằng lãi suất niêm yết.'],
        ['Lưu file', 'Giữ bản Excel gốc, ngày trích, ảnh cấu hình và mô tả trường. Chuyển file về máy cá nhân trước khi hết ca.'],
        ['Nguồn hướng dẫn', 'https://docs.fiinpro.com/cong-cu/tim-kiem-du-lieu/du-lieu-doanh-nghiep'],
        ['Lưu ý tên trường', 'Tên dưới đây là chỉ tiêu cần tìm và từ khóa gợi ý, chưa phải tên trường đã xác minh trong tài khoản FTU.']]
    fields = [
        ['P0','01_So_du','Tổng tiền gửi không kỳ hạn khách hàng','Current/demand/non-term deposits','Tử số CASA chính; hỏi rõ có gồm tiết kiệm không kỳ hạn không.'],
        ['P0 nếu tổng chưa rõ','01_So_du','Tiền gửi tài khoản không kỳ hạn và tiết kiệm không kỳ hạn, tách VND/ngoại tệ nếu có','Current accounts; non-term savings','Giữ cấu phần để cộng khi đầy đủ; không coi phần chưa tách là 0.'],
        ['P0','01_So_du','Tổng tiền gửi khách hàng','Customer deposits','Mẫu số CASA; không dùng tổng gồm cả TCTD.'],
        ['P0','01_So_du','Tổng tài sản','Total assets','Biến quy mô.'],
        ['P0','01_So_du','Dư nợ cho vay khách hàng trước dự phòng','Gross customer loans','Dư nợ gộp để tự tính tỷ lệ; không nhầm số dư thuần sau dự phòng.'],
        ['P0','02_Chi_phi','Chi phí lãi tiền gửi khách hàng nếu có','Interest expense on customer deposits','Ưu tiên cao nhất cho H1; lưu định nghĩa đối tượng và kỳ chi phí.'],
        ['P0','02_Chi_phi','Trả lãi tiền gửi / chi phí lãi tiền gửi tổng','Interest expense on deposits','Xuất kể cả khi chưa rõ có gồm TCTD; giữ nhãn gốc, agent kiểm tra sau.'],
        ['P1','01_So_du','Tiền gửi có kỳ hạn khách hàng, gồm tiết kiệm có kỳ hạn','Term deposits; term savings','Đối chiếu cơ cấu tiền gửi.'],
        ['P1','01_So_du','Tiền gửi của TCTD khác','Deposits from credit institutions','Lấy riêng tiền gửi; không gộp với khoản vay TCTD.'],
        ['P1','01_So_du','Tiền ký quỹ và tiền gửi vốn chuyên dùng, riêng từng khoản','Margin/special-purpose deposits','Đối chiếu tổng; không tự thêm vào tử số CASA.'],
        ['P1','01_So_du','Tiền gửi của doanh nghiệp và tiền gửi cá nhân','Corporate/retail deposits','Kiểm tra cơ cấu người gửi tiền nếu có lịch sử.'],
        ['P1','01_So_du','Vay TCTD khác; vay NHNN; giấy tờ có giá phát hành','Interbank borrowing; SBV borrowing; issued debt','Tách từng khoản, phục vụ đối chiếu phạm vi COF.'],
        ['P1','01_So_du','Nợ chịu lãi và số dư bình quân tương ứng nếu có','Interest-bearing liabilities; average funding','Chỉ dùng khi định nghĩa khớp tử số chi phí.'],
        ['P1','01_So_du','Vốn chủ sở hữu','Total equity','Biến bổ sung.'],
        ['P1','02_Chi_phi','Tổng chi phí lãi và chi phí tương tự','Interest and similar expenses','Dữ liệu dự phòng; không thay cho chi phí lãi tiền gửi khách hàng.'],
        ['P1','02_Chi_phi','Trả lãi tiền vay và trả lãi giấy tờ có giá, tách riêng','Interest on borrowings; issued debt','Đối chiếu phạm vi tổng chi phí huy động.'],
        ['P1','02_Chi_phi','Thu nhập lãi thuần; thu nhập lãi','Net interest income; interest income','Đối chiếu và phân tích bổ sung.'],
        ['P1','03_Ty_so','CASA Ratio','CASA','Giữ tỷ lệ và công thức; dùng đối chiếu, không suy ngược số dư từ tỷ lệ đã làm tròn.'],
        ['P1','03_Ty_so','COF và NIM','Cost of funds; net interest margin','Lưu công thức, mẫu số, cách bình quân, quy đổi năm và quý/TTM; chưa coi COF là chi phí tiền gửi khách hàng.'],
        ['P2','03_Ty_so','LDR; NPL; ROA; CIR','Loan/deposit; NPL; ROA; CIR','Bổ sung nếu xuất nhanh; không đánh đổi thời gian lấy các trường P0.'],
        ['Nếu có','04_Lai_suat_thuc_te','Lãi suất thực trả bình quân không kỳ hạn và nhóm tiền gửi khách hàng còn lại','Realized average deposit rates by bucket','Không dùng lãi suất quảng cáo/cuối quý/trần pháp lý thay thế.'],
        ['Nếu có','04_Lai_suat_thuc_te','Số dư bình quân cùng quý cho hai nhóm trên','Average deposit balances by bucket','Số dư bình quân nguồn công bố, không phải tự thay bằng số cuối quý.']]
    with (ROOT/'data/bank_collection_registry_v4.csv').open(encoding='utf-8-sig',newline='') as stream:
        banks=list(csv.DictReader(stream))
    sheets = [
        ('Cai_dat',['Mục','Yêu cầu'],settings),
        ('Truong_can_lay',['Ưu tiên','Nhóm file gợi ý','Chỉ tiêu cần tìm','Từ khóa gợi ý','Lưu ý'],fields),
        ('22_ngan_hang',['Định danh','Tên ngân hàng','Mã giao dịch'],[[r['bank_code'],r['bank_name'],r['ticker']] for r in banks]),
        ('Metadata',['Cần giữ','Nội dung'],[
            ['Cấu hình xuất','Danh sách ngân hàng, thời gian, đơn vị, hợp nhất/riêng lẻ, quý/lũy kế/TTM. Kiểm tra từng nhóm chỉ tiêu.'],
            ['Định nghĩa CASA','Phạm vi không kỳ hạn và mẫu số; có/không gồm tiết kiệm không kỳ hạn.'],
            ['Định nghĩa chi phí','Khách hàng hay cả TCTD; quý riêng hay lũy kế; tên và mã trường gốc.'],
            ['Công thức COF/NIM','Tử số, mẫu số, cách lấy bình quân và quy đổi theo năm.'],
            ['Phiên bản','Ngày giờ xuất; BCTC kiểm toán/soát xét/điều chỉnh nếu có; nguồn báo cáo hoặc đường dẫn.'],
            ['Không tìm thấy','Ghi trường/ngân hàng/kỳ không có để agent tiếp tục bằng BCTC công khai.']])]
    for name, headers, rows in sheets:
        ws=wb.create_sheet(name);ws.append(headers)
        for row in rows: ws.append(row)
        for cell in ws[1]:
            cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='17365D')
        for row in ws.iter_rows(min_row=2):
            for cell in row: cell.alignment=Alignment(vertical='top',wrap_text=True)
            ws.row_dimensions[row[0].row].height=60
        ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
        for index, column in enumerate(ws.columns):
            ws.column_dimensions[column[0].column_letter].width=22 if index==0 else 55
    path=ROOT/'outputs/data/FiinPro_Export_Checklist_2026-12-05.xlsx'
    wb.save(path)
    check=load_workbook(path)
    assert check['22_ngan_hang'].max_row==23 and check['Truong_can_lay'].max_row==23
    assert not any(c.data_type=='f' for ws in check for row in ws for c in row)
    print(path)


if __name__=='__main__':main()
