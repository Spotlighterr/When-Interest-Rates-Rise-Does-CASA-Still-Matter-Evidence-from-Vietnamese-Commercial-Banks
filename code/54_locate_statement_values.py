"""Locate table cells in OCR coordinates. All outputs are review candidates.

No numerical glyph corrections, guessed units, interpolation or automatic
promotion to the research panel. Candidate rows retain raw words and page hashes.
"""
from pathlib import Path
from difflib import SequenceMatcher
from statistics import median
import csv
import hashlib
import json
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]


def fold(text):
    text = ''.join(c for c in unicodedata.normalize('NFD', text.lower())
                   if unicodedata.category(c) != 'Mn').replace('đ', 'd')
    # These substitutions classify LABELS only. Raw numeric strings are never corrected.
    text = re.sub(r'\bkh[06]ng\b', 'khong', text)
    return re.sub(r'\bc[06]\b', 'co', text)


def compact(text):
    return re.sub('[^a-z]', '', fold(text))


def score(text, targets):
    return max(SequenceMatcher(None, compact(text), compact(t)).ratio() for t in targets)


def number(text):
    value = text.strip()
    if not re.fullmatch(r'\(?-?\d{1,3}(?:[.,]\d{3})+\)?|\(?\d{1,6}\)?', value):
        return None
    parsed = int(value.replace('.', '').replace(',', '').strip('()'))
    return -parsed if value.startswith('(') else parsed


def table_rows(page):
    words = [word for line in page.get('lines', []) for word in line['words']]
    if not words:
        return []
    # Printed tables align the right edges of numeric columns. A missing OCR
    # value in the current column must NEVER fall back to the comparative value.
    edges = sorted(w['x']+w['width'] for w in words
                   if w['x'] > .43*page['image_width'] and number(w['text']) is not None
                   and ('.' in w['text'] or ',' in w['text']))
    clusters = []
    edge_tolerance = .022*page['image_width']
    for edge in edges:
        if clusters and abs(edge-median(clusters[-1])) < edge_tolerance:
            clusters[-1].append(edge)
        else:
            clusters.append([edge])
    frequent = [cluster for cluster in clusters if len(cluster) >= max(3, len(edges)*.12)]
    if not frequent:
        return []
    column_edges = sorted(median(c) for c in frequent)
    current_edge = column_edges[0]
    tolerance = max(5, median(w['height'] for w in words) * .5)
    groups = []
    for word in sorted(words, key=lambda w: w['y']+w['height']/2):
        mid = word['y']+word['height']/2
        if groups and abs(mid-groups[-1]['mid']) <= tolerance:
            groups[-1]['words'].append(word)
            groups[-1]['mid'] = median(w['y']+w['height']/2 for w in groups[-1]['words'])
        else:
            groups.append(dict(mid=mid, words=[word]))
    result = []
    for group in groups:
        row = sorted(group['words'], key=lambda w: w['x'])
        cells = [(w, number(w['text'])) for w in row if w['x'] > .43*page['image_width']]
        cells = [(w, n) for w, n in cells if n is not None]
        current = [(w,n) for w,n in cells if abs(w['x']+w['width']-current_edge) < edge_tolerance]
        if len(current) != 1:
            continue
        cells = current + [(w,n) for w,n in cells if w['x'] > current[0][0]['x']+current[0][0]['width']]
        first_x = cells[0][0]['x']
        label = ' '.join(w['text'] for w in row if w['x'] < first_x-3)
        result.append(dict(label=label, y=group['mid'],
                           values=[v for _, v in cells], raw_cells=[w['text'] for w, _ in cells],
                           cell_x=[w['x'] for w, _ in cells],
                           label_x=min((w['x'] for w in row if w['x'] < first_x-3), default=0)))
    return result


