"""Inspect the two new FiinPro Excel exports (6) and (7) without modifying them."""
from pathlib import Path
import openpyxl
import json

ROOT = Path(__file__).resolve().parents[1]
f6 = ROOT / "fiinpro/New folder/FiinProX_DE_Doanh_nghiep_20261208 (6).xlsx"
f7 = ROOT / "fiinpro/New folder/FiinProX_DE_Doanh_nghiep_20261208 (7).xlsx"

for label, fp in [("FILE6", f6), ("FILE7", f7)]:
    assert fp.exists(), f"Missing {fp}"
    wb = openpyxl.load_workbook(fp, read_only=True, data_only=True)
    print(f"=== {label}: {fp.name} | size={fp.stat().st_size} | sheets={wb.sheetnames} ===")
    for sname in wb.sheetnames:
        ws = wb[sname]
        rows = []
        for idx, row in enumerate(ws.iter_rows(min_row=1, max_row=14, max_col=15, values_only=True), 1):
            nonempty = [(c_i, v) for c_i, v in enumerate(row, 1) if v is not None]
            if nonempty:
                rows.append((idx, nonempty[:10]))
        print(f"  Sheet '{sname}' (max_row={ws.max_row}, max_col={ws.max_column}):")
        for r_i, vals in rows[:10]:
            print(f"    R{r_i}: {vals}")
    wb.close()
