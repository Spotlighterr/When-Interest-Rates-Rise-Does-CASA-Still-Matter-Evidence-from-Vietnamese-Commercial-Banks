"""Immutable intake, deduplication check, normalization, and Q-sum vs FY / NB121-125 audit
for newly supplied FiinPro Excel exports (6) and (7).

Preserves original Excel files untouched. Uses equality-asserted save_csv (never overwrites).
"""
from pathlib import Path
import csv
import hashlib
import json
import re
import stat
import openpyxl
from openpyxl.utils import get_column_letter
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
F6 = ROOT / "fiinpro/New folder/FiinProX_DE_Doanh_nghiep_20261208 (6).xlsx"
F7 = ROOT / "fiinpro/New folder/FiinProX_DE_Doanh_nghiep_20261208 (7).xlsx"
FROZEN_INPUT = ROOT / "data/processed/vendor/submission_20261207T165601055181Z/analysis_input.csv"
OUT_SUB = ROOT / "outputs/submission/agy_new_fiinpro_20261208"
OUT_SUB.mkdir(parents=True, exist_ok=True)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save_csv_safe(p: Path, rows: list[dict], readonly: bool = False) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys())
    str_rows = [{k: ("" if r[k] is None else str(r[k])) for k in fields} for r in rows]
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
    if readonly:
        p.chmod(stat.S_IREAD)


def parse_header(h: str):
    lines = [x.strip() for x in str(h).splitlines() if x.strip()]
    field_label = lines[0]
    scope = lines[1] if len(lines) > 1 else ""
    q_line = next((x for x in lines if x.startswith("Quý:")), "")
    y_line = next((x for x in lines if x.startswith("Năm:")), "")
    u_line = next((x for x in lines if x.startswith("Đơn vị:")), "")
    q_raw = q_line.replace("Quý:", "").strip()
    year = int(y_line.replace("Năm:", "").strip())
    unit = u_line.replace("Đơn vị:", "").strip()
    period_type = "FY" if q_raw == "Hàng năm" else "QUARTER"
    period = f"{year}FY" if period_type == "FY" else f"{year}{q_raw}"
    return field_label, scope, period_type, q_raw, year, period, unit


def field_code_from_label(label: str) -> str:
    m = re.match(r"^(\d+\.\d+|\d+)\.\s*(.*)$", label.strip())
    low = label.lower()
    if "18.1" in label or "trả lãi tiền gửi" in low:
        return "NB151_deposit_interest_expense"
    if "18.2" in label or "trả lãi tiền vay" in low:
        return "NB152_borrowing_interest_expense"
    if "18.3" in label or "giấy tờ có giá" in low:
        return "NB153_issued_paper_interest_expense"
    if "18.4" in label or "khác" in low and label.startswith("18."):
        return "NB154_other_credit_interest_expense"
    if "11.1" in label:
        return "NB121_demand_deposits"
    if "11.2" in label:
        return "NB122_term_deposits"
    if "11.3" in label:
        return "NB123_savings_deposits"
    if "11.4" in label:
        return "NB124_specialized_capital_deposits"
    if "11.5" in label:
        return "NB125_margin_deposits"
    # Fallback slug
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", label.strip())[:48].strip("_")
    return slug


