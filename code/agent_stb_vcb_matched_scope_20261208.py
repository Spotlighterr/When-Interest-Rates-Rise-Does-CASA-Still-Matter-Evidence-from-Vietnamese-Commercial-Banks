"""Expand STB matched-scope all-deposit accounting cost to 2020-2024 half-years & annuals,
and document VCB 2022Q2-Q3 scope audit from visually verified official consolidated reports.

Strictly preserves existing raw files and frozen v4 submission.
Never interprets matched-scope all-deposit accounting cost as customer-only cost or realized bucket rates.
Missing values are never zero-filled.
"""
from pathlib import Path
from decimal import Decimal
import csv
import hashlib
import json
import stat

ROOT = Path(__file__).resolve().parents[1]
OUT_SUB = ROOT / "outputs" / "submission" / "agy_neon_20261208"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save_csv(p: Path, rows: list[dict], readonly: bool = False) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        with p.open(encoding="utf-8-sig", newline="") as f:
            existing = list(csv.DictReader(f))
        expected = [{key: str(value) for key, value in row.items()} for row in rows]
        if existing == expected:
            return
        raise FileExistsError(f"Preserve existing extract; increment its version: {p}")
    with p.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    if readonly:
        p.chmod(stat.S_IREAD)


# Visually verified STB reviewed half-year (H1) consolidated statements (2020-2024)
# Tuple: (year, source_id, exp_pdf_p, exp_printed_p, exp_note, bs_pdf_p, bs_printed_p,
#         [deposit_exp, paper_exp, borrow_exp, other_exp, total_exp],
#         begin_cust, begin_ib_dep, end_cust, end_ib_dep, begin_ib_borr, end_ib_borr,
#         note_cust, note_ib_dep, note_ib_borr, exp_label)
STB_H1_CASES = [
    (
        2020, "STB_2020Q2_MIRROR_b951699e8c9a", 64, 62, "26", 9, 7,
        [10813166, 412001, 67378, 86350, 11378895],
        400844380, 399665, 426236433, 1156005, 3125895, 2635651,
        "18", "17.1", "17.2", "Cho lãi tiền gửi của khách hàng và các TCTD khác",
    ),
    (
        2021, "STB_2021Q2_MIRROR_415a2e17bb69", 66, 64, "26", 9, 7,
        [8619870, 485100, 54318, 36161, 9195449],
        427971850, 3988377, 433943764, 2716151, 3891629, 6139459,
        "18", "17.1", "17.2", "Cho lãi tiền gửi của khách hàng và các TCTD khác",
    ),
    (
        2022, "STB_2022Q2_MIRROR_be00bf121c51", 69, 67, "26", 9, 7,
        [8118873, 639768, 96903, 522949, 9378493],
        427386772, 9191147, 456417837, 8317159, 6037952, 6059247,
        "18", "17.1", "17.2", "Tiền gửi của khách hàng và các tổ chức tín dụng khác",
    ),
    (
        2023, "STB_2023Q2_MIRROR_3512d536a440", 72, 69, "26", 10, 7,
        [15810955, 865822, 275735, 41182, 16993694],
        454740496, 21729677, 501583494, 14629453, 6700771, 3493879,
        "18", "17.1", "17.2", "Tiền gửi của khách hàng và các tổ chức tín dụng khác",
    ),
    (
        2024, "STB_2024Q2_MIRROR_15e4515cc56c", 67, 66, "24", 8, 7,
        [11380467, 1033012, 102470, 283469, 12799418],
        510744394, 34386028, 549184397, 48718097, 3564083, 2615856,
        "17", "16", "16", "Tiền gửi của khách hàng và các tổ chức tín dụng khác",
    ),
]

