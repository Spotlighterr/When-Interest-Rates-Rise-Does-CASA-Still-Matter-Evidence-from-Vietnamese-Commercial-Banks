"""Build cleaned 20-bank quarterly analysis panel (2019Q1-2024Q4, 320 main 2021-2024 rows),
20-bank official scope audit table, and 8-exception resolution table from immutable FiinPro intake.

Never overwrites existing raw files; equality-asserted save_csv_safe.
Never populates a deposit-cost rate for scope-unresolved banks.
"""
from pathlib import Path
import csv
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FROZEN_INPUT = ROOT / "data/processed/vendor/submission_20261207T165601055181Z/analysis_input.csv"
WIDE_NEW = ROOT / "data/processed/fiinpro_new_quarterly_wide_20261208_v1.csv"
RAW_INTAKE = ROOT / "data/raw/extracts/fiinpro_new_intake_20261208_v1.csv"
STB_HY = ROOT / "data/processed/STB_half_year_all_deposit_cost_2020_2024_20261208_v1.csv"
STB_FY = ROOT / "data/processed/STB_annual_all_deposit_cost_2020_2024_20261208_v1.csv"
OUT_SUB = ROOT / "outputs/submission/agy_new_fiinpro_20261208"
OUT_SUB.mkdir(parents=True, exist_ok=True)


def save_csv_safe(p: Path, rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys())
    str_rows = [{k: ("" if r[k] is None or (isinstance(r[k], float) and np.isnan(r[k])) else str(r[k])) for k in fields} for r in rows]
    if p.exists():
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            existing = list(csv.DictReader(f))
        if existing == str_rows:
            return
        raise FileExistsError(f"Refusing to overwrite changed file: {p}")
    with p.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(str_rows)


