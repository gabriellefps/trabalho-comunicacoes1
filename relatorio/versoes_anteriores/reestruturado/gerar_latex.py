"""Converte somente o main.md deste relatório para main.tex.
Execute: python3 relatorio/gerar_latex.py; depois compile main.tex.
"""
from pathlib import Path
import re
base=Path(__file__).resolve().parent
s=(base/'main.md').read_text()
s=re.sub(r'<!--.*?-->\s*','',s,flags=re.S)
s=re.sub(r'^## (.+)$',lambda m:'\\subsection*{'+m[1]+'}',s,flags=re.M)
s=re.sub(r'^# (.+)$',lambda m:'\\section{'+m[1]+'}',s,flags=re.M)
def image(m):
 cap,path=m.groups()
 if path.endswith('.png') and 'logo' not in path: path=path[:-4]+'.pdf'
 name=Path(path).stem
 return '\\begin{center}\n\\includegraphics[width=\\linewidth]{'+path+'}\n\\captionof{figure}{'+cap+'}\\label{fig:'+name+'}\n\\end{center}'
s=re.sub(r'^!\[(.*?)\]\((.*?)\)$',image,s,flags=re.M)
s=re.sub(r'\*\*(.*?)\*\*',lambda m:'\\textbf{'+m[1]+'}',s)
s=re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)',lambda m:'\\textit{'+m[1]+'}',s)
s=re.sub(r'`([^`]+)`',lambda m:'\\texttt{'+m[1].replace('_',r'\_')+'}',s)
s=re.sub(r'(?<!\\)%', r'\\%', s)
preamble=r'''\documentclass[10pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage[brazil]{babel}
\usepackage{lmodern}
\usepackage[a4paper,left=18mm,right=18mm,top=15mm,bottom=16mm]{geometry}
\usepackage{amsmath,amssymb,graphicx,booktabs,caption}
\usepackage{microtype}
\usepackage{xcolor}
\usepackage{hyperref}
\hypersetup{colorlinks=true,urlcolor=blue!55!black,linkcolor=black,
 pdftitle={T3 -- FM: índice de modulação, largura de banda e ruído},
 pdfauthor={Caio Marques de Assis; Gabrielle Fernandes Palhares de Sousa; Victor Cruz}}
\captionsetup{font=small,labelfont=bf,skip=3pt,hypcap=false}
\setlength{\parindent}{0pt}
\setlength{\parskip}{3pt plus 1pt}
\setlength{\topsep}{3pt}
\makeatletter
\renewcommand\section{\@startsection{section}{1}{0pt}{8pt}{5pt}{\normalfont\large\bfseries}}
\renewcommand\subsection{\@startsection{subsection}{2}{0pt}{6pt}{3pt}{\normalfont\normalsize\bfseries}}
\makeatother
\setlength{\abovedisplayskip}{5pt}
\setlength{\belowdisplayskip}{5pt}
\setlength{\emergencystretch}{1.5em}
\linespread{1.04}
\pagestyle{plain}
\begin{document}
'''
(base/'main.tex').write_text(preamble+s+'\n\\end{document}\n')
assert s.count('\\newpage')==5
print('main.tex gerado com seis páginas planejadas.')
