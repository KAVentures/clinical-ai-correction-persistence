"""Build DRAFT.md (numbered citations), the LaTeX file and PAPER.pdf from the
keyed sources. Needs pandoc and tectonic. Usage: python manuscript/build.py [source.md ...]"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / 'arxiv'
OUT.mkdir(exist_ok=True)
WIDTH = {'design': 1, 'format': .8, 'effects': 1, 'domains': 1, 'followup': 1, 'hidden': 1, 'steps': 1, 'remedy': 1}
HEADER = r"""\documentclass[11pt,letterpaper]{article}
\usepackage[margin=1in]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,amssymb,parskip,booktabs,graphicx,microtype,array}
\usepackage[unicode,colorlinks=true,urlcolor=blue,linkcolor=blue]{hyperref}
\urlstyle{same}
\setcounter{secnumdepth}{-1}
\setlength{\emergencystretch}{2em}
\newcommand{\tightlist}{\setlength{\itemsep}{2pt}\setlength{\parskip}{0pt}}
\hypersetup{pdftitle={@@TITLE@@},pdfauthor={Koyar Afrasyab}}
\raggedbottom
\makeatletter
\renewcommand\section{\@startsection{section}{1}{\z@}{-3.5ex plus -1ex minus -.2ex}{2.3ex plus .2ex}{\normalfont\Large\bfseries\raggedright}}
\makeatother
\begin{document}
"""


def number(text):
    """Replace [@key, @key] by numbers in order of first use and append the list."""
    refs, order = json.loads((HERE / 'references.json').read_text()), []

    def cite(m):
        keys = [k.strip().lstrip('@') for k in m[1].split(',')]
        for k in keys:
            refs[k]  # an unknown key stops the build
            if k not in order:
                order.append(k)
        nums = sorted(order.index(k) + 1 for k in keys)
        return '[' + ', '.join(map(str, nums)) + ']'

    text = re.sub(r'\[(@\w+(?:, ?@\w+)*)\]', cite, text)
    unused = set(refs) - set(order)
    if unused:
        print('not cited:', sorted(unused))
    listing = '\n'.join(f"{i}. {refs[k]['entry']}" for i, k in enumerate(order, 1))
    return text.replace('@@REFERENCES@@', listing), order


def latex(s):
    s = subprocess.run(['pandoc', '-f', 'markdown+tex_math_dollars', '-t', 'latex', '--wrap=none'],
                       text=True, input=s, capture_output=True, check=True).stdout
    return s.replace('−', r'\ensuremath{-}').replace('×', r'\ensuremath{\times}').replace('≥', r'\ensuremath{\geq}').replace('→', r'\ensuremath{\to}').replace('²', r'\textsuperscript{2}')


def table(block):
    rows = [[x.strip() for x in line.strip('|').split('|')] for line in block.splitlines()]
    marks = rows.pop(1)
    # Dashes give relative widths; a column with 5 or more dashes wraps.
    size = [x.count('-') for x in marks]
    wide = sum(n for n in size if n >= 5)
    room = min(.94, .97 - .11 * sum(n < 5 for n in size))
    cols = ''.join('r' if x.endswith('-:') else 'l' if n < 5 else
                   r'>{\raggedright\arraybackslash}p{%.3f\linewidth}' % (room * n / wide)
                   for x, n in zip(marks, size))
    lines = [r'\par\begingroup\small\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.13}',
             r'\noindent\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}' + cols + r'@{}}\toprule']
    pieces = latex('\n\n'.join(x or '~' for r in rows for x in r)).strip().split('\n\n')
    assert len(pieces) == sum(map(len, rows)), block
    for i, row in enumerate(rows):
        vals, pieces = pieces[:len(row)], pieces[len(row):]
        if i == 1:
            lines.append(r'\midrule')
        if not i:
            vals = [r'\textbf{' + v + '}' for v in vals]
        lines.append(' & '.join(vals) + r' \\')
    return '\n'.join(lines + [r'\bottomrule\end{tabular*}\par\endgroup'])


def render(page):
    out = []
    for block in page.strip().split('\n\n'):
        if block.startswith('|'):
            out.append(table(block))
        elif block.startswith('!['):
            name = re.search(r'figures/(\w+)\.png', block)[1]
            out.append(r'\noindent\makebox[\linewidth]{\includegraphics[width=%s\linewidth]{%s.pdf}}\par\nopagebreak'
                       % (WIDTH[name], name))
        else:
            tex = latex(block).strip()
            if block.startswith('1. ') and '## References' in page:
                n = iter(range(1, 999))
                tex = re.sub(r'\\item\b', lambda m: r'\item\hypertarget{ref%d}{}' % next(n), tex)
                tex = '\\begingroup\\small\\raggedright\n' + tex + '\n\\endgroup'
            else:
                tex = re.sub(r'\{\[\}([\d, ]+)\{\]\}', lambda m: '[' + ', '.join(
                    r'\hyperlink{ref%s}{%s}' % (x.strip(), x.strip()) for x in m[1].split(',')) + ']', tex)
            if block.startswith('**Figure'):
                tex = r'{\small ' + tex + r'\par}'
            if block.startswith('**Table'):
                tex += r'\par\nopagebreak'
            out.append(tex)
    # Keep each caption with its table, and each figure with its caption.
    kept = []
    for b in out:
        table_after = kept and kept[-1].startswith(r'\textbf{Table') and b.startswith(r'\par\begingroup')
        caption_after = kept and r'\includegraphics' in kept[-1] and b.startswith(r'{\small')
        if table_after or caption_after:
            b = r'\noindent\begin{minipage}{\linewidth}\setlength{\parskip}{6pt}' + '\n' + kept.pop() + '\n\n' + b + '\n' + r'\end{minipage}\par\medskip'
        kept.append(b)
    return '\n\n'.join(kept)


if __name__ == '__main__':
    sources = [Path(x) for x in sys.argv[1:]] or [HERE / 'source.md']
    from tables import ALL
    raw = re.sub(r'@@TABLE:(\w+)@@', lambda m: ALL[m[1]](), '\n\n'.join(p.read_text().strip() for p in sources))
    text, order = number(raw)
    (HERE / 'DRAFT.md').write_text(text + '\n')
    pages = text.split('<!-- page -->')
    title = latex(pages[0].strip().splitlines()[0].removeprefix('# ')).strip()
    body = '\n\n\\clearpage\n'.join(render(p) for p in pages)
    body = body.replace('Small Language Models After', r'Small \texorpdfstring{\mbox{Language}}{Language} Models After', 1)
    (OUT / 'main.tex').write_text(HEADER.replace('@@TITLE@@', title) + body + '\n\\end{document}\n')
    subprocess.run(['tectonic', '--outdir', str(ROOT), str(OUT / 'main.tex')], check=True)
    (ROOT / 'main.pdf').replace(ROOT / 'PAPER.pdf')
