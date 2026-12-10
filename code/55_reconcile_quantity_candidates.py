"""Reconcile OCR quantity candidates with reported customer-deposit totals.

Outputs remain provisional review data. No candidate is automatically written
into the verified panel. Numerical agreement does not prove CASA scope or OCR accuracy.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import hashlib
import importlib.util
import json
import re

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('locate', ROOT / 'code/54_locate_statement_values.py')
locate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(locate)


def unit_line(text):
    folded = locate.fold(text)
    if len(folded) > 130:
        return None
    # A numeric-table unit or an explicit presentation declaration is required.
    compact = locate.compact(text)
    if compact in ('vndmillion', 'millionvnd'):
        return ('VND million', 1.0)
    if re.search(r'\btri.{0,2}u\b', folded) and ('vnd' in folded or 'don vi' in folded or len(folded) < 35):
        return ('VND million', 1.0)
    if len(folded) < 38 and ('tri' in compact) and locate.score(text, ['trieu dong', 'trieu vnd', 'don vi tinh trieu dong']) >= .70:
        return ('VND million', 1.0)
    if ('trieu' in folded and ('vnd' in folded or any(t in folded for t in ('dong','dbng','dang','don vi')))):
        return ('VND million', 1.0)
    if 'vitinh' in compact and ('vietnam' in compact or 'vnd' in folded):
        return ('VND', .000001)
    return None


def work(source):
    sid = source['source_id']
    cache = ROOT / f'outputs/ocr_page_cache/{sid}'
    pages = []
    for path in sorted(cache.glob('*_layout_v1.json')):
        try:
            page = json.loads(path.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            continue
        assert page['report_sha256'] == source['report_sha256']
        page['cache_file'] = path.relative_to(ROOT).as_posix()
        page['rows'] = locate.table_rows(page)
        pages.append(page)
    if not pages:
        return None
    facts = []
    diagnostics = []
    global_note_units = []
    for page in pages:
        for line in page['lines']:
            u = unit_line(line['text'])
            compact = locate.compact(line['text'])
            if u and page['pdf_page'] >= 8 and ('trinhbay' in compact or 'donvitinh' in compact):
                global_note_units.append((page, line, u))

    def page_unit(page, note=False):
        local = [(line, unit_line(line['text'])) for line in page['lines']]
        local = [(line, u) for line, u in local if u and min(w['y'] for w in line['words']) < .45*page['image_height']]
        if local:
            return local[0][1], page['pdf_page'], local[0][0]['text']
        # Continuation of a balance sheet may inherit its first-page unit.
        for prior in reversed(pages):
            if 0 < page['pdf_page']-prior['pdf_page'] <= (2 if not note else 60):
                if note:
                    matches = [(p, line, u) for p, line, u in global_note_units if p['pdf_page'] <= page['pdf_page'] and u[0] == 'VND million']
                    if matches:
                        p, line, u = matches[0]
                        return u, p['pdf_page'], line['text']
                else:
                    for line in prior['lines']:
                        u = unit_line(line['text'])
                        if u and min(w['y'] for w in line['words']) < .45*prior['image_height']:
                            return u, prior['pdf_page'], line['text']
        return None, '', ''

    def fact(variable, row, page, note=False):
        u, unit_page, evidence = page_unit(page, note)
        if not u:
            return None
        value = row['values'][0]*u[1]
        return dict(bank=source['bank'], period=source['period'], variable=variable,
                    value_vnd_mn=value, raw_value=row['raw_cells'][0], raw_unit=u[0],
                    raw_source_label=row['label'], pdf_page=page['pdf_page'],
                    unit_evidence_pdf_page=unit_page, unit_evidence_text=evidence,
                    row_y=row['y'], source_id=sid, report_sha256=source['report_sha256'],
                    ocr_page_file=page['cache_file'], source_url=source['source_url'],
                    report_scope_candidate=source['report_scope_candidate'],
                    status='RECONCILED_OCR_CANDIDATE_NOT_VERIFIED')

    # Financial-statement pages only; exclude risk-maturity/FX tables later in notes.
    bs = []
    for page in pages:
        if page['pdf_page'] > 15:
            continue
        for row in page['rows']:
            kind = locate.classify(row['label'])
            if kind in ('customer_deposits', 'total_assets', 'loan_balance_requires_gross_net_review', 'loan_loss_allowance'):
                if any(term in locate.fold(row['label']) for term in ['tang', 'giam', 'luu']):
                    continue
                value = fact(kind, row, page)
                if value:
                    bs.append(value)
    asset = next((f for f in bs if f['variable'] == 'total_assets'), None)
    customer_bs = next((f for f in bs if f['variable'] == 'customer_deposits'), None)
    loan = None
    loans = [f for f in bs if f['variable'] == 'loan_balance_requires_gross_net_review']
    allowances = [f for f in bs if f['variable'] == 'loan_loss_allowance' and f['value_vnd_mn'] < 0]
    for gross in loans:
        for net in loans:
            for allowance in allowances:
                if gross['pdf_page'] == net['pdf_page'] == allowance['pdf_page'] and gross['value_vnd_mn'] > net['value_vnd_mn'] and abs(gross['value_vnd_mn']+allowance['value_vnd_mn']-net['value_vnd_mn']) <= 1.5:
                    loan = gross | {'variable': 'gross_loans_mn', 'gross_net_reconciliation': 'gross plus negative allowance equals net within rounding'}
    matched = []
    for page in pages:
        headings = []
        for line in page['lines']:
            label = re.sub(r'^\s*\d+[.\s]*', '', line['text'])
            if locate.score(label, ['tien gui cua khach hang']) >= .70 and len(label) < 65:
                headings.append((min(w['y'] for w in line['words']), line['text']))
        for start, title in headings:
            # The customer's note must contain a nonterm row below its heading.
            ends = [min(w['y'] for w in line['words']) for line in page['lines']
                    if re.match(r'^\d{1,2}\.\s*\D', line['text'])
                    and min(w['y'] for w in line['words']) > start+60]
            end = min(ends) if ends else page['image_height']*.93
            table = [row for row in page['rows'] if start < row['y'] < end]
            labelled = [(locate.classify(row['label']), row) for row in table]
            demand = [row for kind, row in labelled if kind == 'reported_demand']
            totals = [row for kind, row in labelled if kind == 'table_total_pending_context' or not row['label'].strip()]
            if len(demand) > 1 or not totals:
                continue
            if customer_bs:
                matching_totals = []
                for row in totals:
                    value = fact('customer_deposits_mn', row, page, True)
                    if value and abs(value['value_vnd_mn']-customer_bs['value_vnd_mn']) <= 2.0:
                        matching_totals.append(row)
                if matching_totals:
                    totals = matching_totals
            # Stop at this table's total. Subsequent tables can contain similar
            # labels (e.g. term certificates) and must not enter deposit sums.
            labelled = [(kind, row) for kind, row in labelled if row['y'] <= totals[0]['y']]
            def component_fact(variable, kinds):
                group = [row for kind, row in labelled if kind in kinds]
                entries = [fact('component', row, page, True) for row in group]
                if not entries or any(e is None for e in entries):
                    return None
                result = dict(entries[0], variable=variable,
                              value_vnd_mn=sum(e['value_vnd_mn'] for e in entries),
                              raw_value=json.dumps([e['raw_value'] for e in entries]),
                              raw_source_label=' + '.join(e['raw_source_label'] for e in entries),
                              transformation='sum explicitly reported component amounts; no missing component filled')
                return result
            if demand:
                demand_fact = fact('reported_nonterm_deposits_mn', demand[0], page, True)
            else:
                demand_fact = component_fact('reported_nonterm_deposits_mn',
                    ('reported_demand_vnd', 'reported_demand_fx', 'nonterm_savings_vnd', 'nonterm_savings_fx'))
            total_fact = fact('customer_deposits_mn', totals[0], page, True)
            if not demand_fact or not total_fact:
                diagnostics.append(dict(pdf_page=page['pdf_page'], reason='UNIT_UNRESOLVED', title=title))
                continue
            components = []
            for component in ('reported_demand', 'term_deposits', 'margin_deposits', 'special_deposits'):
                choices = [row for kind, row in labelled if kind == component]
                if choices:
                    components.append(choices[0])
            component_values = [fact('component', row, page, True) for row in components]
            if not demand:
                component_values.append(demand_fact)
            for component, kinds in [
                ('term_deposits', ('term_deposits_vnd','term_deposits_fx','term_savings_vnd','term_savings_fx')),
                ('margin_deposits', ('margin_deposits_vnd','margin_deposits_fx')),
                ('special_deposits', ('special_deposits_vnd','special_deposits_fx'))]:
                if not any(kind == component for kind, _ in labelled):
                    computed = component_fact(component, kinds)
                    if computed:
                        component_values.append(computed)
            component_sum = sum(f['value_vnd_mn'] for f in component_values if f)
            residual = total_fact['value_vnd_mn']-component_sum
            bs_difference = total_fact['value_vnd_mn']-customer_bs['value_vnd_mn'] if customer_bs else None
            passed = (len(component_values) >= 2 and abs(residual) <= max(2.0, .5*len(component_values))
                      and bs_difference is not None and abs(bs_difference) <= 2.0
                      and 0 < demand_fact['value_vnd_mn'] <= total_fact['value_vnd_mn'])
            diagnostics.append(dict(pdf_page=page['pdf_page'], component_sum=component_sum,
                                    reported_customer_total=total_fact['value_vnd_mn'],
                                    component_residual=residual, balance_sheet_difference=bs_difference,
                                    additive_and_balance_sheet_checks_passed=passed, title=title))
            if passed:
                matched.append((demand_fact, total_fact, page['pdf_page']))
    if len(matched) == 1:
        facts.extend(matched[0][:2])
        if asset:
            facts.append(asset | {'variable': 'total_assets_mn'})
        if loan:
            facts.append(loan)
    return dict(bank=source['bank'], period=source['period'], source_id=sid,
                ocr_pages=len(pages), matched_customer_tables=len(matched), facts=facts,
                diagnostics=diagnostics, verified_observations_added=0)


def main():
    sources = locate.read(ROOT / 'data/processed/public_native_source_coverage_v1.csv')
    results = []
    with ProcessPoolExecutor(max_workers=3) as executor:
        tasks = [executor.submit(work, source) for source in sources]
        for task in as_completed(tasks):
            result = task.result()
            if result:
                results.append(result)
    results.sort(key=lambda r: (r['bank'], r['period']))
    output = ROOT / 'data/processed/public_quantity_reconciliation_candidates_v1.json'
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    facts = [f for r in results for f in r['facts']]
    if facts:
        keys = list(dict.fromkeys(k for f in facts for k in f))
        with (ROOT / 'data/processed/public_quantity_reconciliation_candidates_v1.csv').open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=keys)
            writer.writeheader()
            writer.writerows(facts)
    print(json.dumps(dict(reports_with_layout=len(results), reports_reconciled=sum(len(r['facts']) >= 2 for r in results),
                          candidate_values=len(facts), by_bank={bank: sum(r['bank'] == bank and bool(r['facts']) for r in results) for bank in sorted({r['bank'] for r in results})},
                          verified_observations_added=0), indent=2))


if __name__ == '__main__':
    main()
