"""Script de soutenance (PDF) généré depuis les notes de presentation.pptx.
Usage : .venv\\Scripts\\python presentation\\make_script.py  puis  pdflatex script_soutenance.tex"""
import re
from pathlib import Path
from pptx import Presentation

HERE = Path(__file__).parent
p = Presentation(HERE / "presentation.pptx")
esc = lambda t: (t.replace("\\", "\\textbackslash{}").replace("&", "\\&").replace("%", "\\%")
                 .replace("_", "\\_").replace("#", "\\#"))
body = []
for i, s in enumerate(p.slides, 1):
    title = next((sh.text_frame.text for sh in s.shapes
                  if sh.is_placeholder and sh.placeholder_format.type == 1), "") or "Titre"
    n = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
    m = re.match(r"\[(.*?)\]\s*", n)
    who, txt = (m.group(1), n[m.end():]) if m else ("", n)
    paras = "\n\n".join(esc(x) for x in txt.strip().split("\n") if x.strip())
    body.append(f"\\subsection*{{Diapositive {i} -- {esc(title)}}}\n\\textbf{{{esc(who)}}}\n\n{paras}\n")

tex = r"""\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage[french]{babel}\usepackage{lmodern}
\usepackage[a4paper,margin=2.2cm]{geometry}\usepackage{booktabs}\usepackage{fancyhdr}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small Master SDSI -- Machine Learning}\fancyhead[R]{\small Script de soutenance}\fancyfoot[C]{\small\thepage}
\begin{document}
{\Large\bfseries Script de soutenance -- Détection des faux comptes\par}\medskip
10 minutes de présentation + 5 minutes de démonstration, sans questions. Le même texte est dans les notes de \texttt{presentation.pptx}.

\begin{tabular}{@{}llr@{}}\toprule Orateur & Diapositives & Durée \\\midrule
Mouad Abiza & 1--4 (introduction, données) & 2:20 \\
Larbi Squalli & 5--8 (qualité, fuites, exploration, tweets) & 2:30 \\
Mouad Rahmani & 9--12 (méthode, modèles, test, erreurs) & 2:30 \\
Oussama Yinssi & 13--16 (généralisation, extensions, SHAP) & 2:10 \\
Mouad Abiza & 18 (conclusion) & 0:30 \\\midrule
\multicolumn{2}{@{}l}{Total présentation} & 10:00 \\
Oussama Yinssi & 17 (démonstration en direct) & 5:00 \\\bottomrule\end{tabular}
""" + "\n".join(body) + "\n\\end{document}\n"
tex = re.sub(r"(\d+):(\d\d)", r"\1\\,min\\,\2", tex)  # babel-french ajoute une espace avant « : »
(HERE / "script_soutenance.tex").write_text(tex, encoding="utf-8")
print("written script_soutenance.tex")