# Visually verified STB audited full-year (FY) consolidated statements (2020-2024)
STB_FY_CASES = [
    (
        2020, "STB_2020Q4_MIRROR_ac0dfe5512bd", 62, 60, "26", 9, 7,
        [20999656, 824757, 117982, 118718, 22061113],
        400844380, 399665, 427971850, 3988377, 3125895, 3891629,
        "18", "17.1", "17.2", "Cho lãi tiền gửi của khách hàng và các TCTD khác",
    ),
    (
        2021, "STB_2021Q4_MIRROR_8f253e5f8bf8", 67, 65, "26", 9, 7,
        [16499277, 1036736, 107621, 82615, 17726249],
        427971850, 3988377, 427386772, 9191147, 3891629, 6037952,
        "18", "17.1", "17.2", "Cho lãi tiền gửi của khách hàng và các TCTD khác",
    ),
    (
        2022, "STB_2022Q4_MIRROR_ca3ab168b4b5", 68, 66, "26", 9, 7,
        [17737343, 1377913, 417289, 711169, 20243714],
        427386772, 9191147, 454740496, 21729677, 6037952, 6700771,
        "18", "17.1", "17.2", "Cho lãi tiền gửi của khách hàng và các TCTD khác",
    ),
    (
        2023, "STB_2023Q4_MIRROR_a17692ee3976", 71, 68, "26", 10, 7,
        [31474025, 1892513, 378523, 109935, 33854996],
        454740496, 21729677, 510744394, 34386028, 6700771, 3564083,
        "18", "17.1", "17.2", "Cho lãi tiền gửi của khách hàng và các TCTD khác",
    ),
    (
        2024, "STB_2024Q4_MIRROR_27918dacbbed", 71, 70, "24", 8, 7,
        [22928803, 2013349, 186793, 328078, 25457023],
        510744394, 34386028, 566881814, 61323310, 3564083, 9331982,
        "17", "16", "16", "Cho tiền gửi của khách hàng và các tổ chức tín dụng khác",
    ),
]


def load_meta(sid: str) -> dict:
    meta = json.loads((ROOT / f"data/raw/metadata/{sid}.json").read_text(encoding="utf-8-sig"))
    pdf = ROOT / f"data/raw/reports/{sid}.pdf"
    assert pdf.exists(), f"Missing PDF: {pdf}"
    assert sha256(pdf) == meta["sha256"], f"SHA mismatch: {sid}"
    return meta


