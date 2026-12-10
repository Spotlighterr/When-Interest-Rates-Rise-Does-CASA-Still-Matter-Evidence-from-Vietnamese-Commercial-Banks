"""Check EIB, HDB, TCB interest-expense note labels and ACB, HDB, EIB non-term savings disclosure
from existing processed files, source_review, and source_text caches.
"""
from pathlib import Path
import json
import unicodedata
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def norm(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c)
    ).replace("đ", "d")


def main():
    # 1. Existing agent_event_expense_review_20261207_summary.json
    rev = ROOT / "outputs/source_review/agent_event_expense_review_20261207_summary.json"
    if rev.exists():
        print("=== agent_event_expense_review_20261207_summary.json ===")
        print(rev.read_text(encoding="utf-8"))

    # 2. Check TCB, HDB, EIB in outputs/source_text/*_pages.json for interest expense note
    print("\n=== TCB / HDB / EIB Interest Expense Note Wording (source_text) ===")
    st = ROOT / "outputs/source_text"
    for bank in ["TCB", "HDB", "EIB"]:
        files = sorted(st.glob(f"{bank}_202[234]*_pages.json")) + sorted(st.glob(f"{bank}_*_pages.json"))
        seen = set()
        found = False
        for f in reversed(files):
            if f.name in seen:
                continue
            seen.add(f.name)
            try:
                pages = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(pages, dict):
                pages = pages.get("pages", [])
            for p in pages:
                txt = p.get("text", "") if isinstance(p, dict) else str(p)
                nt = norm(txt)
                if ("chi phi lai" in nt or "tra lai tien gui" in nt or "interest and similar expenses" in nt) and (
                    "giay to co gia" in nt or "valuable papers" in nt or "tien vay" in nt
                ):
                    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
                    rel = [ln for ln in lines if any(k in norm(ln) for k in ["tien gui", "deposit", "chi phi lai", "tra lai", "interest"])]
                    if len(rel) >= 2:
                        print(f"  {bank} [{f.name} p.{p.get('page', p.get('pdf_page', '?'))}]:")
                        for ln in rel[:6]:
                            print(f"    {ln[:100]}")
                        found = True
                        break
            if found:
                break
        if not found:
            print(f"  {bank}: no hit in {len(files)} source_text files")

    # 3. Check ACB, HDB, EIB customer-deposit note wording in source_text and data/processed
    print("\n=== ACB / HDB / EIB Non-Term Savings Split Check (source_text + data/processed) ===")
    for bank in ["ACB", "HDB", "EIB"]:
        pfiles = sorted((ROOT / "data/processed").glob(f"{bank}_*"))
        print(f"  {bank} data/processed files: {[f.name for f in pfiles[:8]]}")
        files = sorted(st.glob(f"{bank}_202[234]*_pages.json"))
        found = False
        for f in reversed(files):
            try:
                pages = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if isinstance(pages, dict):
                pages = pages.get("pages", [])
            for p in pages:
                txt = p.get("text", "") if isinstance(p, dict) else str(p)
                nt = norm(txt)
                if "tien gui cua khach hang" in nt and ("khong ky han" in nt or "tiet kiem" in nt):
                    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
                    rel = [ln for ln in lines if any(k in norm(ln) for k in ["khong ky han", "co ky han", "tiet kiem", "ky quy", "khach hang"])]
                    if len(rel) >= 3:
                        print(f"  {bank} [{f.name} p.{p.get('page', p.get('pdf_page', '?'))}]:")
                        for ln in rel[:10]:
                            print(f"    {ln[:100]}")
                        found = True
                        break
            if found:
                break
        if not found:
            print(f"  {bank}: no customer-deposit breakdown in source_text")


if __name__ == "__main__":
    main()
