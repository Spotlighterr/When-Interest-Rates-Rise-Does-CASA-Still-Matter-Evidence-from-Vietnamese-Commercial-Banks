"""Resolve 20-bank official interest-expense note wording and ACB/HDB/EIB non-term savings split
using existing project caches (public_expense_collection, source_review, source_text, ocr_page_cache, native PDFs).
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


def list_existing_scope_files():
    print("=== Existing scope/expense summary files ===")
    for sub in ["outputs/public_expense_collection", "outputs/source_review", "outputs/vendor_intake"]:
        p = ROOT / sub
        if not p.exists():
            continue
        for f in sorted(p.rglob("*")):
            if f.is_file() and f.suffix.lower() in {".csv", ".json"} and any(
                k in f.name.lower() for k in ["scope", "expense", "summary", "audit", "queue", "status"]
            ):
                print(" ", f.relative_to(ROOT).as_posix(), f"({f.stat().st_size} B)")


def inspect_bank_expense_notes():
    frozen = pd.read_csv(ROOT / "data/processed/vendor/submission_20261207T165601055181Z/analysis_input.csv")
    main20 = sorted(frozen.loc[frozen["eligible_main"] == True, "bank"].unique().tolist())

    # Check outputs/source_text/*_ocr_batch_v1_pages.json and data/raw/reports native text
    st_dir = ROOT / "outputs/source_text"
    st_files = sorted(st_dir.glob("*_pages.json")) if st_dir.exists() else []
    print(f"\n=== source_text *_pages.json count: {len(st_files)} ===")

    # Also check data/processed/*expense*.csv or outputs/public_expense_collection
    exp_dir = ROOT / "outputs/public_expense_collection"
    if exp_dir.exists():
        for csvf in sorted(exp_dir.rglob("*.csv"))[:10]:
            try:
                df = pd.read_csv(csvf)
                print(f"  EXP_CSV {csvf.relative_to(ROOT).as_posix()}: rows={len(df)} cols={list(df.columns)[:8]}")
                if "bank" in df.columns and any("scope" in c.lower() or "label" in c.lower() for c in df.columns):
                    scols = [c for c in df.columns if any(k in c.lower() for k in ["bank", "scope", "label", "status", "note"])][:6]
                    print(df[scols].drop_duplicates().head(25).to_string(index=False))
            except Exception as e:
                print(f"  ERR {csvf.name}: {e}")

    # Check ACB, HDB, EIB customer deposit notes in native PDFs and ocr_page_cache
    print("\n=== ACB / HDB / EIB Non-Term Savings Split Check ===")
    for bank in ["ACB", "HDB", "EIB"]:
        pdfs = sorted((ROOT / "data/raw/reports").glob(f"{bank}_202[234]Q[24]_*.pdf"))
        found = False
        for p in reversed(pdfs):
            try:
                r = pypdf.PdfReader(str(p))
            except Exception:
                continue
            for idx, page in enumerate(r.pages, 1):
                txt = page.extract_text() or ""
                nt = norm(txt)
                if "tien gui cua khach hang" in nt and ("tiet kiem" in nt or "khong ky han" in nt):
                    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
                    rel = [ln for ln in lines if any(k in norm(ln) for k in ["khong ky han", "co ky han", "tiet kiem", "ky quy", "tien gui cua khach hang"])]
                    if len(rel) >= 3:
                        print(f"  {bank} [{p.name} p.{idx}]:")
                        for ln in rel[:10]:
                            print(f"    {ln[:100]}")
                        found = True
                        break
            if found:
                break
        if not found:
            # Check ocr_page_cache
            ocrs = sorted((ROOT / "outputs/ocr_page_cache").glob(f"{bank}_202[234]Q[24]_*"))
            for d in reversed(ocrs):
                for jf in sorted(d.glob("page_*_layout_v1.json")):
                    pno = int(jf.stem.split("_")[1])
                    if pno < 15:
                        continue
                    obj = json.loads(jf.read_text(encoding="utf-8"))
                    nt = norm(obj.get("text", ""))
                    if "tiet kiem" in nt and ("khong ky" in nt or "co ky" in nt):
                        lines = [l.get("text", "") for l in obj.get("lines", [])]
                        rel = [ln for ln in lines if any(k in norm(ln) for k in ["khong ky", "co ky", "tiet kiem", "khach hang"])]
                        if len(rel) >= 3:
                            print(f"  {bank} [OCR {d.name} p.{pno}]:")
                            for ln in rel[:10]:
                                print(f"    {ln[:100]}")
                            found = True
                            break
                if found:
                    break
        if not found:
            print(f"  {bank}: no native/OCR customer-deposit breakdown hit in 2022-2024 Q2/Q4")


if __name__ == "__main__":
    list_existing_scope_files()
    inspect_bank_expense_notes()