def classify(label):
    text = fold(label)
    # Long prose rows and section descriptions must not be treated as table cells.
    if len(text) > 95:
        return ''
    if score(label, ['tien gui cua khach hang']) >= .80:
        return 'customer_deposits'
    if score(label, ['tong tai san', 'tong tai san co', 'tong cong tai san']) >= .80:
        return 'total_assets'
    if score(label, ['cho vay khach hang']) >= .83:
        return 'loan_balance_requires_gross_net_review'
    if score(label, ['du phong rui ro cho vay khach hang', 'du phong rui ro cho vay khach hang (*)']) >= .80:
        return 'loan_loss_allowance'
    if 'tietki' in compact(text):
        if 'khong' in text or 'kkh' in compact(text):
            return 'nonterm_savings_vnd' if 'vnd' in text else 'nonterm_savings_fx'
        if 'ckh' in compact(text) or re.search(r'\bco\b', text):
            return 'term_savings_vnd' if 'vnd' in text else 'term_savings_fx'
        return 'savings_definition_review'
    if 'kkh' in compact(text) and 'khong' not in text:
        return 'reported_demand_vnd' if 'vnd' in text else 'reported_demand_fx'
    if 'khong' in text and score(label, ['tien gui khong ky han', 'tien gui khong ky han bang vnd',
                                         'tien gui khong ky han bang ngoai te']) >= .66:
        suffix = '_vnd' if 'vnd' in text else '_fx' if score(label[-14:], ['bang ngoai te', 'ngoai te']) >= .6 else ''
        return 'reported_demand'+suffix
    if 'quy' in text and score(label, ['tien gui ky quy', 'tien ky quy', 'tien ky quy bang vnd', 'tien ky quy bang ngoai te']) >= .55:
        return 'margin_deposits_vnd' if 'vnd' in text else 'margin_deposits_fx' if 'ngo' in text else 'margin_deposits'
    if 'chuyen' in text and score(label, ['tien gui von chuyen dung', 'tien gui chuyen dung',
                     'tien gui von chuyen dung bang vnd', 'tien gui von chuyen dung bang ngoai te']) >= .70:
        return 'special_deposits_vnd' if 'vnd' in text else 'special_deposits_fx' if 'ngo' in text else 'special_deposits'
    if 'khong' not in text and score(label, ['tien gui co ky han', 'tien gui co ky han bang vnd',
                    'tien gui co ky han bang ngoai te']) >= .67:
        suffix = '_vnd' if 'vnd' in text else '_fx' if score(label[-14:], ['bang ngoai te', 'ngoai te']) >= .6 else ''
        return 'term_deposits'+suffix
    if score(label, ['tra lai tien gui', 'chi phi lai tien gui']) >= .78:
        return 'deposit_interest_expense_basis_and_scope_pending'
    if score(label, ['tong', 'tong cong', 'cong']) >= .72:
        return 'table_total_pending_context'
    return ''


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    sources = read(ROOT / 'data/processed/public_native_source_coverage_v1.csv')
    candidates = []
    for source in sources:
        sid = source['source_id']
        cache = ROOT / f'outputs/ocr_page_cache/{sid}'
        for path in sorted(cache.glob('page_*_layout_v1.json')):
            try:
                page = json.loads(path.read_text(encoding='utf-8'))
            except json.JSONDecodeError:
                continue  # A worker may still be writing this page; next run will read it.
            assert page['report_sha256'] == source['report_sha256']
            footer_words = [w['text'] for l in page['lines'] for w in l['words']
                            if w['y'] > .92*page['image_height'] and .25*page['image_width'] < w['x'] < .75*page['image_width']
                            and re.fullmatch(r'\d{1,3}', w['text'])]
            for row in table_rows(page):
                kind = classify(row['label'])
                if not kind:
                    continue
                candidates.append(dict(bank=source['bank'], period=source['period'], source_id=sid,
                     pdf_page=page['pdf_page'], printed_page_candidate=';'.join(footer_words),
                     kind=kind, raw_label=row['label'], raw_current_candidate=row['raw_cells'][0],
                     current_number_candidate=row['values'][0], all_raw_cells=json.dumps(row['raw_cells']),
                     all_number_candidates=json.dumps(row['values']), y=row['y'], label_x=row['label_x'],
                     numeric_cell_x=json.dumps(row['cell_x']), report_sha256=source['report_sha256'],
                     ocr_page_file=path.relative_to(ROOT).as_posix(),
                     ocr_page_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                     source_url=source['source_url'], raw_unit='', expense_basis='',
                     verification_status='OCR_CANDIDATE_NOT_RESEARCH_DATA'))
    if not candidates:
        raise ValueError('No candidates found')
    output = ROOT / 'data/processed/public_ocr_value_candidates_v1.csv'
    with output.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(candidates[0]))
        writer.writeheader()
        writer.writerows(candidates)
    print(json.dumps(dict(candidate_cells=len(candidates), documents=len({r['source_id'] for r in candidates}),
                          verified_observations=0), indent=2))


if __name__ == '__main__':
    main()
