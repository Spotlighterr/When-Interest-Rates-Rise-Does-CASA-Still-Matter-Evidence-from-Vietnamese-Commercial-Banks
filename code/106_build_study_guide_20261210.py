"""Produce a Vietnamese study guide, with the English slide notes appended."""
from pathlib import Path
from datetime import datetime,timezone
import json,re,hashlib
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/handoff/20261210_v1'
slides=json.loads((OUT/'presentation_content.json').read_text(encoding='utf-8'))
guide=(OUT/'study_guide_vi.md').read_text(encoding='utf-8')
guide+='\n## 26. Phụ lục: lời nhắc tiếng Anh trong Notes\n\nTổng thời lượng dự kiến 900 giây, tức 15 phút. Các mốc là hướng dẫn tập nói, không phải chế độ tự chuyển trang. Bạn có thể rút gọn phần mô tả khi nói, nhưng cần giữ đúng đơn vị và giới hạn kết luận.\n\n'
for s in slides:
    guide+=f"### Slide {s['number']}: {s['title']} ({s['seconds']} giây)\n\n"+s['notes'].replace('\n','\n\n')+'\n\n'
(OUT/'study_guide_full_vi.md').write_text(guide,encoding='utf-8')
doc=Document();sec=doc.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=Cm(3.5);sec.right_margin=Cm(2);sec.top_margin=Cm(2.5);sec.bottom_margin=Cm(2.5)
norm=doc.styles['Normal'];norm.font.name='Times New Roman';norm.font.size=Pt(12)
norm.paragraph_format.line_spacing=1.5;norm.paragraph_format.space_after=Pt(6)
for name,size in [('Title',18),('Heading 1',15),('Heading 2',14),('Heading 3',12)]:
    st=doc.styles[name];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.bold=True;st.font.color.rgb=RGBColor(9,53,120)
    st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
fp=sec.footer.paragraphs[0];fp.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');fp._p.append(field)

def tex(t):
    mapping={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    return ''.join(mapping.get(c,c) for c in t)
def texttex(t):
    bits=re.split(r'([A-Za-z0-9][A-Za-z0-9_./-]{20,})',t)
    return ''.join(r'{\def\UrlFont{\rmfamily}\nolinkurl{'+s+'}}' if re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./-]{20,}',s) and ('_' in s or '/' in s) else tex(s) for s in bits)

body=[];lines=guide.splitlines();i=0;tables=0
while i<len(lines):
    line=lines[i].strip()
    if not line:i+=1;continue
    if line.startswith('|'):
        rows=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')]);i+=1
        table=doc.add_table(rows=1,cols=len(rows[0]));table.style='Light Shading Accent 1'
        for j,c in enumerate(rows[0]):table.rows[0].cells[j].text=c
        for row in rows[1:]:
            cells=table.add_row().cells
            for j,c in enumerate(row):cells[j].text=c
        for ri,row in enumerate(table.rows):
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.line_spacing=1.0
                    for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(10.5);run.bold=ri==0
        tables+=1;n=len(rows[0]);weights=[.23,.15,.30,.32] if tables==1 else [.36,.22,.14,.28]
        spec=''.join(r'>{\raggedright\arraybackslash}p{'+str(w)+r'\dimexpr\linewidth-'+str(2*n)+r'\tabcolsep\relax}' for w in weights)
        head=' & '.join(r'\textbf{'+tex(c)+'}' for c in rows[0])+r' \\'
        body += [r'\begingroup\fontsize{10.5}{13}\selectfont\singlespacing\begin{longtable}{'+spec+'}',r'\toprule',head,r'\midrule\endfirsthead',r'\toprule',head,r'\midrule\endhead',r'\bottomrule\endfoot']
        body += [' & '.join(tex(c) for c in row)+r' \\' for row in rows[1:]]
        body += [r'\end{longtable}\endgroup',''];continue
    if line.startswith('# '):
        t=line[2:];doc.add_heading(t,0);body += [r'\begin{center}\fontsize{18}{22}\selectfont\bfseries '+tex(t)+r'\end{center}']
    elif line.startswith('## '):
        t=line[3:];doc.add_heading(t,1);body += [r'\section*{'+tex(t)+'}']
    elif line.startswith('### '):
        t=line[4:];doc.add_heading(t,2);body += [r'\subsection*{'+tex(t)+'}']
    else:
        p=doc.add_paragraph(line);p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
        body += [texttex(line),'']
    i+=1
path=OUT/'study_guide_vi.docx';assert not path.exists();doc.save(path)
latex=OUT/'study_tex';latex.mkdir(exist_ok=False)
preamble=r'''\documentclass[12pt,a4paper]{article}
\usepackage{fontspec}\setmainfont{Times New Roman}
\usepackage[left=3.5cm,right=2cm,top=2.5cm,bottom=2.5cm,includeheadfoot]{geometry}
\usepackage{setspace}\onehalfspacing
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\tolerance=2000\emergencystretch=3em\hyphenpenalty=10000
\usepackage{longtable,booktabs,array,xurl,titlesec,fancyhdr,hyperref}
\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue,pdfauthor={Vu Duc Huy},pdftitle={CASA - Tai lieu hoc va bao ve}}
\pagestyle{fancy}\fancyhf{}\fancyfoot[C]{\thepage}\renewcommand{\headrulewidth}{0pt}
\titleformat{\section}{\fontsize{14}{17}\selectfont\bfseries}{\thesection}{1em}{}
\titleformat{\subsection}{\fontsize{12}{15}\selectfont\bfseries}{\thesubsection}{1em}{}
\titlespacing*{\section}{0pt}{14pt}{6pt}\titlespacing*{\subsection}{0pt}{10pt}{4pt}
\begin{document}
'''
(latex/'main.tex').write_text(preamble+'\n'.join(body)+'\n'+r'\end{document}',encoding='utf-8')
record=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),study_language='Vietnamese',speaker_notes_language='English',sections=26,slides=16,estimated_talk_seconds=900,
            source_guide_sha256=hashlib.sha256(guide.encode()).hexdigest(),guide_docx_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),model_estimates_changed=False)
(OUT/'study_build.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record,indent=2))
