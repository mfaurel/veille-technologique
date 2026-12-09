#!/usr/bin/env python3
"""Génère le site statique (_site/) à partir de rapports/veille-*.md."""
import glob
import html
import os
import re

import markdown

OUT = "_site"

CSS = """
:root {
  --bg:#f6f7f9; --card:#fff; --fg:#1f2430; --muted:#667085; --line:#e4e7ec;
  --accent:#2563eb; --th:#f2f4f7;
  --crit:#d92d20; --crit-bg:#fef3f2;
  --high:#dc6803; --high-bg:#fffaeb;
  --med:#a16207;  --med-bg:#fefce8;
  --info:#667085; --info-bg:#f2f4f7;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg:#0f1117; --card:#171a22; --fg:#e6e8ee; --muted:#98a2b3; --line:#2a2f3a;
    --accent:#6ea8ff; --th:#1e222c;
    --crit:#ff6b60; --crit-bg:#2a1513;
    --high:#ffa94d; --high-bg:#2a1f10;
    --med:#e3c04d;  --med-bg:#26220f;
    --info:#98a2b3; --info-bg:#1e222c;
  }
}
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:system-ui,-apple-system,"Segoe UI",sans-serif; background:var(--bg);
  color:var(--fg); line-height:1.55; }
.container { max-width:1100px; margin:0 auto; padding:1.5rem 1rem 4rem; }
a { color:var(--accent); text-decoration:none; }
a:hover { text-decoration:underline; }
.back { display:inline-block; margin-bottom:1rem; font-size:.9rem; }

h1 { font-size:1.7rem; margin:.25rem 0 .5rem; }
h2 { font-size:1.3rem; margin:2.2rem 0 .8rem; padding-bottom:.35rem; border-bottom:2px solid var(--line);
  scroll-margin-top:4rem; }
h3 { font-size:1.02rem; margin:1.4rem 0 .5rem; }
p { margin:.5rem 0; }
hr { border:none; border-top:1px solid var(--line); margin:2rem 0; }
strong { font-weight:600; }
em { color:var(--muted); font-style:normal; }

blockquote { margin:.5rem 0 1rem; padding:.5rem .9rem; background:var(--card);
  border:1px solid var(--line); border-left:4px solid var(--accent); border-radius:6px; color:var(--muted); }

ul { margin:.4rem 0 .4rem 1.3rem; }
li { margin:.4rem 0; }

/* navigation par thème */
nav.toc { position:sticky; top:0; z-index:5; display:flex; gap:.4rem; flex-wrap:wrap;
  padding:.6rem 0; margin-bottom:.5rem; background:var(--bg); border-bottom:1px solid var(--line); }
nav.toc a { padding:.25rem .7rem; font-size:.85rem; background:var(--card);
  border:1px solid var(--line); border-radius:999px; color:var(--fg); }
nav.toc a:hover { border-color:var(--accent); text-decoration:none; }

/* cartes par thème */
section.card { background:var(--card); border:1px solid var(--line); border-radius:10px;
  padding:.3rem 1.2rem 1rem; margin-top:1.4rem; }
section.card > h2 { border:none; margin:.8rem 0 .4rem; padding:0; }
section.card h3 { margin:1.2rem 0 .3rem; padding-bottom:.25rem; border-bottom:1px solid var(--line); color:var(--muted);
  font-size:.82rem; text-transform:uppercase; letter-spacing:.04em; }
section.card > ul { list-style:none; margin:.4rem 0; }
section.card > ul > li, section.card h3 + ul > li { padding:.55rem 0; border-bottom:1px solid var(--line); margin:0; }
section.card ul > li:last-child { border-bottom:none; }
section.card .table-wrap { background:transparent; }
section.retenir { border-left:4px solid var(--crit); }
section.retenir > ul > li { border-bottom:none; padding:.3rem 0; }
footer.sources { margin-top:1.5rem; color:var(--muted); font-size:.85rem; }
footer.sources h3 { font-size:.85rem; margin:0 0 .3rem; }

/* tableaux */
.table-wrap { overflow-x:auto; border:1px solid var(--line); border-radius:8px; background:var(--card);
  margin:.5rem 0 1rem; }
table { border-collapse:collapse; width:100%; font-size:.88rem; }
th { background:var(--th); text-align:left; font-weight:600; font-size:.78rem; text-transform:uppercase;
  letter-spacing:.03em; color:var(--muted); white-space:nowrap; }
th, td { padding:.55rem .75rem; border-bottom:1px solid var(--line); vertical-align:top; }
tr:last-child td { border-bottom:none; }
tbody tr:hover { background:var(--th); }

/* niveaux de criticité */
section.sev { margin:1rem 0 1.4rem; }
section.card section.sev > h3 { text-transform:none; letter-spacing:0; border:none; }
section.sev > h3 { display:inline-block; padding:.25rem .8rem; border-radius:999px; font-size:.95rem; margin:0 0 .3rem; }
section.sev-crit > h3 { background:var(--crit-bg); color:var(--crit); }
section.sev-high > h3 { background:var(--high-bg); color:var(--high); }
section.sev-med  > h3 { background:var(--med-bg);  color:var(--med); }
section.sev-info > h3 { background:var(--info-bg); color:var(--info); }
section.sev-crit .table-wrap { border-left:4px solid var(--crit); }
section.sev-high .table-wrap { border-left:4px solid var(--high); }
section.sev-med  .table-wrap { border-left:4px solid var(--med); }
section.sev-info .table-wrap { border-left:4px solid var(--info); }

/* score CVSS */
.cvss { display:inline-block; min-width:2.6rem; text-align:center; padding:.1rem .45rem; border-radius:6px;
  font-weight:700; font-variant-numeric:tabular-nums; }
.cvss-c { background:var(--crit); color:#fff; }
.cvss-h { background:var(--high); color:#fff; }
.cvss-m { background:var(--med-bg); color:var(--med); border:1px solid var(--med); }
.cvss-l { background:var(--info-bg); color:var(--info); }
.cvss-na { color:var(--muted); }

/* page d'index */
header { border-bottom:2px solid var(--line); padding-bottom:1rem; margin-bottom:1.5rem; }
header h1 { color:var(--accent); }
header p { color:var(--muted); font-size:.9rem; }
.report-list { list-style:none; margin:0; }
.report-list a { display:flex; align-items:center; gap:.75rem; padding:.75rem 1rem; background:var(--card);
  border:1px solid var(--line); border-radius:8px; color:var(--fg); }
.report-list a:hover { border-color:var(--accent); text-decoration:none; }
.report-list .date { font-weight:600; color:var(--accent); min-width:7rem; }
.report-list .count { margin-left:auto; font-size:.8rem; color:var(--muted); }

@media (max-width:640px) { h1 { font-size:1.4rem; } th, td { padding:.45rem .5rem; } }
"""