def build_scope_audit_table(main20: list[str]) -> list[dict]:
    # Source-linked 20-bank scope classification from visually verified PDFs, reported_expense_table_extracts.csv,
    # native PDF text (ACB, TCB, VPB, MBB), and prior feasibility audits (HDB, EIB, VCB).
    notes_map = {
        "STB": (
            "ALL_DEPOSIT_EXPLICIT_RECONCILED",
            "Cho tiền gửi của khách hàng và các tổ chức tín dụng khác (reviewed H1 & audited FY 2020-2024)",
            "STB_2020Q2-2024Q4 visually verified; FiinPro quarterly NB151 sums exactly to verified H1 & FY",
            "YES_ALL_DEPOSIT_ONLY",
            "Standard demand-deposit line (NB121 exact match to frozen panel); NB123 non-zero in 2 quarters only",
        ),
        "VCB": (
            "UNRESOLVED_TAXONOMY_BREAK",
            "Reviewed B05a: 'Chi phí lãi tiền gửi' / 'Chi phí lãi tiền vay'; Unaudited B05 Q3: 'Trả lãi tiền gửi' / 'Trả lãi tiền gửi và vay các TCTD khác'",
            "VCB_2022Q2_MIRROR_6474cd42c7ab p.47 & VCB_2022Q3_MIRROR_ac575918ee87 p.38 visually verified",
            "NO",
            "Standard demand-deposit line (NB121 exact match)",
        ),
        "TCB": (
            "UNRESOLVED_GENERIC",
            "Note 25: 'Interest expenses for deposits' (generic, no customer vs interbank counterparty split)",
            "TCB_2024Q4_OFFICIAL_ARCHIVE p.62 (native text); TCB 2022Q3 FiinPro 2,203,996 vs native YTD diff 2,203,997 (1 mn vintage/rounding)",
            "NO",
            "Standard demand-deposit line (NB121 exact match)",
        ),
        "ACB": (
            "UNRESOLVED_GENERIC",
            "Note 23: 'Trả lãi tiền gửi' (generic, no customer vs interbank counterparty split)",
            "ACB_2024Q4_OFFICIAL_AUDITED.pdf p.67 (native text) & 12 extracts in reported_expense_table_extracts.csv",
            "NO",
            "Non-term savings separately disclosed 2023Q4-2024Q4 only (3.89T-4.48T VND, ~0.8-0.9 pp); missing 2020Q1-2023Q3; NB123 is total savings (215-292T), NOT added to CASA",
        ),
        "HDB": (
            "UNRESOLVED_GENERIC",
            "Generic deposit interest expense; counterparty scope unknown in official notes",
            "HDB_feasibility_audit_v1.json (expense_counterparty_scope=unknown)",
            "NO",
            "24,301 mn gap at 2021Q4 between reviewed demand accounts and quarterly aggregate; non-term savings split undisclosed (missing preserved)",
        ),
        "EIB": (
            "UNRESOLVED_GENERIC",
            "Generic deposit interest expense; counterparty scope unknown in official notes",
            "EIB_feasibility_audit_v1.json (expense_counterparty_scope=unknown)",
            "NO",
            "Single bridge at 2021Q4 (248,696 mn non-term savings vs 20,278,090 current accounts); quarterly split missing (missing preserved)",
        ),
        "SHB": (
            "UNRESOLVED_GENERIC_WITH_NB153_RECLASS",
            "Generic 'Trả lãi tiền gửi'; unaudited Q1/Q3/Q4 2021-2023 lump issued-paper interest (NB153) into NB151",
            "reported_expense_table_extracts.csv (4 extracts, scope=unknown) + FiinPro NB153 negative Q3 (-1.10T to -1.52T) reconciliation",
            "NO",
            "Standard demand-deposit line (NB121 exact match)",
        ),
    }
    generic_evidence = {
        "ABB": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (16 extracts, scope=unknown)"),
        "BID": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (12 extracts, scope=unknown)"),
        "BVB": ("Chi phí lãi tiền gửi / Trả lãi tiền gửi", "reported_expense_table_extracts.csv (11 extracts, scope=unknown)"),
        "CTG": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (16 extracts, scope=unknown)"),
        "LPB": ("Chi phí lãi tiền gửi / Trả lãi tiền gửi", "reported_expense_table_extracts.csv (15 extracts, scope=unknown)"),
        "MBB": ("Chi lãi tiền gửi", "reported_expense_table_extracts.csv (8 extracts, scope=unknown)"),
        "MSB": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (16 extracts, scope=unknown)"),
        "NAB": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (15 extracts, scope=unknown)"),
        "OCB": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (8 extracts, scope=unknown)"),
        "SSB": ("Chi phí lãi tiền gửi / Trả lãi tiền gửi", "reported_expense_table_extracts.csv (17 extracts, scope=unknown)"),
        "TPB": ("Chi phí lãi tiền gửi / Trả lãi tiền gửi", "reported_expense_table_extracts.csv (17 extracts, scope=unknown)"),
        "VIB": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (2 extracts, scope=unknown)"),
        "VPB": ("Trả lãi tiền gửi", "reported_expense_table_extracts.csv (12 extracts, scope=unknown)"),
    }

    rows = []
    for b in main20:
        if b in notes_map:
            status, label, src, valid_rate, sav = notes_map[b]
        else:
            label, src = generic_evidence[b]
            status = "UNRESOLVED_GENERIC"
            valid_rate = "NO"
            sav = "Standard demand-deposit line (NB121 exact match to frozen panel)"
        rows.append(dict(
            bank=b,
            expense_scope_status=status,
            official_note_label_summary=label,
            source_evidence=src,
            valid_customer_only_rate="NO",
            valid_matched_all_deposit_rate=valid_rate,
            permissible_20bank_usage="Log reported deposit-interest expense (with deposit volume controls) or expense/average-assets burden ONLY",
            nonterm_savings_audit=sav,
        ))
    return rows


