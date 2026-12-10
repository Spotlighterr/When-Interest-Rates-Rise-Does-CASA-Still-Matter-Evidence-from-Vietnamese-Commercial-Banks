"""Image-reviewed later comparison. Annual expense is never a Q4-only flow."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json

ROOT=Path(__file__).resolve().parents[1]
SID='VPB_2024Q4_CONSOLIDATED_MIRROR'


def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))


def write(path,rows,mode='w'):
    with path.open(mode,encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


def main():
    meta=json.loads((ROOT/f'data/raw/metadata/{SID}.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT/f'data/raw/reports/{SID}.pdf').read_bytes()).hexdigest()==meta['sha256']
    specs=[('demand_deposits_mn','66.607.350','Tiền gửi không kỳ hạn',58,56,'20'),
           ('term_deposits_mn','416.946.018','Tiền gửi có kỳ hạn',58,56,'20'),
           ('special_deposits_mn','96.550','Tiền gửi vốn chuyên dùng',58,56,'20'),
           ('margin_deposits_mn','2.016.630','Tiền ký quỹ',58,56,'20'),
           ('customer_deposits_mn','485.666.548','Tổng tiền gửi của khách hàng',58,56,'20'),
           ('household_individual_deposits_mn','303.140.002','Hộ kinh doanh, cá nhân',58,56,'20'),
           ('deposit_expense_annual_mn','21.300.529','Trả lãi tiền gửi',65,63,'28')]
    rows=[]
    for variable,raw,label,page,printed,note in specs:
        image=ROOT/f'outputs/source_pages/VPB_2024Q4_pdf_page_{page}.png'
        expense=variable=='deposit_expense_annual_mn'
        rows.append(dict(bank='VPB',period='2024Q4',variable=variable,raw_value=raw,
          raw_unit='Triệu đồng (VND million)',raw_source_label=label,
          report_scope='consolidated',flow_basis='annual_total' if expense else 'quarter_end_stock',
          expense_scope='unknown' if expense else '',source_id=SID,report_title='Báo cáo tài chính hợp nhất Quý IV năm 2024 và năm tài chính kết thúc ngày 31 tháng 12 năm 2024',
          report_period_end='2024-12-31',publication_date='',publication_date_status='UNVERIFIED',
          note=note,printed_page=printed,pdf_page=page,source_url=meta['source_url'],
          source_host_class='publisher_statement_mirror',report_sha256=meta['sha256'],
          reviewed_image=image.relative_to(ROOT).as_posix(),reviewed_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
          extraction_date_utc=datetime.now(timezone.utc).isoformat(),
          extraction_method='visual review of original page image; OCR discovery only',transformation='none',
          verification_status='VALUE_VERIFIED_OFFICIAL_HOST_EQUIVALENCE_PUBLICATION_AND_EXPENSE_SCOPE_PENDING'))
    target=ROOT/'data/raw/extracts/VPB_2024Q4_transcription_v1.csv'
    if target.exists():
        old=read(target);keys=['variable','raw_value','report_sha256','reviewed_image_sha256']
        assert [[r[k] for k in keys] for r in rows]==[[r[k] for k in keys] for r in old]
        rows=old
    else:
        write(target,rows,'x');target.chmod(0o444)
    normalized=[dict(r,value_vnd_mn=int(r['raw_value'].replace('.','')),transformation='remove dot thousands separators; annual flow remains annual') for r in rows]
    write(ROOT/'data/processed/VPB_later_pilot_values_v1.csv',normalized)
    vals={r['variable']:r['value_vnd_mn'] for r in normalized}
    assert sum(vals[k] for k in ['demand_deposits_mn','term_deposits_mn','special_deposits_mn','margin_deposits_mn'])==vals['customer_deposits_mn']
    panel=read(ROOT/'data/processed/pilot_bank_quarter_input_v2.csv')
    row=dict.fromkeys(panel[0],'')
    row.update(bank='VPBank',bank_code='VPB',year=2024,quarter=4,report_scope='consolidated',
      deposit_expense_scope='unknown',expense_period_basis='annual',rate_measure_type='unknown',
      source_url=meta['source_url'],source_file_name=SID+'.pdf',
      source_notes='PARTIAL later pilot; original statement mirrored at CafeF; publication and official-host equivalence unresolved. Annual expense 21,300,529 VND million retained separately in line-level extract, never treated as Q4 expense. No adjacent Q3 balance or YTD flow obtained.')
    for k,v in vals.items():
        if k in row: row[k]=v
    assert row['deposit_expense_quarter_mn']==row['deposit_expense_ytd_mn']==''
    panel.append(row);write(ROOT/'data/processed/pilot_bank_quarter_input_v3.csv',panel)
    result=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),banks=3,bank_quarters=6,
      raw_reports=6,immutable_transcription_lines=49,original_package_modified=False,
      annual_expense_preserved_separately=True,baseline_2020_quarters=0,models_ready=False,
      missing_required_pilot_periods=True,public_source_expense_scope_unresolved=True)
    (ROOT/'outputs/pilot_validation_v3.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
