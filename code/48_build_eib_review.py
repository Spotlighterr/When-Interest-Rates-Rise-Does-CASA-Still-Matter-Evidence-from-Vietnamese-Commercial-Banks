"""Build explicit definition coverage and a source-review workbook, not a model panel."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def main():
    raw=read(ROOT/'data/raw/feasibility/EIB_source_note_review_v1.csv')
    grouped={}
    for row in raw:
        key=row['source_id'],row['period']
        grouped.setdefault(key,{})[row['variable']]=int(row['raw_value'])
    coverage=[]
    for period in sorted({r['period'] for r in raw}):
        observations=[(sid,v) for (sid,per),v in grouped.items() if per==period]
        narrow=[];broad=[];totals=[]
        for sid,v in observations:
            if all(k in v for k in ['demand_account_vnd_mn','demand_account_fx_mn']):
                narrow.append(v['demand_account_vnd_mn']+v['demand_account_fx_mn'])
            if 'reported_nonterm_total_mn' in v:broad.append(v['reported_nonterm_total_mn'])
            if 'customer_total_mn' in v:totals.append(v['customer_total_mn'])
        assert len(set(narrow))<=1 and len(set(broad))<=1 and len(set(totals))==1
        n=narrow[0] if narrow else None;b=broad[0] if broad else None;t=totals[0]
        coverage.append(dict(bank='EIB',period=period,report_scope='consolidated',
            demand_account_only_mn='' if n is None else n,
            all_nonterm_including_savings_mn='' if b is None else b,customer_deposits_mn=t,
            demand_account_only_pct='' if n is None else 100*n/t,
            all_nonterm_including_savings_pct='' if b is None else 100*b/t,
            nonterm_savings_observed_mn='' if n is None or b is None else b-n,
            sources=';'.join(sid for sid,v in observations),
            status='SOURCE_NOTE_FEASIBILITY_ONLY_NOT_MAIN_PANEL'))
    target=ROOT/'data/processed/EIB_definition_coverage_v1.csv'
    with target.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=coverage[0]);writer.writeheader();writer.writerows(coverage)
    wb=Workbook();wb.remove(wb.active)
    def sheet(name,records):
        ws=wb.create_sheet(name);fields=list(dict.fromkeys(k for r in records for k in r))
        ws.append(fields)
        for r in records:ws.append([None if r.get(k) in ('',None) else r[k] for k in fields])
        ws.freeze_panes='C2';ws.auto_filter.ref=ws.dimensions
        for c in ws[1]:
            c.font=Font(name='Calibri',bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='17365D')
            c.alignment=Alignment(wrap_text=True)
        for i,field in enumerate(fields,1):ws.column_dimensions[get_column_letter(i)].width=min(48,max(16,len(field)+2))
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value,(int,float)) and not isinstance(c.value,bool):c.number_format='#,##0.########'
        return ws
    audit=json.loads((ROOT/'data/processed/EIB_feasibility_audit_v1.json').read_text(encoding='utf-8'))
    sheet('READ_ME',[dict(item=k,value=v) for k,v in [
        ('Status','Eximbank source-note pilot; NOT the comparable main regression panel'),
        ('Downloaded reports',20),('Reviewed raw values',len(raw)),('Observed stock dates',len(coverage)),
        ('Definition bridge','At 2021 year-end, account demand plus observed nonterm savings exactly matches quarterly aggregate, by currency'),
        ('Quarter expense','2022Q3: 1,645,146 VND million is standalone quarter, not 9M YTD; counterparty scope unknown'),
        ('Missing','Blank is missing; undisclosed savings components are never inferred'),
        ('Publication dates','Official CMS candidates, not independently verified original release dates'),
        ('Main panel','Unchanged v6: 80 bank-quarters / 4 banks'),
        ('Review boundary','Structural reopen checked; no Excel visual review')]])
    sheet('Definition_coverage',coverage)
    sheet('Raw_note_audit',raw)
    sheet('Selected_reports',read(ROOT/'data/EIB_selected_reports_v1.csv'))
    sheet('All_report_variants',read(ROOT/'data/EIB_official_archive_inventory_v1.csv'))
    output=ROOT/'outputs/data/EIB_Source_Review_v1.xlsx'
    if output.exists():raise FileExistsError('Preserve existing review workbook')
    wb.save(output);check=load_workbook(output)
    assert check['Raw_note_audit'].max_row==78 and check['Definition_coverage'].max_row==7
    assert check['Definition_coverage']['D2'].value is None
    assert not any(c.data_type=='f' for ws in check for row in ws for c in row)
    meta=dict(file=output.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
        created_at_utc=datetime.now(timezone.utc).isoformat(),sheets={ws.title:ws.max_row-1 for ws in check},
        blank_cells_preserved=True,structural_checks_pass=True,visual_review=False,submission_ready=False)
    (ROOT/'outputs/data/EIB_workbook_build_v1.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps(meta,indent=2))


if __name__=='__main__':main()
