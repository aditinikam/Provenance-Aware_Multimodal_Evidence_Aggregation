"""Convert the reviewed Markdown report to a standalone, editable LaTeX file."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/final-report.md"
OUTPUT = ROOT / "docs/final-report.tex"


def escape(value):
    replacements = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
                    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
                    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(replacements.get(char, char) for char in value)


def inline(value):
    tokens = []

    def save(match):
        tokens.append(r"\texttt{" + escape(match.group(1)) + "}")
        return f"@@TOKEN{len(tokens)-1}@@"

    def save_url(match):
        raw = match.group(0)
        url = raw.rstrip(".,")
        tokens.append(r"\url{" + url + "}")
        return f"@@TOKEN{len(tokens)-1}@@" + raw[len(url):]

    value = re.sub(r"`([^`]+)`", save, value)
    value = re.sub(r"https?://[^\s]+", save_url, value)
    value = escape(value)
    value = re.sub(r"\*\*(.+?)\*\*", lambda m: r"\textbf{" + m.group(1) + "}", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*", lambda m: r"\emph{" + m.group(1) + "}", value)
    for index, token in enumerate(tokens):
        value = value.replace(f"@@TOKEN{index}@@", token)
    return value


def table(lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    assert len(rows) > 2 and all(set(c.replace(" ", "")) <= set(":-") for c in rows[1])
    rows.pop(1)
    count = len(rows[0])
    assert all(len(row) == count for row in rows)
    if count == 3:
        out = [r"\begin{table}[htbp]", r"\centering", r"\footnotesize",
               r"\begin{tabularx}{\linewidth}{@{}p{0.19\linewidth}X>{\centering\arraybackslash}p{0.16\linewidth}@{}}",
               r"\toprule"]
        for index, row in enumerate(rows):
            out.append(" & ".join(inline(cell) for cell in row) + r" \\")
            if index == 0:
                out.append(r"\midrule")
        out.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
        return "\n".join(out)
    widths = {3: ["0.18", "0.58", "0.13"],
              5: ["0.27", "0.09", "0.09", "0.22", "0.22"],
              6: ["0.15", "0.11", "0.12", "0.11", "0.15", "0.24"]}[count]
    spec = "".join(f">{{\\raggedright\\arraybackslash}}p{{{w}\\linewidth}}" for w in widths)
    out = [r"\begingroup", r"\setlength{\tabcolsep}{2pt}", r"\begin{center}",
           r"\footnotesize", f"\\begin{{longtable}}{{{spec}}}", r"\toprule"]
    for index, row in enumerate(rows):
        cells = [inline(cell) for cell in row]
        out.append(" & ".join(cells) + r" \\")
        if index == 0:
            out.extend([r"\midrule", r"\endfirsthead", r"\toprule",
                        " & ".join(cells) + r" \\", r"\midrule", r"\endhead"])
    out.extend([r"\bottomrule", r"\end{longtable}", r"\end{center}", r"\endgroup"])
    return "\n".join(out)


def replay_figure():
    rows = [("Exact replay", 61), ("Resize/JPEG", 60),
            ("Cropped replay", 61), ("Cross-modal", 60)]
    out = [r"\begin{figure}[htbp]", r"\centering", r"\small",
           r"\begin{tabular}{@{}l l l@{}}", r"\toprule",
           r"Condition & Naive premature approvals & Instruction / lineage \\", r"\midrule"]
    for label, count in rows:
        out.append(f"{escape(label)} & \\textcolor{{orange}}{{\\rule{{{count*1.8}pt}}{{7pt}}}} {count}/100 & 0/100" + r" \\")
    out.extend([r"\bottomrule", r"\end{tabular}",
                r"\caption{Premature approvals in four one-root replay conditions. Each bar is out of 100 oracle-ineligible cases; failures remain in decision denominators. The independent-acquisition control is reported in the table below.}",
                r"\label{fig:replay}", r"\end{figure}"])
    return "\n".join(out)


def build():
    source = SOURCE.read_text()
    assert "| Three independent roots | 300 | 300 | 1/237 | 63/63 |" in source
    lines = source.splitlines()
    title = lines[0][2:]
    authors = lines[2].strip("*")
    affiliation = lines[3]
    out = [r"\documentclass[12pt,letterpaper]{article}",
           r"\usepackage[margin=1in]{geometry}",
           r"\usepackage[T1]{fontenc}", r"\usepackage[utf8]{inputenc}",
           r"\usepackage{mathptmx,amsmath,array,booktabs,longtable,tabularx,graphicx,xcolor,titlesec}",
           r"\usepackage[hidelinks]{hyperref}", r"\definecolor{orange}{HTML}{D76432}",
           r"\setlength{\parskip}{2pt}", r"\setlength{\parindent}{0pt}",
           r"\titleformat{\section}{\normalsize\bfseries}{}{0pt}{}",
           r"\titlespacing*{\section}{0pt}{8pt}{4pt}",
           r"\titleformat{\subsection}{\normalsize\bfseries}{}{0pt}{}",
           r"\titlespacing*{\subsection}{0pt}{5pt}{2pt}",
           r"\setlength{\LTpre}{2pt}", r"\setlength{\LTpost}{2pt}",
           r"\setlength{\textfloatsep}{6pt}", r"\setlength{\intextsep}{6pt}",
           r"\setlength{\abovecaptionskip}{3pt}",
           r"\emergencystretch=2em",
           r"\setcounter{secnumdepth}{0}",
           r"\begin{document}", r"\begin{center}",
           r"{\large\bfseries " + inline(title) + r"}\par",
           inline(authors) + r"\\University of Illinois Urbana-Champaign --- CS 562\\December 2026",
           r"\end{center}"]
    i = 4
    while i < len(lines):
        raw = lines[i].strip()
        if not raw:
            i += 1
            continue
        if raw.startswith("| "):
            group = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                group.append(lines[i].strip())
                i += 1
            out.append(table(group))
            continue
        if raw == "[FIGURE:replay]":
            out.append(replay_figure())
            i += 1
            continue
        if raw.startswith("**Figure 1."):
            i += 1
            continue
        if raw.startswith("## "):
            heading = re.sub(r"^\d+\.\s*", "", raw[3:])
            if heading == "Abstract":
                out.append(r"\begin{abstract}")
            elif heading == "References":
                out.append(r"\clearpage")
                out.append(r"\section*{References}")
            else:
                out.append(r"\section{" + inline(heading) + "}")
            i += 1
            if heading == "Abstract":
                while i < len(lines) and not lines[i].startswith("## "):
                    if lines[i].strip():
                        out.append(inline(lines[i].strip()) + "\n")
                    i += 1
                out.append(r"\end{abstract}")
            continue
        if raw.startswith("### "):
            out.append(r"\subsection{" + inline(re.sub(r"^\d+\.\d+\s*", "", raw[4:])) + "}")
            i += 1
            continue
        paragraph = [raw]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "[FIGURE:")):
            paragraph.append(lines[i].strip())
            i += 1
        out.append(inline(" ".join(paragraph)) + "\n")
    out.append(r"\end{document}")
    OUTPUT.write_text("\n".join(out) + "\n")
    return OUTPUT


if __name__ == "__main__":
    print(build())
