"""Audit:
1. The 8 NB151 Q-sum vs FY exceptions (checking FiinPro 1.2/18.1/18.2/18.3 + official PDFs/OCR caches).
2. All 20 main banks' official interest-expense note wording from existing source_text / ocr_page_cache / native PDFs.
3. NB123 non-zero banks and ACB/HDB/EIB non-term savings disclosure in existing caches.
"""
from pathlib import Path
import json
import re
import unicodedata
import pandas as pd
import pypdf

ROOT = Path(__file__).resolve().parents[1]
OUT_SUB = ROOT / "outputs/submission/agy_new_fiinpro_20261208"


def norm(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c)
    ).replace("đ", "d")


def audit_8_exceptions():
    raw = pd.read_csv(ROOT / "data/raw/extracts/fiinpro_new_intake_20261208_v1.csv")
    raw["value_vnd_mn"] = pd.to_numeric(raw["value_vnd_mn"], errors="coerce")
    cases = [
        ("ABB", 2022), ("CTG", 2021), ("CTG", 2022), ("CTG", 2023),
        ("SHB", 2021), ("SHB", 2022), ("SHB", 2023), ("VCB", 2021),
    ]
    print("=== 1. FiinPro Component Breakdown for 8 NB151 Exceptions ===")
    for bank, yr in cases:
        sub = raw[(raw["bank"] == bank) & (raw["year"] == yr) & (raw["sheet"] == "Sheet1")]
        piv = sub.pivot_table(index="field_code", columns="quarter_raw", values="value_vnd_mn", aggfunc="first")
        cols = [c for c in ["Q1", "Q2", "Q3", "Q4", "Hàng năm"] if c in piv.columns]
        piv = piv[cols].copy()
        if all(q in piv.columns for q in ["Q1", "Q2", "Q3", "Q4"]):
            piv["Qsum"] = piv[["Q1", "Q2", "Q3", "Q4"]].sum(axis=1)
            if "Hàng năm" in piv.columns:
                piv["Qsum-FY"] = piv["Qsum"] - piv["Hàng năm"]
        print(f"\n--- {bank} {yr} ---")
        for fc in ["1_2_Chi_ph_l_i_v_c_c_chi_ph_t_ng_t", "NB151_deposit_interest_expense",
                   "NB152_borrowing_interest_expense", "NB153_issued_paper_interest_expense"]:
            if fc in piv.index:
                r = piv.loc[fc]
                print(f"  {fc[:22]:22s} | Q1={r.get('Q1',0):11.1f} Q2={r.get('Q2',0):11.1f} Q3={r.get('Q3',0):11.1f} Q4={r.get('Q4',0):11.1f} | Qsum={r.get('Qsum',0):12.1f} FY={r.get('Hàng năm',0):12.1f} diff={r.get('Qsum-FY',0):+11.1f}")


def audit_nb123():
    wide = pd.read_csv(ROOT / "data/processed/fiinpro_new_quarterly_wide_20261208_v1.csv")
    m = wide[(wide["year"] >= 2021) & (wide["year"] <= 2024)]
    print("\n=== 2. NB123 (11.3 Savings) Non-Zero Banks in 2021-2024 ===")
    nz = m[m["NB123_savings_deposits"].fillna(0) != 0]
    print(nz.groupby("bank")["NB123_savings_deposits"].agg(["count", "min", "max"]))


def scan_official_expense_labels():
    print("\n=== 3. Scanning Official Reports (native PDF + source_text + ocr_page_cache) for 20-Bank Expense Note Wording ===")
    frozen = pd.read_csv(ROOT / "data/processed/vendor/submission_20261207T165601055181Z/analysis_input.csv")
    main20 = sorted(frozen.loc[frozen["eligible_main"] == True, "bank"].unique().tolist())

    # Check existing source_pages and native PDFs for 2022Q2/2023Q2/2023Q4/2024Q2/2024Q4
    reports_dir = ROOT / "data/raw/reports"
    ocr_dir = ROOT / "outputs/ocr_page_cache"
    results = []

    for bank in main20:
        # Prefer 2023Q4, 2024Q4, 2023Q2, 2022Q4, 2022Q2 PDFs
        pdfs = sorted(reports_dir.glob(f"{bank}_202[234]Q[24]_*.pdf"))
        if not pdfs:
            pdfs = sorted(reports_dir.glob(f"{bank}_202*Q*_*.pdf"))
        found_lines = []
        source_used = ""
        method_used = ""

        # First try native PDF text via pypdf (fast)
        for p in reversed(pdfs):
            try:
                r = pypdf.PdfReader(str(p))
            except Exception:
                continue
            text_hits = []
            for idx, page in enumerate(r.pages, 1):
                txt = page.extract_text() or ""
                if len(txt) < 40:
                    continue
                nt = norm(txt)
                if ("chi phi lai" in nt or "tra lai tien gui" in nt) and ("giay to co gia" in nt or "tien vay" in nt):
                    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
                    for i, ln in enumerate(lines):
                        if any(k in norm(ln) for k in ["tien gui", "chi phi lai", "tra lai"]):
                            text_hits.append((idx, ln))
                    if text_hits:
                        source_used = p.name
                        method_used = "pypdf_native"
                        found_lines = text_hits[:12]
                        break
            if found_lines:
                break

        # If scanned PDF, check ocr_page_cache
        if not found_lines:
            ocrs = sorted(ocr_dir.glob(f"{bank}_202[234]Q[24]_*")) + sorted(ocr_dir.glob(f"{bank}_202*Q*_*"))
            for d in reversed(ocrs):
                for jf in sorted(d.glob("page_*_layout_v1.json")):
                    pno = int(jf.stem.split("_")[1])
                    if pno < 20:
                        continue
                    obj = json.loads(jf.read_text(encoding="utf-8"))
                    txt = obj.get("text", "")
                    nt = norm(txt)
                    if ("chi phi lai" in nt or "tra lai" in nt) and ("giay to" in nt or "phat hanh" in nt):
                        lines = [l.get("text", "") for l in obj.get("lines", [])]
                        hits = [(pno, ln) for ln in lines if any(k in norm(ln) for k in ["tien gui", "gui cua", "chi phi lai", "tra lai", "tctd", "khach hang", "giay to"])]
                        if hits:
                            source_used = d.name
                            method_used = "ocr_page_cache"
                            found_lines = hits[:12]
                            break
                if found_lines:
                    break

        results.append(dict(bank=bank, source=source_used, method=method_used, n_pdfs=len(pdfs), sample=found_lines[:6]))
        sample_str = " | ".join(f"p{p}:{s[:65]}" for p, s in found_lines[:4])
        print(f"  {bank}: [{method_used or 'NONE'}] {source_used} -> {sample_str}")

    (OUT_SUB / "raw_scope_scan_20banks.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    audit_8_exceptions()
    audit_nb123()
    scan_official_expense_labels()