def build_stb():
    raw_rows = []
    h1_by_year = {}
    fy_by_year = {}

    for flow_tag, cases in [("H1", STB_H1_CASES), ("FY", STB_FY_CASES)]:
        for c in cases:
            (year, sid, ep, eprinted, enote, bp, bprinted, expenses,
             bc, bi, ec, ei, bb, eb, n_cust, n_ibd, n_ibb, exp_label) = c
            meta = load_meta(sid)
            assert sum(expenses[:-1]) == expenses[-1], f"Expense sum mismatch {sid}"

            obs_flow_period = f"{year}H1" if flow_tag == "H1" else f"{year}FY"
            end_stock_period = f"{year}Q2" if flow_tag == "H1" else f"{year}Q4"
            src_rep_period = end_stock_period
            flow_basis = "SIX_MONTH_YTD_REVIEWED" if flow_tag == "H1" else "TWELVE_MONTH_FY_AUDITED"

            vals = [
                ("deposit_expense_mn", expenses[0], ep, eprinted, enote, exp_label, obs_flow_period, flow_basis, "customer_and_other_credit_institution_deposits"),
                ("issued_paper_expense_mn", expenses[1], ep, eprinted, enote, "Phát hành giấy tờ có giá", obs_flow_period, flow_basis, "as_labelled"),
                ("borrowing_expense_mn", expenses[2], ep, eprinted, enote, "Vay NHNN Việt Nam và các tổ chức tín dụng khác", obs_flow_period, flow_basis, "as_labelled"),
                ("other_credit_expense_mn", expenses[3], ep, eprinted, enote, "Hoạt động tín dụng khác", obs_flow_period, flow_basis, "as_labelled"),
                ("total_interest_expense_mn", expenses[4], ep, eprinted, enote, "Chi phí lãi và các chi phí tương tự: tổng", obs_flow_period, flow_basis, "as_labelled"),
                ("customer_deposits_mn", bc, bp, bprinted, n_cust, "Tiền gửi của khách hàng", f"{year-1}Q4", "POINT_IN_TIME_STOCK", "customer_deposits"),
                ("interbank_deposits_mn", bi, bp, bprinted, n_ibd, "Tiền gửi của các TCTD khác", f"{year-1}Q4", "POINT_IN_TIME_STOCK", "other_credit_institution_deposits"),
                ("customer_deposits_mn", ec, bp, bprinted, n_cust, "Tiền gửi của khách hàng", end_stock_period, "POINT_IN_TIME_STOCK", "customer_deposits"),
                ("interbank_deposits_mn", ei, bp, bprinted, n_ibd, "Tiền gửi của các TCTD khác", end_stock_period, "POINT_IN_TIME_STOCK", "other_credit_institution_deposits"),
                ("interbank_borrowings_excluded_mn", bb, bp, bprinted, n_ibb, "Vay các TCTD khác", f"{year-1}Q4", "POINT_IN_TIME_STOCK", "other_credit_institution_borrowings_excluded"),
                ("interbank_borrowings_excluded_mn", eb, bp, bprinted, n_ibb, "Vay các TCTD khác", end_stock_period, "POINT_IN_TIME_STOCK", "other_credit_institution_borrowings_excluded"),
            ]
            for variable, value, page, printed, note, label, period, fbasis, cscope in vals:
                im = ROOT / f"outputs/source_pages/{sid}_page_{page}.png"
                assert im.exists(), f"Missing reviewed source image: {im}"
                raw_rows.append(dict(
                    bank="STB",
                    observation_period=period,
                    source_report_period=src_rep_period,
                    variable=variable,
                    raw_value=format(value, ","),
                    value_vnd_mn=value,
                    raw_unit="VND million",
                    raw_label=label,
                    flow_basis=fbasis,
                    report_scope="consolidated",
                    counterparty_scope=cscope,
                    report_title=meta["report_title"],
                    publication_date=meta.get("publication_date", ""),
                    publication_date_status="UNVERIFIED" if not meta.get("publication_date") else "SOURCE_METADATA",
                    source_id=sid,
                    source_url=meta["source_url"],
                    note=note,
                    pdf_page=page,
                    printed_page=printed,
                    report_sha256=meta["sha256"],
                    reviewed_image=im.relative_to(ROOT).as_posix(),
                    reviewed_image_sha256=sha256(im),
                    extraction_date="2026-12-08",
                    transformation="Digits visually verified from rendered official consolidated PDF page; no scaling or imputation",
                ))
            entry = dict(
                year=year, sid=sid, ep=ep, eprinted=eprinted, enote=enote, bp=bp, bprinted=bprinted,
                expenses=expenses, bc=bc, bi=bi, ec=ec, ei=ei, bb=bb, eb=eb, meta=meta,
            )
            if flow_tag == "H1":
                h1_by_year[year] = entry
            else:
                fy_by_year[year] = entry

    # Cross-report continuity assertions (zero restatements across 2020-2024)
    for yr in range(2020, 2025):
        h1, fy = h1_by_year[yr], fy_by_year[yr]
        assert h1["bc"] == fy["bc"] and h1["bi"] == fy["bi"], f"Begin stock mismatch {yr}"
        assert fy["expenses"][0] > h1["expenses"][0], f"FY deposit expense must exceed H1 {yr}"
        if yr < 2024:
            nxt = h1_by_year[yr + 1]
            assert fy["ec"] == nxt["bc"] and fy["ei"] == nxt["bi"], f"Year-end to next-year begin mismatch {yr}"

    # Build 10 half-years (2020H1 - 2024H2)
    half_year_rows = []
    annual_rows = []
    for yr in range(2020, 2025):
        h1 = h1_by_year[yr]
        fy = fy_by_year[yr]

        # H1 (direct reviewed 6M)
        h1_beg_all = h1["bc"] + h1["bi"]
        h1_end_all = h1["ec"] + h1["ei"]
        h1_avg_all = (Decimal(h1_beg_all) + Decimal(h1_end_all)) / Decimal(2)
        h1_avg_cust = (Decimal(h1["bc"]) + Decimal(h1["ec"])) / Decimal(2)
        h1_cost = Decimal(200) * Decimal(h1["expenses"][0]) / h1_avg_all
        h1_naive_cust_cost = Decimal(200) * Decimal(h1["expenses"][0]) / h1_avg_cust
        h1_ib_share = Decimal(100) * (Decimal(h1["bi"]) + Decimal(h1["ei"])) / (Decimal(h1_beg_all) + Decimal(h1_end_all))

        half_year_rows.append(dict(
            bank="STB",
            period=f"{yr}H1",
            year=yr,
            half=1,
            start_date=f"{yr}-01-01",
            end_date=f"{yr}-06-30",
            end_quarter=f"{yr}Q2",
            flow_derivation="DIRECT_REVIEWED_6M",
            report_scope="consolidated",
            expense_scope="customer_deposits_plus_other_credit_institution_deposits_explicit",
            denominator_scope="same deposit categories; interbank borrowings excluded",
            expense_6m_vnd_mn=h1["expenses"][0],
            customer_deposits_begin_vnd_mn=h1["bc"],
            interbank_deposits_begin_vnd_mn=h1["bi"],
            customer_deposits_end_vnd_mn=h1["ec"],
            interbank_deposits_end_vnd_mn=h1["ei"],
            all_deposits_begin_vnd_mn=h1_beg_all,
            all_deposits_end_vnd_mn=h1_end_all,
            average_all_deposits_vnd_mn=str(h1_avg_all),
            annualized_6m_all_deposit_cost_pct=str(h1_cost),
            naive_customer_only_denom_cost_pct=str(h1_naive_cust_cost),
            scope_mismatch_bias_pp=str(h1_naive_cust_cost - h1_cost),
            interbank_share_of_all_deposits_pct=str(h1_ib_share),
            expense_pdf_page=h1["ep"],
            expense_printed_page=h1["eprinted"],
            expense_note=h1["enote"],
            balance_sheet_pdf_page=h1["bp"],
            balance_sheet_printed_page=h1["bprinted"],
            source_id=h1["sid"],
            source_url=h1["meta"]["source_url"],
            report_sha256=h1["meta"]["sha256"],
            verification_status="VISUALLY_VERIFIED_MATCHED_SCOPE_DIRECT_H1; SOURCE_COMPONENT_SUM_PASSED",
        ))

        # H2 (derived: audited FY minus reviewed H1, identical explicit counterparty scope)
        h2_exp = fy["expenses"][0] - h1["expenses"][0]
        h2_bc, h2_bi = h1["ec"], h1["ei"]  # 30/06
        h2_ec, h2_ei = fy["ec"], fy["ei"]  # 31/12
        h2_beg_all = h2_bc + h2_bi
        h2_end_all = h2_ec + h2_ei
        h2_avg_all = (Decimal(h2_beg_all) + Decimal(h2_end_all)) / Decimal(2)
        h2_avg_cust = (Decimal(h2_bc) + Decimal(h2_ec)) / Decimal(2)
        h2_cost = Decimal(200) * Decimal(h2_exp) / h2_avg_all
        h2_naive_cust_cost = Decimal(200) * Decimal(h2_exp) / h2_avg_cust
        h2_ib_share = Decimal(100) * (Decimal(h2_bi) + Decimal(h2_ei)) / (Decimal(h2_beg_all) + Decimal(h2_end_all))

        half_year_rows.append(dict(
            bank="STB",
            period=f"{yr}H2",
            year=yr,
            half=2,
            start_date=f"{yr}-07-01",
            end_date=f"{yr}-12-31",
            end_quarter=f"{yr}Q4",
            flow_derivation="DERIVED_AUDITED_FY_MINUS_REVIEWED_H1",
            report_scope="consolidated",
            expense_scope="customer_deposits_plus_other_credit_institution_deposits_explicit",
            denominator_scope="same deposit categories; interbank borrowings excluded",
            expense_6m_vnd_mn=h2_exp,
            customer_deposits_begin_vnd_mn=h2_bc,
            interbank_deposits_begin_vnd_mn=h2_bi,
            customer_deposits_end_vnd_mn=h2_ec,
            interbank_deposits_end_vnd_mn=h2_ei,
            all_deposits_begin_vnd_mn=h2_beg_all,
            all_deposits_end_vnd_mn=h2_end_all,
            average_all_deposits_vnd_mn=str(h2_avg_all),
            annualized_6m_all_deposit_cost_pct=str(h2_cost),
            naive_customer_only_denom_cost_pct=str(h2_naive_cust_cost),
            scope_mismatch_bias_pp=str(h2_naive_cust_cost - h2_cost),
            interbank_share_of_all_deposits_pct=str(h2_ib_share),
            expense_pdf_page=f"{fy['ep']}-{h1['ep']}",
            expense_printed_page=f"{fy['eprinted']}-{h1['eprinted']}",
            expense_note=f"{fy['enote']}-{h1['enote']}",
            balance_sheet_pdf_page=f"{fy['bp']};{h1['bp']}",
            balance_sheet_printed_page=f"{fy['bprinted']};{h1['bprinted']}",
            source_id=f"{fy['sid']}_MINUS_{h1['sid']}",
            source_url=f"{fy['meta']['source_url']} | {h1['meta']['source_url']}",
            report_sha256=f"{fy['meta']['sha256']}|{h1['meta']['sha256']}",
            verification_status="VISUALLY_VERIFIED_MATCHED_SCOPE_DERIVED_H2; ZERO_RESTATEMENT_VERIFIED",
        ))

        # Annual (audited FY, 3-point average: begin, mid, end)
        fy_avg_3pt = (Decimal(h1_beg_all) + Decimal(h1_end_all) + Decimal(h2_end_all)) / Decimal(3)
        fy_avg_2pt = (Decimal(h1_beg_all) + Decimal(h2_end_all)) / Decimal(2)
        fy_cost_3pt = Decimal(100) * Decimal(fy["expenses"][0]) / fy_avg_3pt
        fy_cost_2pt = Decimal(100) * Decimal(fy["expenses"][0]) / fy_avg_2pt
        annual_rows.append(dict(
            bank="STB",
            period=f"{yr}FY",
            year=yr,
            report_scope="consolidated",
            expense_scope="customer_deposits_plus_other_credit_institution_deposits_explicit",
            expense_12m_vnd_mn=fy["expenses"][0],
            all_deposits_begin_vnd_mn=h1_beg_all,
            all_deposits_mid_vnd_mn=h1_end_all,
            all_deposits_end_vnd_mn=h2_end_all,
            average_all_deposits_3pt_vnd_mn=str(fy_avg_3pt),
            annual_all_deposit_cost_3pt_pct=str(fy_cost_3pt),
            annual_all_deposit_cost_2pt_pct=str(fy_cost_2pt),
            source_id=fy["sid"],
            source_url=fy["meta"]["source_url"],
            report_sha256=fy["meta"]["sha256"],
        ))

    # Cross-check against existing frozen v1 (2022H1, 2023H1, 2024H1)
    v1_path = ROOT / "data/processed/STB_six_month_all_deposit_cost_20261207_v1.csv"
    with v1_path.open(encoding="utf-8-sig", newline="") as f:
        v1_rows = {r["period"]: r for r in csv.DictReader(f)}
    for r in half_year_rows:
        if r["period"] in v1_rows:
            v1 = v1_rows[r["period"]]
            assert int(r["expense_6m_vnd_mn"]) == int(v1["expense_6m_vnd_mn"]), f"v1 mismatch {r['period']}"
            diff = abs(Decimal(r["annualized_6m_all_deposit_cost_pct"]) - Decimal(v1["annualized_6m_all_deposit_cost_pct"]))
            assert diff < Decimal("1e-12"), f"v1 cost mismatch {r['period']}: {diff}"

    save_csv(ROOT / "data/raw/extracts/STB_half_year_and_annual_all_deposit_20261208_v1.csv", raw_rows, readonly=True)
    save_csv(ROOT / "data/processed/STB_half_year_all_deposit_cost_2020_2024_20261208_v1.csv", half_year_rows, readonly=False)
    save_csv(ROOT / "data/processed/STB_annual_all_deposit_cost_2020_2024_20261208_v1.csv", annual_rows, readonly=False)
    return half_year_rows, annual_rows


