"""Map the actual user-supplied FiinPro indicator catalog, without credentials.

Preserve only the JSON response body, not the email wrapper. Licensed metadata
and outputs stay in the existing Git-excluded vendor intake directories.
This is field discovery, not validation of financial observations or definitions.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import csv
import hashlib
import json

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    '01_So_du': [3392,3446,3404,3444,3769,3770,3771,3772,3773],
    '02_Chi_phi_ty_so': [3799,3800,3801,3495,67150,331,329,338],
}
EXPECTED = {
    3392:'BS64',3446:'BS178',3404:'BS159',3444:'BS176',3769:'NB121',
    3770:'NB122',3771:'NB123',3772:'NB124',3773:'NB125',3799:'NB151',
    3800:'NB152',3801:'NB153',3495:'IS26',67150:'RT0295',331:'RT0287',329:'RT0285',338:'RT0277',
}
NOTES = {
    'BS64':'Tổng tài sản; số dư cuối quý.',
    'BS178':'Tổng tiền gửi khách hàng; không gồm tiền gửi của TCTD khác.',
    'BS159':'Chọn dòng 6.1; kiểm tra BS159 và dự phòng BS160 đối chiếu dòng thuần BS158 khi nhập dữ liệu.',
    'BS176':'Tiền gửi nhận từ TCTD khác; không nhầm BS153 là tiền gửi tài sản tại TCTD khác, hay BS175 gộp tiền gửi và vay.',
    'NB121':'Số dư không kỳ hạn chuẩn hóa của nguồn; phải đối soát có gồm tiết kiệm không kỳ hạn theo từng ngân hàng/kỳ hay không.',
    'NB122':'Tiền gửi có kỳ hạn; đối chiếu cơ cấu và phạm vi tiết kiệm.',
    'NB123':'Tiết kiệm CHUNG; chưa tách không kỳ hạn. Không cộng toàn bộ NB123 vào CASA.',
    'NB124':'Ký quỹ; giữ riêng, không tự cộng vào CASA.',
    'NB125':'Tiền gửi mục đích riêng biệt; giữ riêng, không tự cộng vào CASA.',
    'NB151':'Luồng chi phí tiền gửi; đối tượng khách hàng/TCTD và quý riêng/lũy kế còn phải xác minh. Không tự gán customer_only.',
    'NB152':'Chi phí lãi tiền vay; giữ riêng để đối chiếu.',
    'NB153':'Chi phí lãi trái phiếu/giấy tờ có giá; giữ riêng.',
    'IS26':'Tổng chi phí lãi và tương tự; không thay cho NB151.',
    'RT0295':'Tên thật trong catalog: Tỷ suất Casa. Tỷ lệ dùng đối chiếu; không suy ngược số dư từ tỷ lệ làm tròn.',
    'RT0287':'Tên thật: Chi phí tài chính trung bình. Không mặc định là chi phí lãi tiền gửi khách hàng quý riêng; tài liệu F5.73 mô tả phạm vi rộng và năm/bốn quý.',
    'RT0285':'NIM; kiểm tra công thức/kỳ tính khi nhập.',
    'RT0277':'Tỷ lệ cho vay/tiền gửi do nguồn tính; không thay việc kiểm tra số dư gộp/thuần.',
}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('input_file')
    args=parser.parse_args()
    source=Path(args.input_file)
    original=source.read_bytes()
    text=original.decode('utf-8-sig')
    start=text.find('{')
    obj,end=json.JSONDecoder().raw_decode(text,start)
    if obj.get('success') is not True or not isinstance(obj.get('data'),list):
        raise ValueError('Expected a successful indicator-catalog response')
    catalog=obj['data']
    secret_keys={'authorization','cookie','set-cookie','password','access_token','refresh_token','accesstoken','refreshtoken'}
    for row in catalog:
        if not isinstance(row,dict) or secret_keys.intersection(k.lower() for k in row):
            raise ValueError('Unexpected catalog content; do not retain credentials')
    by={r['indicatorId']:r for r in catalog}
    assert len(by)==len(catalog)

    def ancestors(row):
        result=[];seen=set()
        while row:
            if row['indicatorId'] in seen:raise ValueError('Catalog parent cycle')
            seen.add(row['indicatorId']);result.append(row)
            parent=row.get('parentIndicatorId')
            if parent is not None and parent not in by:raise ValueError('Orphan catalog node')
            row=by.get(parent)
        return list(reversed(result))

    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    raw=ROOT/'data/raw/vendor'/stamp;raw.mkdir(parents=True)
    body=text[start:end].encode('utf-8')
    raw_file=raw/'FiinPro_Indicators.json'
    with raw_file.open('xb') as stream:stream.write(body)
    raw_file.chmod(0o444)
    out=ROOT/'outputs/vendor_intake'/stamp;out.mkdir(parents=True)
    flat=[]
    for row in catalog:
        chain=ancestors(row)
        flat.append(dict(indicator_id=row['indicatorId'],exact_name=row['indicatorName'],
            field_code=row.get('fieldCode',''),unit=row.get('unit',''),
            multiplier=row.get('multiplier',''),condition_type=row.get('conditionType',''),
            tree_path=' > '.join(r['indicatorName'].strip() for r in chain),
            ancestor_ids=';'.join(str(r['indicatorId']) for r in chain)))
    with (out/'full_catalog_flat.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
    lookup={r['indicator_id']:r for r in flat}
    chosen={}
    for group,ids in GROUPS.items():
        chosen[group]=[]
        for identifier in ids:
            row=lookup[identifier]
            assert row['field_code']==EXPECTED[identifier] and row['field_code']!='Zero'
            chosen[group].append(dict(order=len(chosen[group])+1,**row,
                operational_note=NOTES[row['field_code']]))
        assert len(ids)*24<=250

    wb=Workbook();wb.remove(wb.active)
    instructions=[
        ['Nguồn','Danh mục Indicators do người nghiên cứu gửi từ phiên FTU; 4.573 mục chỉ là metadata, không phải quan sát tài chính.'],
        ['Cách chọn','Xóa ô tìm kiếm; mở cây theo Tree path. Tên giữ đúng chính tả của catalog. Mã chỉ để đối chiếu, chưa xác minh ô tìm nhận mã.'],
        ['Lượt 1','9 chỉ tiêu số dư × 24 quý = 216 cột–kỳ. Có thể giữ toàn bộ ngân hàng đã chọn để lọc mẫu sau.'],
        ['Lượt 2','8 chỉ tiêu chi phí/tỷ số × 24 quý = 192 cột–kỳ. Dùng trang riêng để không vượt 250.'],
        ['Kỳ','Nhiều kỳ báo cáo: 2019–2024; Q1/Q2/Q3/Q4. Bỏ Hàng năm/6 tháng/9 tháng cho hai lượt quý.'],
        ['Phạm vi','BCTC hợp nhất; giữ đơn vị VND nếu Data Explorer hiển thị như catalog. Agent sẽ chuẩn hóa sau.'],
        ['Đồng bộ','Các điều kiện DE01_SC20 và DE01_SC18 thuộc hai loại cấu hình. Kiểm tra cả nhóm BCTC lẫn nhóm tỷ số đúng giai đoạn, không mặc định cài đặt chung đã áp dụng cho tất cả.'],
        ['CASA','NB121 có trong catalog nhưng không có trường tiết kiệm KHÔNG KỲ HẠN riêng được tìm thấy. Không tự cộng NB123 tiết kiệm chung. Đối chiếu định nghĩa theo ngân hàng/kỳ vẫn cần thiết.'],
        ['Chi phí','NB151 có trong catalog nhưng catalog không nêu đối tượng/kỳ luồng. Xuất nguyên nhãn, không tự trừ YTD hay gán customer_only.'],
        ['Xuất','Bấm Tải dữ liệu, kiểm tra số liệu thực và nhãn kỳ, rồi Xuất Excel. Giữ file gốc, tên cột, ô trống.'],
        ['Sau hai lượt','Nếu còn thời gian, lấy riêng NB151/NB152/NB153/IS26 cho 6 tháng, 9 tháng và Hàng năm để đối chiếu luồng. Không trộn vào file quý.'],
    ]
    for name,headers,rows in [('Huong_dan',['Mục','Nội dung'],instructions)]+[
        (name,list(rows[0]),[list(r.values()) for r in rows]) for name,rows in chosen.items()]:
        ws=wb.create_sheet(name);ws.append(headers)
        for row in rows:ws.append(row)
        for cell in ws[1]:cell.font=Font(bold=True,color='FFFFFF');cell.fill=PatternFill('solid',fgColor='17365D')
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment=Alignment(vertical='top',wrap_text=True)
                if isinstance(cell.value,str):cell.data_type='s'
            ws.row_dimensions[row[0].row].height=70
        for i,col in enumerate(ws.columns):ws.column_dimensions[col[0].column_letter].width=10 if i==0 else 45
        ws.freeze_panes='A2';ws.auto_filter.ref=ws.dimensions
    target=out/'FiinPro_Exact_Field_Map_2026-12-05.xlsx';wb.save(target)
    check=load_workbook(target)
    assert check['01_So_du'].max_row==10 and check['02_Chi_phi_ty_so'].max_row==9
    audit=dict(parsed_catalog_entries=len(catalog),unique_indicator_ids=len(by),
        original_attachment_sha256=hashlib.sha256(original).hexdigest(),raw_json_sha256=hashlib.sha256(body).hexdigest(),
        raw_json_path=raw_file.relative_to(ROOT).as_posix(),
        source='User-supplied authenticated Corporate/Indicators response body; email wrapper excluded',
        selected_fields={g:len(v) for g,v in chosen.items()},quarter_columns={g:24*len(v) for g,v in chosen.items()},
        exact_map=chosen,financial_observations_received=0,financial_values_verified=0,
        limitations=['Catalog presence does not prove historical coverage or a particular bank has values.',
                     'Deposit expense counterparty scope and quarter/YTD basis remain unresolved.',
                     'NB121 nonterm-savings inclusion must be checked by bank and period.',
                     'No credentials or request headers requested or retained.'])
    (out/'catalog_mapping_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(catalog_entries=len(catalog),selected_columns=audit['quarter_columns'],workbook=str(target),financial_observations_received=0),ensure_ascii=False,indent=2))


if __name__=='__main__':main()
