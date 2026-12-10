"""Versioned editorial derivative; preserve the source article and all estimates."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, collections, hashlib, json, re, unicodedata
from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
TRANSLATE = str.maketrans({
    '\u2013': '-', '\u2014': '-', '\u2212': '-', '\u2010': '-',
    '\u2011': '-', '\u2018': "'", '\u2019': "'", '\u201c': '"',
    '\u201d': '"', '\u2026': '...', '\u00a0': ' ', '\u202f': ' ',
    '\u00d7': '*', '\u0394': 'Delta ', '\u03b2': 'beta',
})

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def normalize(text):
    text = text.translate(TRANSLATE)
    # Only ordinary prose tokens, never dataset identifiers or file paths.
    text = re.sub(r'\b(December|recorded|links|fixed|nonquarantined|and|the|not|all|complete|use)(?=\d)', r'\1 ', text)
    text = text.replace('is+', 'is +')
    text = re.sub(r'\b(Workbook|duplicates)(?=\d)', r'\1 ', text)
    text = text.replace('BVBank(formerly', 'BVBank (formerly')
    text = text.replace('NB121(reported', 'NB121 (reported').replace('RT0295(reported', 'RT0295 (reported')
    text = text.replace('RT0287(average', 'RT0287 (average').replace('cost,TTM', 'cost, TTM')
    text = text.replace('workbook,sheet,Excel address,period header,scope,unit', 'workbook, sheet, Excel address, period header, scope, unit')
    return text

def main():
    a = argparse.ArgumentParser()
    a.add_argument('--version', type=int, default=20)
    a.add_argument('--edits', required=True)
    args = a.parse_args()
    source = ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v19.docx'
    target = source.with_name(f'Group2_Phase2_v{args.version}.docx')
    if target.exists():
        raise FileExistsError(target)
    source_hash = sha(source)
    doc = Document(source)
    changes = []
    figure_root = ROOT/'outputs/drafts/2026-12-09_plain_figures_v1'
    figure_names = ['group_trends.png','event_studies.png','joint_cost_quantity_changes.png',
                    'fig_new_fiinpro_event_studies_and_trends.png']
    for shape, name in zip(doc.inline_shapes, figure_names):
        rid = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
        doc.part.related_parts[rid]._blob = (figure_root/name).read_bytes()
    edit_obj = json.loads((ROOT/args.edits).read_text(encoding='utf-8-sig'))
    edits = edit_obj if isinstance(edit_obj, list) else edit_obj.get('edits', edit_obj.get('replacements', []))
    for edit in edits:
        old, new = edit['old'], edit['new']
        matches = [p for p in doc.paragraphs if p.text == old]
        if len(matches) != 1:
            raise ValueError(f'Expected exactly one paragraph match: {old[:100]} ({len(matches)})')
        p = matches[0]
        if p._p.xpath('.//w:drawing'):
            raise ValueError('Do not replace a drawing paragraph')
        p.text = new
        changes.append(dict(old=old, new=new, reason=edit.get('reason', 'AGY editorial review')))
    for part in doc.part.package.parts:
        element = getattr(part, '_element', None)
        if element is None:
            continue
        # Work at XML text nodes to preserve embedded drawings, fields and tables.
        for node in element.iter(qn('w:t')):
            old = node.text or ''
            new = normalize(old)
            if new != old:
                node.text = new
                changes.append(dict(old=old, new=new, reason='ASCII punctuation or explicit word spacing'))
        for name in ('w:b', 'w:bCs'):
            for node in element.iter(qn(name)):
                node.set(qn('w:val'), '0')
    for style in doc.styles:
        if hasattr(style, 'font'):
            style.font.bold = False
    doc.save(target)
    assert sha(source) == source_hash
    check = Document(target)
    assert len(check.tables) == len(doc.tables) == 8
    assert len(check.inline_shapes) == 4
    text_nodes = [t.text or '' for part in check.part.package.parts
                  if getattr(part, '_element', None) is not None
                  for t in part._element.iter(qn('w:t'))]
    full_text = '\n'.join(text_nodes)
    bad = {ch: n for ch, n in collections.Counter(full_text).items()
           if ord(ch) > 127 and not unicodedata.category(ch).startswith(('L', 'M'))}
    assert not bad, bad
    # All remaining non-ASCII letters must be proper names, not math symbols.
    assert not any('\u0370' <= ch <= '\u03ff' for ch in full_text)
    bold_nodes = [n for part in check.part.package.parts if getattr(part, '_element', None) is not None
                  for tag in ('w:b', 'w:bCs') for n in part._element.iter(qn(tag))
                  if n.get(qn('w:val'), '1') not in ('0', 'false', 'off')]
    assert not bold_nodes
    meta = json.loads(source.with_name('article_build_v19.json').read_text(encoding='utf-8'))
    meta.update(created_at_utc=datetime.now(timezone.utc).isoformat(),
                document=target.relative_to(ROOT).as_posix(), sha256=sha(target),
                editorial_source=source.relative_to(ROOT).as_posix(),
                editorial_edits=args.edits, no_bold=True, ascii_punctuation=True,
                pdf_export_and_visual_check_pending=True)
    meta.pop('review_record', None)
    start = next(i for i,p in enumerate(check.paragraphs) if p.text == '1. Introduction')
    end = next(i for i,p in enumerate(check.paragraphs) if p.text == 'Individual contribution and AI-use disclosure')
    body = [p.text for p in check.paragraphs[start:end] if p.style.name == 'Normal']
    # This derivative count includes prose/table/figure captions, explicitly recorded.
    meta['editorial_body_words_including_captions'] = sum(len(t.split()) for t in body)
    assert 6000 <= meta['editorial_body_words_including_captions'] <= 8000
    meta['narrative_words_excluding_abstract_references_appendix'] = sum(
        len(t.split()) for t in body if not t.startswith(('Notes:', 'Table ', 'Figure ')))
    meta['word_count_method'] = 'Normal body paragraphs in Sections 1-8, excluding headings, notes, table/figure captions, tables, abstract, references, appendices and disclosure'
    abstract_start = next(i for i,p in enumerate(check.paragraphs) if p.text == 'Abstract')
    meta['abstract_words'] = len(check.paragraphs[abstract_start+1].text.split())
    target.with_name(f'article_build_v{args.version}.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    audit = dict(source_sha256=source_hash, target_sha256=sha(target),
                 no_bold=True, non_ascii_punctuation=bad, tables=8, figures=4,
                 scientific_inputs_and_results_changed=False,
                 plain_font_figures=figure_names, changes=changes)
    target.with_name(f'editorial_changes_v{args.version}.json').write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps({k:v for k,v in audit.items() if k != 'changes'}, indent=2))

if __name__ == '__main__':
    main()
