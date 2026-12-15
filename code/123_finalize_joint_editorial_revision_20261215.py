"""Apply reviewed AGY paragraph replacements before the existing document build."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source_path = ROOT / 'code/121_apply_joint_reviews_20261215.py'
source = source_path.read_text(encoding='utf-8')
anchor = '# --- Uniform formatting pass: zero bold/italic in body paragraphs and ALL table cells ---'
assert source.count(anchor) == 1
patch = '''
editorial_changes = json.loads((ROOT / 'docs/joint_editorial_patch_20261215.json').read_text(encoding='utf-8'))
editorial_delta = 0
for edit in editorial_changes:
    assert not edit['old'].startswith('AI-use disclosure:')
    matches = [p for p in doc.paragraphs if p.text == edit['old']]
    assert len(matches) == 1, (len(matches), edit['old'][:120])
    matches[0].text = edit['new']
    editorial_delta += len(edit['new'].split()) - len(edit['old'].split())
(OUT / 'editorial_changes.json').write_text(json.dumps({'paragraphs_changed': len(editorial_changes), 'word_delta': editorial_delta}, indent=2), encoding='utf-8')
'''
exec(compile(source.replace(anchor, patch + '\n' + anchor), str(source_path), 'exec'))