SEV_CLASSES = {"🔴": "sev-crit", "🟠": "sev-high", "🟡": "sev-med", "⚪": "sev-info"}


def sanitize_md(text):
    """Nettoie le markdown produit par l'agent avant conversion."""
    text = re.sub(r"\[\]\([^)]*\)", "", text)  # liens vides [](url)
    # liste collée à un paragraphe (sans ligne vide) : Python-Markdown ne la reconnaît pas
    text = re.sub(r"^([^\s>|#-][^\n]*)\n(- )", r"\1\n\n\2", text, flags=re.MULTILINE)
    text = text.replace("<", "&lt;")            # le contenu des flux n'est pas fiable
    return text


def cvss_badges(h):
    def repl(m):
        val = m.group(1)
        score = float(val)
        cls = "c" if score >= 9 else "h" if score >= 7 else "m" if score >= 4 else "l"
        return f'<td><span class="cvss cvss-{cls}">{val}</span></td>'
    h = re.sub(r"<td>\s*(\d{1,2}\.\d)\s*</td>", repl, h)
    return re.sub(r"<td>\s*n/c\s*</td>", '<td><span class="cvss-na">n/c</span></td>', h)


def wrap_tables(h):
    h = h.replace("<table>", '<div class="table-wrap"><table>')
    return h.replace("</table>", "</table></div>")