def build_8_exceptions_table() -> list[dict]:
    raw = pd.read_csv(RAW_INTAKE)
    raw["value_vnd_mn"] = pd.to_numeric(raw["value_vnd_mn"], errors="coerce")
    cases = [
        ("ABB", 2022, "AUDITED_FY_RECLASS_NB151_VS_NB152",
         "Total interest expense Qsum vs FY differs by only -1 mn (rounding); NB151 diff (-1,345 mn) is offset exactly by NB152 borrowing interest diff (+1,346 mn). Preserve published quarters; do not force sum."),
        ("CTG", 2021, "AUDITED_FY_YEAR_END_REVISION",
         "Total interest expense Qsum vs FY differs by -3,590 mn (NB151 +1,705 mn, NB152 +1,887 mn; 0.004% of FY NB151). Minor audited-FY revision vs unaudited Q4. Preserve published quarters."),
        ("CTG", 2022, "AUDITED_FY_YEAR_END_REVISION",
         "Total interest expense Qsum vs FY differs by +151,568 mn, matching NB151 diff (-151,568 mn; 0.32% of FY NB151) to the exact VND million (NB152/NB153 diffs = 0). Audited year-end accrual adjustment. Preserve published quarters."),
        ("CTG", 2023, "AUDITED_FY_YEAR_END_REVISION",
         "Total interest expense Qsum vs FY differs by +445,468 mn (NB151 -125,450 mn, 0.18% of FY NB151; NB152 +235 mn; NB153 0). Audited year-end adjustment. Preserve published quarters."),
        ("SHB", 2021, "QUARTERLY_VS_REVIEWED_NB153_RECLASS",
         "Unaudited Q1/Q3/Q4 lump issued-paper interest (NB153) into NB151; reviewed H1 breaks out NB153 (+1,095,048 mn), causing mechanical negative Q3 NB153 (-1,095,048 mn) and +2,222,014 mn Qsum-vs-FY excess in NB151 (FY NB153 = 2,288,977 mn). Flagged for exclusion in clean-reconciliation sensitivity."),
        ("SHB", 2022, "QUARTERLY_VS_REVIEWED_NB153_RECLASS",
         "Same SHB taxonomy break: Q2 NB153 = +1,263,179 mn, Q3 NB153 = -1,263,179 mn, Qsum NB153 = 0 vs FY NB153 = 2,475,954 mn; drives +2,877,673 mn Qsum-vs-FY excess in NB151. Flagged for exclusion in clean-reconciliation sensitivity."),
        ("SHB", 2023, "QUARTERLY_VS_REVIEWED_NB153_RECLASS",
         "Same SHB taxonomy break: Q2 NB153 = +1,521,619 mn, Q3 NB153 = -1,521,619 mn, Qsum NB153 = 0 vs FY NB153 = 3,137,595 mn; drives +3,362,675 mn Qsum-vs-FY excess in NB151. Flagged for exclusion in clean-reconciliation sensitivity."),
        ("VCB", 2021, "AUDITED_FY_RECLASS_NB151_VS_OTHER",
         "Total interest expense Qsum = FY (-28,349,385 mn, diff = 0), NB152 diff = 0, NB153 diff = 0; NB151 diff (+12,876 mn, 0.05% of FY NB151) is pure audited-FY reclassification with other credit expense. Preserve published quarters."),
    ]
    rows = []
    for bank, yr, cause, detail in cases:
        sub = raw[(raw["bank"] == bank) & (raw["year"] == yr) & (raw["sheet"] == "Sheet1")]
        piv = sub.pivot_table(index="field_code", columns="quarter_raw", values="value_vnd_mn", aggfunc="first")
        def get_row(fc):
            r = piv.loc[fc]
            qsum = float(r[["Q1", "Q2", "Q3", "Q4"]].sum())
            fy = float(r["Hàng năm"])
            return qsum, fy, qsum - fy
        q151, f151, d151 = get_row("NB151_deposit_interest_expense")
        q152, f152, d152 = get_row("NB152_borrowing_interest_expense")
        q153, f153, d153 = get_row("NB153_issued_paper_interest_expense")
        qtot, ftot, dtot = get_row("1_2_Chi_ph_l_i_v_c_c_chi_ph_t_ng_t")
        rows.append(dict(
            bank=bank, year=yr,
            nb151_qsum_mn=round(q151, 3), nb151_fy_mn=round(f151, 3), nb151_diff_mn=round(d151, 3),
            nb151_diff_pct_of_fy=round(100.0 * d151 / f151, 4),
            nb152_diff_mn=round(d152, 3), nb153_diff_mn=round(d153, 3),
            total_interest_exp_diff_mn=round(dtot, 3),
            resolution_category=cause,
            resolution_evidence=detail,
        ))
    return rows