def main():
    frozen = pd.read_csv(FROZEN_INPUT)
    main20 = sorted(frozen.loc[frozen["eligible_main"] == True, "bank"].unique().tolist())
    assert len(main20) == 20, f"Expected 20 main banks, got {len(main20)}"

    sha6, sha7 = sha256(F6), sha256(F7)
    wb6 = openpyxl.load_workbook(F6, data_only=True)
    wb7 = openpyxl.load_workbook(F7, data_only=True)

    # 1. Verify File7 Sheet1 duplicates File6 Sheet1
    ws6 = wb6["Sheet1"]
    ws7_1 = wb7["Sheet1"]
    dup_diffs = 0
    for r in range(8, ws6.max_row + 1):
        for c in range(1, ws6.max_column + 1):
            v6 = ws6.cell(r, c).value
            v7 = ws7_1.cell(r, c).value
            if v6 != v7:
                dup_diffs += 1
    print(f"File6 vs File7 Sheet1 data-cell differences (rows 8..{ws6.max_row}): {dup_diffs}")

    # 2. Extract all fields from File7 Sheet1 and SHEET 5 for the 20 main banks
    raw_rows = []
    field_inventory = {}
    for sheet_name in ["Sheet1", "SHEET 5"]:
        ws = wb7[sheet_name]
        headers = {c: ws.cell(8, c).value for c in range(5, ws.max_column + 1)}
        # Map bank rows
        bank_rows = {}
        for r in range(9, ws.max_row + 1):
            code = ws.cell(r, 2).value
            if code and str(code).strip() in main20:
                bank_rows[str(code).strip()] = r
        assert sorted(bank_rows.keys()) == main20, f"Missing banks in {sheet_name}: {set(main20)-set(bank_rows)}"

        for c, h in headers.items():
            if not h:
                continue
            flabel, scope, ptype, q_raw, year, period, unit = parse_header(h)
            fcode = field_code_from_label(flabel)
            field_inventory.setdefault((sheet_name, fcode, flabel), 0)
            field_inventory[(sheet_name, fcode, flabel)] += 1
            col_let = get_column_letter(c)
            for bank in main20:
                r = bank_rows[bank]
                val = ws.cell(r, c).value
                raw_rows.append(dict(
                    source_file=F7.name,
                    source_sha256=sha7,
                    duplicate_source_file=F6.name if sheet_name == "Sheet1" else "",
                    duplicate_source_sha256=sha6 if sheet_name == "Sheet1" else "",
                    sheet=sheet_name,
                    cell=f"{col_let}{r}",
                    bank=bank,
                    field_code=fcode,
                    raw_field_label=flabel,
                    report_scope=scope,
                    period_type=ptype,
                    quarter_raw=q_raw,
                    year=year,
                    period=period,
                    raw_unit=unit,
                    raw_value_vnd="" if val is None else val,
                    value_vnd_mn="" if val is None else round(float(val) / 1e6, 6),
                ))

    wb6.close()
    wb7.close()

    print("=== Field Inventory ===")
    for (sn, fc, fl), cnt in sorted(field_inventory.items()):
        print(f"  [{sn}] {fc} | {fl} | cols={cnt}")

    save_csv_safe(ROOT / "data/raw/extracts/fiinpro_new_intake_20261208_v1.csv", raw_rows, readonly=True)

    df = pd.DataFrame(raw_rows)
    df["value_vnd_mn"] = pd.to_numeric(df["value_vnd_mn"], errors="coerce")
    df["raw_value_vnd"] = pd.to_numeric(df["raw_value_vnd"], errors="coerce")

    # Save normalized wide quarterly table (2019Q1-2024Q4, 20 banks = 480 rows)
    qdf = df[df["period_type"] == "QUARTER"].copy()
    wide_q = qdf.pivot_table(index=["bank", "year", "period"], columns="field_code", values="value_vnd_mn", aggfunc="first").reset_index()
    wide_q = wide_q.sort_values(["bank", "period"]).reset_index(drop=True)
    save_csv_safe(ROOT / "data/processed/fiinpro_new_quarterly_wide_20261208_v1.csv", wide_q.to_dict("records"))

    # 3. Audit NB151 Q1+Q2+Q3+Q4 vs FY (2019-2024, highlight 2021-2024 main window)
    nb151 = df[df["field_code"] == "NB151_deposit_interest_expense"].copy()
    audit_qsum = []
    for bank in main20:
        for yr in range(2019, 2025):
            sub = nb151[(nb151["bank"] == bank) & (nb151["year"] == yr)]
            qvals = {r["quarter_raw"]: r["value_vnd_mn"] for _, r in sub[sub["period_type"] == "QUARTER"].iterrows()}
            fy_s = sub[sub["period_type"] == "FY"]["value_vnd_mn"]
            fy_val = float(fy_s.iloc[0]) if len(fy_s) and pd.notna(fy_s.iloc[0]) else None
            q_list = [qvals.get(q) for q in ["Q1", "Q2", "Q3", "Q4"]]
            if all(v is not None and pd.notna(v) for v in q_list):
                qsum = sum(float(v) for v in q_list)
            else:
                qsum = None
            diff = (qsum - fy_val) if (qsum is not None and fy_val is not None) else None
            audit_qsum.append(dict(
                bank=bank, year=yr, in_main_2021_2024=int(2021 <= yr <= 2024),
                q1_mn=qvals.get("Q1"), q2_mn=qvals.get("Q2"), q3_mn=qvals.get("Q3"), q4_mn=qvals.get("Q4"),
                qsum_mn=round(qsum, 3) if qsum is not None else "",
                fy_mn=round(fy_val, 3) if fy_val is not None else "",
                diff_qsum_minus_fy_mn=round(diff, 3) if diff is not None else "",
                abs_diff_gt_2mn=int(diff is not None and abs(diff) > 2.0),
            ))
    save_csv_safe(OUT_SUB / "audit_nb151_qsum_vs_fy.csv", audit_qsum)

    exc = [r for r in audit_qsum if r["in_main_2021_2024"] == 1 and r["abs_diff_gt_2mn"] == 1]
    print(f"=== Main 2021-2024 NB151 Q-sum vs FY exceptions (>2 VND mn): {len(exc)} of 80 ===")
    for r in exc:
        print(f"  {r['bank']} {r['year']}: Qsum={r['qsum_mn']} FY={r['fy_mn']} diff={r['diff_qsum_minus_fy_mn']}")

    # 4. Audit NB121-125 vs frozen analysis_input.csv (2021-2024, 320 cells)
    m21 = wide_q[(wide_q["year"] >= 2021) & (wide_q["year"] <= 2024)].merge(
        frozen[["bank", "period", "reported_nonterm_deposits_mn", "customer_deposits_mn", "nonterm_definition_status"]],
        on=["bank", "period"], how="left"
    )
    nb121_cols = [c for c in wide_q.columns if c.startswith("NB12")]
    summary = {
        "file6_sha256": sha6,
        "file7_sha256": sha7,
        "file6_vs_file7_sheet1_diffs": dup_diffs,
        "main20_banks": main20,
        "main_2021_2024_rows": len(m21),
        "nb151_nonnull_main": int(m21["NB151_deposit_interest_expense"].notna().sum()),
        "nb151_zero_main": int((m21["NB151_deposit_interest_expense"] == 0).sum()),
        "nb151_negative_main": int((m21["NB151_deposit_interest_expense"] < 0).sum()),
        "nb123_zero_main": int((m21["NB123_savings_deposits"] == 0).sum()) if "NB123_savings_deposits" in m21 else None,
        "nb151_exceptions_gt_2mn_count": len(exc),
        "nb121_exact_match_within_1mn": int(((m21["NB121_demand_deposits"] - m21["reported_nonterm_deposits_mn"]).abs() <= 1.0).sum()),
        "nb121_mismatch_banks": sorted(m21.loc[(m21["NB121_demand_deposits"] - m21["reported_nonterm_deposits_mn"]).abs() > 1.0, "bank"].unique().tolist()),
    }
    (OUT_SUB / "intake_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("=== Intake Summary ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