def wrap_sections(h):
    """Chaque <h2> et son contenu forment une carte <section class="card">
    (« À retenir » : classe retenir). Dans la carte, chaque <h3> 🔴/🟠/🟡/⚪
    devient un bloc <section class="sev ...">. « Sources consultées » sort des cartes."""
    parts = re.split(r"(?=<h[23][ >])", h)
    out, card, sev = [], False, False

    def close(*what):
        nonlocal card, sev
        if sev and "sev" in what:
            out.append("</section>")
            sev = False
        if card and "card" in what:
            out.append("</section>")
            card = False

    for p in parts:
        if re.match(r"<h2[ >]", p):
            close("sev", "card")
            cls = "card retenir" if re.match(r"<h2[^>]*>\s*🎯", p) else "card"
            out.append(f'<section class="{cls}">')
            card = True
        elif re.match(r"<h3[ >]", p):
            close("sev")
            m3 = re.match(r"<h3[^>]*>\s*(🔴|🟠|🟡|⚪)", p)
            if m3:
                out.append(f'<section class="sev {SEV_CLASSES[m3.group(1)]}">')
                sev = True
            elif re.match(r"<h3[^>]*>\s*Sources consult", p):
                close("card")
                out.append('<footer class="sources">')
                p += "</footer>"
        out.append(p)
    close("sev", "card")
    return "".join(out)


def build_toc(h):
    items = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', h)
    if not items:
        return ""
    links = "".join(f'<a href="#{i}">{re.sub("<[^>]+>", "", t)}</a>' for i, t in items)
    return f'<nav class="toc">{links}</nav>'


def md_to_html(text):
    md = markdown.Markdown(extensions=["tables", "sane_lists", "toc", "nl2br"],
                           extension_configs={"toc": {"toc_depth": "2"}})
    h = md.convert(sanitize_md(text))
    h = wrap_tables(h)
    h = cvss_badges(h)
    h = wrap_sections(h)
    return build_toc(h) + h


def page(title, body, back=False):
    nav = '<a class="back" href="index.html">← Retour</a>' if back else ""
    return f"""<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body><div class="container">
{nav}
{body}
</div></body></html>"""


def article_count(text):
    m = re.search(r">\s*(\d+)\s+articles", text)
    return int(m.group(1)) if m else len(re.findall(r"^- \*\*", text, re.MULTILINE))


def main():
    os.makedirs(OUT, exist_ok=True)
    entries = []
    for path in sorted(glob.glob("rapports/veille-*.md"), reverse=True):
        name = os.path.basename(path)
        m = re.search(r"(\d{4}-\d{2}-\d{2})", name)
        date = m.group(1) if m else name
        with open(path, encoding="utf-8") as f:
            text = f.read()
        # le rapport contient déjà son propre <h1> (« Veille Tech — … »)
        body = md_to_html(text)
        html_name = name.replace(".md", ".html")
        with open(f"{OUT}/{html_name}", "w", encoding="utf-8") as f:
            f.write(page(f"Veille tech — {date}", body, back=True))
        entries.append((date, html_name, article_count(text)))

    items = "".join(
        f'<li><a href="{n}"><span class="date">{d}</span><span>Rapport de veille</span>'
        f'<span class="count">{c} articles</span></a></li>\n'
        for d, n, c in entries
    )
    index_body = f"""
<header>
  <h1>Veille Technologique</h1>
  <p>Rapports générés automatiquement — forge logicielle, IA, santé numérique, sécurité</p>
</header>
<ul class="report-list">{items}</ul>"""
    with open(f"{OUT}/index.html", "w", encoding="utf-8") as f:
        f.write(page("Veille Technologique", index_body))
    print(f"Built {len(entries)} report(s) → {OUT}/")


if __name__ == "__main__":
    main()