def main():
    frozen = pd.read_csv(FROZEN_INPUT)
    wide = pd.read_csv(WIDE_NEW)
    main20 = sorted(frozen.loc[frozen["eligible_main"] == True, "bank"].unique().tolist())

    # Verify STB quarterly NB151 against our visually verified H1 and FY figures (2020-2024)
    stb_hy = pd.read_csv(STB_HY)
    stb_fy = pd.read_csv(STB_FY)
    stb_q = wide[wide["bank"] == "STB"].copy()
    stb_check_rows = []
    for yr in range(2020, 2025):
        h1_sum = float(stb_q[stb_q["period"].isin([f"{yr}Q1", f"{yr}Q2"])]["NB151_deposit_interest_expense"].sum())
        fy_sum = float(stb_q[stb_q["year"] == yr]["NB151_deposit_interest_expense"].sum())
        v_h1 = float(stb_hy.loc[stb_hy["period"] == f"{yr}H1", "expense_6m_vnd_mn"].iloc[0])
        v_fy = float(stb_fy.loc[stb_fy["period"] == f"{yr}FY", "expense_12m_vnd_mn"].iloc[0])
        assert abs(h1_sum - v_h1) <= 2.0, f"STB {yr}H1 mismatch > 2 mn: {h1_sum} vs {v_h1}"
        assert abs(fy_sum - v_fy) <= 2.0, f"STB {yr}FY mismatch > 2 mn: {fy_sum} vs {v_fy}"
        stb_check_rows.append(dict(
            bank="STB", year=yr,
            fiinpro_q1_plus_q2_mn=round(h1_sum, 3), official_reviewed_h1_mn=round(v_h1, 3), h1_diff_mn=round(h1_sum - v_h1, 3),
            fiinpro_q1_to_q4_mn=round(fy_sum, 3), official_audited_fy_mn=round(v_fy, 3), fy_diff_mn=round(fy_sum - v_fy, 3),
        ))
    save_csv_safe(OUT_SUB / "stb_quarterly_vs_reviewed_h1_fy_check.csv", stb_check_rows)
    print("STB quarterly NB151 verified within <=2 VND mn of visually verified reviewed H1 and audited FY for ALL 5 years (2020-2024)!")

    # Build scope audit & 8-exception resolution tables
    scope_rows = build_scope_audit_table(main20)
    save_csv_safe(OUT_SUB / "audit_20bank_expense_scope_and_savings.csv", scope_rows)
    exc_rows = build_8_exceptions_table()
    save_csv_safe(OUT_SUB / "audit_nb151_8_exceptions_resolved.csv", exc_rows)

    scope_map = {r["bank"]: r["expense_scope_status"] for r in scope_rows}
    exc_set = {(r["bank"], r["year"]) for r in exc_rows}

    # Merge frozen panel (main 20 banks, 2019Q1-2024Q4) with new FiinPro quarterly fields
    # Correct catalog mapping in normalized panel (raw v1 kept immutable):
    # NB124 / 11.4 = margin deposits (Tien gui ky quy); NB125 / 11.5 = special-purpose deposits.
    # Preserve raw negative sign on IS26 (1.2 total interest expense) and provide separate positive magnitude column.
    wide_clean = wide.rename(columns={
        "NB124_specialized_capital_deposits": "NB124_margin_deposits",
        "NB125_margin_deposits": "NB125_special_purpose_deposits",
        "1_2_Chi_ph_l_i_v_c_c_chi_ph_t_ng_t": "IS26_total_interest_expense_raw_signed_mn",
        "2_1_Ti_n_g_i_c_a_c_c_t_ch_c_t_n_d_ng_kh_c": "BS_interbank_deposits_fiinpro_mn",
        "3_Ti_n_g_i_c_a_kh_ch_h_ng": "BS178_customer_deposits_fiinpro_mn",
    })
    wide_clean["IS26_total_interest_expense_abs_mn"] = -wide_clean["IS26_total_interest_expense_raw_signed_mn"]
    f20 = frozen[frozen["bank"].isin(main20)].copy()
    panel = f20.merge(wide_clean, on=["bank", "year", "period"], how="left")
    panel["tq"] = panel["year"] * 4 + panel["quarter"] - 1
    panel = panel.sort_values(["bank", "tq"]).reset_index(drop=True)

    # Exact 1-quarter lags within bank (only when tq - lag_tq == 1)
    # Use NEW exported BS178_customer_deposits_fiinpro_mn & BS_interbank_deposits_fiinpro_mn for new-analysis deposit averages;
    # preserve frozen customer_deposits_mn & interbank_deposits_mn as comparison fields.
    for col in ["total_assets_mn", "BS178_customer_deposits_fiinpro_mn", "BS_interbank_deposits_fiinpro_mn"]:
        lag_val = panel.groupby("bank")[col].shift(1)
        lag_tq = panel.groupby("bank")["tq"].shift(1)
        panel[f"lag_{col}"] = np.where((panel["tq"] - lag_tq) == 1, lag_val, np.nan)

    panel["all_deposits_fiinpro_mn"] = panel["BS178_customer_deposits_fiinpro_mn"] + panel["BS_interbank_deposits_fiinpro_mn"]
    panel["lag_all_deposits_fiinpro_mn"] = panel["lag_BS178_customer_deposits_fiinpro_mn"] + panel["lag_BS_interbank_deposits_fiinpro_mn"]
    panel["avg_total_assets_mn"] = (panel["total_assets_mn"] + panel["lag_total_assets_mn"]) / 2.0
    panel["avg_customer_deposits_mn"] = (panel["BS178_customer_deposits_fiinpro_mn"] + panel["lag_BS178_customer_deposits_fiinpro_mn"]) / 2.0
    panel["avg_all_deposits_mn"] = (panel["all_deposits_fiinpro_mn"] + panel["lag_all_deposits_fiinpro_mn"]) / 2.0

    # New permissible full-panel outcomes (explicitly NOT customer-only rates)
    panel["nb151_deposit_expense_mn"] = panel["NB151_deposit_interest_expense"]
    panel["log_deposit_expense"] = np.where(panel["nb151_deposit_expense_mn"] > 0, np.log(panel["nb151_deposit_expense_mn"]), np.nan)
    panel["log_avg_all_deposits"] = np.where(panel["avg_all_deposits_mn"] > 0, np.log(panel["avg_all_deposits_mn"]), np.nan)
    panel["log_avg_customer_deposits"] = np.where(panel["avg_customer_deposits_mn"] > 0, np.log(panel["avg_customer_deposits_mn"]), np.nan)
    panel["deposit_expense_assets_burden_pct"] = 400.0 * panel["nb151_deposit_expense_mn"] / panel["avg_total_assets_mn"]

    # Verified matched-scope quarterly accounting rate: ONLY populated for STB in 2020-2024 (2019 excluded; only 2020-2024 checked)
    panel["expense_scope_status"] = panel["bank"].map(scope_map)
    panel["stb_verified_all_deposit_rate_pct"] = np.where(
        (panel["expense_scope_status"] == "ALL_DEPOSIT_EXPLICIT_RECONCILED") & (panel["year"] >= 2020) & (panel["year"] <= 2024),
        400.0 * panel["nb151_deposit_expense_mn"] / panel["avg_all_deposits_mn"],
        np.nan,
    )

    # Alternative fixed 2020 exposure: mean(NB121 / BS178) using NEW exported BS178, labelled reported-line CASA (not harmonized broad CASA)
    panel["reported_line_casa_pct"] = 100.0 * panel["NB121_demand_deposits"] / panel["BS178_customer_deposits_fiinpro_mn"]
    base2020 = (
        panel[panel["year"] == 2020]
        .groupby("bank")["reported_line_casa_pct"]
        .mean()
        .rename("alt_reported_line_casa2020_pct")
    )
    panel = panel.merge(base2020, on="bank", how="left")

    # Exception flags
    panel["nb151_exception_bank_year"] = [int((b, y) in exc_set) for b, y in zip(panel["bank"], panel["year"])]
    panel["shb_nb153_reclass_flag"] = [int(b == "SHB" and y in (2021, 2022, 2023)) for b, y in zip(panel["bank"], panel["year"])]

    save_csv_safe(ROOT / "data/processed/fiinpro_new_quarterly_analysis_panel_20261208_v2.csv", panel.to_dict("records"))

    # Quick sanity check on main 2021-2024 sample (320 rows) and STB 2019 exclusion
    assert panel.loc[(panel["bank"] == "STB") & (panel["year"] == 2019), "stb_verified_all_deposit_rate_pct"].isna().all()
    m = panel[(panel["eligible_main"] == True) & (panel["year"] >= 2021) & (panel["year"] <= 2024)]
    assert len(m) == 320
    assert m["log_deposit_expense"].notna().sum() == 320
    assert m["log_avg_all_deposits"].notna().sum() == 320
    assert m["deposit_expense_assets_burden_pct"].notna().sum() == 320
    assert m["stb_verified_all_deposit_rate_pct"].notna().sum() == 16  # ONLY STB (16 main quarters; 20 total 2020-2024)
    assert m["alt_reported_line_casa2020_pct"].notna().sum() == 320
    max_exp_diff = float((m["alt_reported_line_casa2020_pct"] - m["pre_casa2020_pct"]).abs().max())
    print(f"Cleaned panel v2 built: total_rows={len(panel)}, main_2021_2024={len(m)}, "
          f"log_avg_all_deposits_nonnull={int(m['log_avg_all_deposits'].notna().sum())}, "
          f"verified_rate_rows_main={int(m['stb_verified_all_deposit_rate_pct'].notna().sum())} (STB 2020-2024 only; 2019 NA), "
          f"max|alt_reported_line_casa2020 - pre_casa2020|={max_exp_diff:.6f} pp")


if __name__ == "__main__":
    main()
