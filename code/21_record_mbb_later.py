"""Image-reviewed later comparison from the published exchange-disclosure PDF."""
import hashlib,json
from transcription import ROOT,record_images


def main():
    # Preserve the mirror's own posting-date evidence; do not call it issuer date.
    html=ROOT/'outputs/source_text/MBB_Q4_2024_PHS_20261203.html'
    content=html.read_bytes();assert b'03/02/2025' in content
    digest=hashlib.sha256(content).hexdigest();snapshot=ROOT/f'data/raw/public_archives/MBB_PHS_2024Q4_{digest[:16]}.html'
    if not snapshot.exists():snapshot.write_bytes(content);snapshot.chmod(0o444)
    fields=[
     ('demand_deposits_mn','271.579.760','Tiền vàng gửi không kỳ hạn',41,33,'III.17'),
     ('term_deposits_mn','433.476.766','Tiền vàng gửi có kỳ hạn',41,33,'III.17'),
     ('special_deposits_mn','1.790.955','Tiền gửi vốn chuyên dùng',41,33,'III.17'),
     ('margin_deposits_mn','7.306.998','Tiền ký quỹ',41,33,'III.17'),
     ('customer_deposits_mn','714.154.479','Tổng tiền gửi khách hàng',41,33,'III.17'),
     ('corporate_deposits_mn','293.633.827','Tiền gửi TCKT',41,33,'III.17'),
     ('individual_deposits_mn','420.520.652','Tiền gửi cá nhân',41,33,'III.17'),
     ('interbank_demand_vnd_mn','4.643.038','Tiền gửi không kỳ hạn TCTD VND',40,32,'III.16'),
     ('interbank_demand_fx_mn','62.107','Tiền gửi không kỳ hạn TCTD ngoại tệ',40,32,'III.16'),
     ('interbank_term_vnd_mn','65.290.000','Tiền gửi có kỳ hạn TCTD VND',40,32,'III.16'),
     ('interbank_term_fx_mn','9.520.465','Tiền gửi có kỳ hạn TCTD ngoại tệ',40,32,'III.16'),
     ('total_assets_mn','1.128.801.062','TỔNG TÀI SẢN CÓ',3,'unnumbered first balance-sheet page','B02a/TCTD-HN'),
     ('gross_loans_mn','776.657.846','Cho vay khách hàng trước dự phòng',3,'unnumbered first balance-sheet page','III.5'),
     ('deposit_expense_annual_mn','(18.432.473)','Chi lãi tiền gửi',44,36,'IV.1')]
    rows=record_images('MBB_2024Q4_EXCHANGE_MIRROR',fields,'MBB_later',publication_date='2025-02-03',
       publication_status='VERIFIED_MIRROR_RECORD_DATE_NOT_ISSUER_DATE; evidence '+snapshot.relative_to(ROOT).as_posix())
    values={r['variable']:r['value_vnd_mn'] for r in rows}
    assert sum(values[k] for k in ['demand_deposits_mn','term_deposits_mn','special_deposits_mn','margin_deposits_mn'])==values['customer_deposits_mn']
    assert values['corporate_deposits_mn']+values['individual_deposits_mn']==values['customer_deposits_mn']
    print(json.dumps(dict(new_raw_lines=len(rows),annual_expense_kept_annual=True,mirror_publication_date='2025-02-03')))


if __name__=='__main__':main()