def build_vcb_scope_audit():
    meta_q2 = load_meta("VCB_2022Q2_MIRROR_6474cd42c7ab")
    meta_q3 = load_meta("VCB_2022Q3_MIRROR_ac575918ee87")
    im_q2 = ROOT / "outputs/source_pages/VCB_2022Q2_MIRROR_6474cd42c7ab_page_47.png"
    im_q3 = ROOT / "outputs/source_pages/VCB_2022Q3_MIRROR_ac575918ee87_page_38.png"
    assert im_q2.exists() and im_q3.exists()

    # Check component sums from visually verified source pages
    q2_2022 = [14507925, 183382, 525845, 18974, 15236126]
    assert sum(q2_2022[:-1]) == q2_2022[-1]
    q3_2022 = [23008100, 321516, 775621, 36366, 24141603]
    assert sum(q3_2022[:-1]) == q3_2022[-1]

    raw_vcb = [
        dict(
            bank="VCB", period="2022H1", source_report_period="2022Q2", report_type="Reviewed 6M consolidated (Mau B05a/TCTD-HN)",
            note="18", pdf_page=47, printed_page=45, raw_unit="VND million", flow_basis="SIX_MONTH_YTD_REVIEWED",
            line_1_label="Chi phí lãi tiền gửi", line_1_vnd_mn=14507925,
            line_2_label="Chi phí lãi tiền vay", line_2_vnd_mn=183382,
            line_3_label="Chi phí lãi phát hành giấy tờ có giá", line_3_vnd_mn=525845,
            line_4_label="Chi phí khác cho hoạt động tín dụng", line_4_vnd_mn=18974,
            total_interest_expense_vnd_mn=15236126,
            counterparty_scope_status="UNRESOLVED_GENERIC_DEPOSIT_LABEL",
            usable_for_customer_only_cost="NO",
            source_id="VCB_2022Q2_MIRROR_6474cd42c7ab", source_url=meta_q2["source_url"],
            report_sha256=meta_q2["sha256"], reviewed_image=im_q2.relative_to(ROOT).as_posix(),
            reviewed_image_sha256=sha256(im_q2), extraction_date="2026-12-08",
            audit_conclusion="Generic 'Chi phi lai tien gui' does not state whether interbank or Treasury/SBV deposits are excluded; cannot assume customer-only.",
        ),
        dict(
            bank="VCB", period="2022_9M", source_report_period="2022Q3", report_type="Unaudited 9M consolidated (Mau B05/TCTD-HN)",
            note="17", pdf_page=38, printed_page=37, raw_unit="VND million", flow_basis="NINE_MONTH_YTD_UNAUDITED",
            line_1_label="Trả lãi tiền gửi", line_1_vnd_mn=23008100,
            line_2_label="Trả lãi tiền gửi và vay các tổ chức tín dụng khác", line_2_vnd_mn=321516,
            line_3_label="Trả lãi phát hành giấy tờ có giá", line_3_vnd_mn=775621,
            line_4_label="Chi phí khác cho hoạt động tín dụng", line_4_vnd_mn=36366,
            total_interest_expense_vnd_mn=24141603,
            counterparty_scope_status="UNRESOLVED_TAXONOMY_BREAK_VS_2022Q2",
            usable_for_customer_only_cost="NO",
            source_id="VCB_2022Q3_MIRROR_ac575918ee87", source_url=meta_q3["source_url"],
            report_sha256=meta_q3["sha256"], reviewed_image=im_q3.relative_to(ROOT).as_posix(),
            reviewed_image_sha256=sha256(im_q3), extraction_date="2026-12-08",
            audit_conclusion="Taxonomy shifts between reviewed 2022Q2 ('Chi phi lai tien vay') and unaudited 2022Q3 ('Tra lai tien gui va vay cac TCTD khac'); 9M minus 6M differencing is invalid across mismatched line definitions, and line 1 still omits explicit customer-only scope.",
        ),
    ]
    save_csv(ROOT / "data/raw/extracts/VCB_2022Q2_Q3_scope_audit_20261208_v1.csv", raw_vcb, readonly=True)
    save_csv(ROOT / "data/processed/VCB_2022Q2_Q3_scope_resolution_20261208_v1.csv", raw_vcb, readonly=False)
    return raw_vcb


def main():
    half_years, annuals = build_stb()
    vcb = build_vcb_scope_audit()
    summary = {
        "stb_half_year_count": len(half_years),
        "stb_annual_count": len(annuals),
        "vcb_audited_filings": len(vcb),
        "stb_half_years": [
            {
                "period": r["period"],
                "flow_derivation": r["flow_derivation"],
                "expense_6m_vnd_mn": r["expense_6m_vnd_mn"],
                "annualized_6m_all_deposit_cost_pct": round(float(r["annualized_6m_all_deposit_cost_pct"]), 4),
                "interbank_share_pct": round(float(r["interbank_share_of_all_deposits_pct"]), 4),
                "scope_mismatch_bias_pp": round(float(r["scope_mismatch_bias_pp"]), 4),
            }
            for r in half_years
        ],
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
