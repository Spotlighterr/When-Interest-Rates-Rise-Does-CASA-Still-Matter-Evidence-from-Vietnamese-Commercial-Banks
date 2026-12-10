"""Render the approved CASA text with the user's Fin-1 LaTeX layout."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,re,shutil,argparse
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table

ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'data/raw/reference_layout/Fin1_20261210_v1'
SOURCE=ROOT/'outputs/drafts/2026-12-07/Group2_Phase2_v30.docx'
OUT=ROOT/'outputs/latex/2026-12-10_fin1_v1'
TITLE='When Interest Rates Rise, Does CASA Still Matter? Evidence from Vietnamese Commercial Banks'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tex(t):
    mapping={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    return ''.join(mapping.get(c,c) for c in t).replace('\n',r'\newline ')

def prose(t):
    parts=re.split(r'(https?://\S+)',t)
    def plain(s):
        bits=re.split(r'([A-Za-z0-9][A-Za-z0-9_./-]{20,})',s)
        return ''.join((r'{\def\UrlFont{\rmfamily}\nolinkurl{'+b+r'}}') if re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./-]{20,}',b) and ('_' in b or '/' in b) else tex(b) for b in bits)
    return ''.join((r'\url{'+s+'}') if s.startswith(('https://','http://')) else plain(s) for s in parts)

def main():
    global OUT
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,default=1);args=parser.parse_args()
    OUT=ROOT/f'outputs/latex/2026-12-10_fin1_v{args.version}'
    OUT.mkdir(parents=True,exist_ok=False);(OUT/'figures').mkdir()
    refmain=(REF/'main.tex').read_text(encoding='utf-8')
    preamble=refmain.split(r'\begin{document}')[0]
    preamble=preamble.replace('Applied Personal Finance - Final Individual Assignment','CASA - Phase 2 Research Paper')
    preamble+='\n'+r'\usepackage{needspace}'+'\n'
    shutil.copy2(REF/'figures/ftu_logo.png',OUT/'figures/ftu_logo.png')
    cover=(REF/'chapters/00-cover.tex').read_text(encoding='utf-8')
    cover=cover.replace('APPLIED PERSONAL FINANCE REPORT','PHASE 2 RESEARCH REPORT')
    cover=cover.replace(r'{\large\bfseries Course: Applied Personal Finance}\\[4pt]',
                        r'{\fontsize{14}{18}\selectfont\bfseries '+tex(TITLE)+r'}\\[4pt]')
    cover=cover.replace('TCHE405(2627-HK1)GD1.1','TCHE442(2627-HK1)GD2.2')
    cover=cover.replace('Dr. Nghiêm Anh Thư','Nguyễn Đạt')
    cover=cover.replace(r'\\[2.5cm]',r'\\[1.5cm]')
    cover=cover.replace(r'  \textbf{Major:}',r'  \textbf{Group:}        & 2 - Individual submission \\[8pt]'+'\n'+r'  \textbf{Major:}')
    cover=cover.replace('Hanoi, October 2026','Hanoi, December 2026')
    (OUT/'cover.tex').write_text(cover,encoding='utf-8')
    doc=Document(SOURCE);body=[];records=[];active=False;inrefs=False;tablecap=None;pendingfig=None;figures=0;tables=0
    for child in doc.element.body:
        if child.tag.endswith('}p'):
            p=Paragraph(child,doc);t=p.text.strip()
            if t=='Abstract':active=True
            if not active:continue
            pics=child.xpath('.//a:blip')
            if pics:
                assert pendingfig is None
                figures+=1;rid=pics[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                path=f'figures/Figure_{figures}.png';(OUT/path).write_bytes(doc.part.related_parts[rid].blob)
                pendingfig=path
            if not t:continue
            records.append(dict(kind='paragraph',text=t,style=p.style.name))
            if p.style.name=='Heading 1':
                inrefs=t=='References'
                body += [r'\chapter*{'+tex(t)+'}',r'\addcontentsline{toc}{chapter}{'+tex(t)+'}']
                if inrefs:
                    body += [r'\begingroup\fontsize{11pt}{14.5pt}\selectfont\singlespacing',
                             r'\setlength{\parskip}{3pt}\def\UrlFont{\fontsize{9.5pt}{12pt}\selectfont\ttfamily}',
                             r'\begin{hangparas}{1.0cm}{1}']
                continue
            if p.style.name=='Heading 2':
                body += [r'\section*{'+tex(t)+'}',r'\addcontentsline{toc}{section}{'+tex(t)+'}'];continue
            if re.match(r'^Table (?:\d+|A\d+)\.',t):
                assert tablecap is None;tablecap=t;continue
            if re.match(r'^Figure \d+\.',t):
                assert pendingfig
                body += [r'\begin{figure}[H]\centering',r'\includegraphics[width=\linewidth,height=0.70\textheight,keepaspectratio]{'+pendingfig+'}',
                         r'\caption*{'+prose(t)+'}',r'\end{figure}']
                pendingfig=None;continue
            if inrefs:
                body += [r'\begin{samepage}'+prose(t)+r'\par\end{samepage}',''];continue
            if t.startswith('Notes:'):
                body += [r'{\singlespacing\noindent '+prose(t)+r'\par}',''];continue
            body += [(r'\looseness=-1 ' if t.startswith('The active quarterly input is') else '')+prose(t),'']
        elif child.tag.endswith('}tbl') and active:
            assert tablecap
            table=Table(child,doc);tables+=1
            cells=[[c.text for c in row.cells] for row in table.rows]
            records.append(dict(kind='table',caption=tablecap,cells=cells))
            n=len(cells[0]);weights={6:[.32,.20,.10,.20,.10,.08],5:[.35,.20,.20,.125,.125],4:[.25,.25,.25,.25],3:[.25,.30,.45]}[n]
            if tables==1:weights=[.34,.08,.15,.15,.14,.14]
            label,title=tablecap.split('. ',1)
            # Widths account for the column-padding spaces, so no scaling of text is needed.
            colspec=''.join(r'>{\raggedright\arraybackslash}p{'+f'{w:.4f}'+r'\dimexpr\linewidth-'+str(2*n)+r'\tabcolsep\relax}' for w in weights)
            head=' & '.join(r'\textbf{'+tex(c).replace('/',r'/\allowbreak{}')+'}' for c in cells[0])+r' \\'
            body += [r'\begingroup'+(r'\footnotesize\renewcommand{\arraystretch}{0.85}' if label.startswith('Table A') else r'\small')+r'\singlespacing\setlength{\parindent}{0pt}',
                     r'\Needspace{0.65\textheight}' if label=='Table A2' else r'\Needspace{6\baselineskip}',
                     r'\noindent\textbf{'+tex(label)+'}'+r'\\[2pt]\textit{'+tex(title)+r'}\par\nopagebreak',
                     r'\setlength{\LTpre}{3pt}\setlength{\LTpost}{3pt}',
                     r'\begin{longtable}{'+colspec+'}',r'\toprule',head,r'\midrule\endfirsthead',
                     r'\toprule',head,r'\midrule\endhead',r'\bottomrule\endfoot']
            body += [' & '.join(tex(c) for c in row)+r' \\' for row in cells[1:]]
            body += [r'\end{longtable}\endgroup',''];tablecap=None
    # Close the references group before Appendix A, not at the end of the article.
    reference_end=next(i for i,line in enumerate(body) if line.startswith(r'\chapter*{Appendix A.'))
    body[reference_end:reference_end]=[r'\end{hangparas}\endgroup']
    # Put the source-register introduction immediately before its table, using
    # the remaining space after A1 and keeping the A2 table and notes together.
    register_intro=next(i for i,line in enumerate(body) if line.startswith('The source register links'))
    intro=body.pop(register_intro)
    a2=next(i for i,line in enumerate(body) if line.startswith(r'\noindent\textbf{Table A2}'))
    body[a2-2:a2-2]=[intro,'']
    assert figures==4 and tables==8 and tablecap is None and pendingfig is None
    main=preamble+'\n'+r'\begin{document}'+'\n'+r'\hypersetup{pageanchor=false}\input{cover}'+'\n'+r'\clearpage\hypersetup{pageanchor=true}{\singlespacing\tableofcontents}\clearpage'+'\n'+'\n'.join(body)+'\n'+r'\end{document}'+'\n'
    (OUT/'main.tex').write_text(main,encoding='utf-8')
    (OUT/'source_content.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),source_document=SOURCE.relative_to(ROOT).as_posix(),source_sha256=sha(SOURCE),
                  reference_repository='https://github.com/Spotlighterr/Fin-1-project',reference_commit='74d3e3c38424a1b331233aa1feb0bf534e498111',
                  reference_main_sha256=sha(REF/'main.tex'),reference_cover_sha256=sha(REF/'chapters/00-cover.tex'),
                  latex_source=(OUT/'main.tex').relative_to(ROOT).as_posix(),body_font='Times New Roman',body_size_pt=12,line_spacing=1.5,
                  margins_cm=dict(left=3.5,right=2,top=2.5,bottom=2.5),includeheadfoot=True,paragraph_indent_cm=1.27,
                  table_text_pt=10.95,appendix_table_text_pt=10,reference_text_pt=11,reference_paragraph_skip_pt=3,chapter_heading_pt=14,section_heading_pt=13,plots=4,tables=8,
                  numeric_results_changed=False,disclosure_unchanged=True,
                  cover_adaptations=['CASA title, TCHE442 class, instructor, Group 2, December 2026',
                                     'Class-to-author gap 1.5cm instead of 2.5cm to accommodate the longer research title'],
                  structure_adaptations=['Original numbered research-section titles retained as unnumbered chapter headings; no APF Part terminology introduced'])
    (OUT/'layout_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
