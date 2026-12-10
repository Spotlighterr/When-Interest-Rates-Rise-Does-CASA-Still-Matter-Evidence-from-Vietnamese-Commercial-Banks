"""Run `python qa/VERIFY_PACKAGE.py` in the extracted package root to validate SHA256 manifest."""
from pathlib import Path
import csv,hashlib,sys
root=Path(__file__).resolve().parents[1]
manifest=root/'MANIFEST_SHA256.csv'
rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig',newline='')))
fail=[]
for row in rows:
    p=root/row['path']
    if not p.is_file(): fail.append(('missing',row['path']))
    else:
        actual=hashlib.sha256(p.read_bytes()).hexdigest()
        if actual!=row['sha256']: fail.append(('hash_mismatch',row['path']))
print(f"Checked {len(rows)} files. Errors: {len(fail)}")
for reason,path in fail: print(reason,path)
sys.exit(1 if fail else 0)
