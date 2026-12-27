"""Render project markdown docs to print-ready PDFs.

  markdown -> styled HTML -> Chrome headless --print-to-pdf -> PyMuPDF footer stamp

Usage: .venv/bin/python scripts/make_pdf.py docs/bench-plan.md [more.md ...]
Output goes to pdf/<name>.pdf
"""
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import markdown
import fitz

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pdf"

INK, BLUE, ORANGE, MUTED, RULE = "#0b0b0b", "#2a78d6", "#eb6834", "#52514e", "#dddcd8"

CSS = f"""
@page {{ size: A4; margin: 16mm 15mm 18mm 15mm; }}
* {{ box-sizing: border-box; }}
body {{
  font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
  font-size: 9.6pt; line-height: 1.52; color: {INK};
  margin: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact;
}}
h1 {{
  font-size: 19pt; margin: 0 0 2mm; letter-spacing: -0.3pt;
  padding-bottom: 2.5mm; border-bottom: 2.4pt solid {BLUE};
}}
h2 {{
  font-size: 12.6pt; color: {BLUE}; margin: 8mm 0 2.5mm;
  padding-bottom: 1.2mm; border-bottom: 0.6pt solid {RULE};
  break-after: avoid; break-inside: avoid;
}}
h3 {{ font-size: 10.6pt; margin: 5mm 0 1.8mm; break-after: avoid; }}
h1+p, h2+p, h3+p, h2+table, h3+table, h2+ul, h3+ul {{ margin-top: 0; }}
p, ul, ol {{ margin: 0 0 2.6mm; }}
ul, ol {{ padding-left: 5.5mm; }}
li {{ margin-bottom: 1.1mm; }}
li > ul, li > ol {{ margin-top: 1.1mm; }}
strong {{ font-weight: 650; }}
code {{
  font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 8.5pt;
  background: #f2f1ee; padding: 0.4mm 1.1mm; border-radius: 1.2mm;
}}
pre {{
  background: #f7f6f3; border: 0.5pt solid {RULE}; border-radius: 1.5mm;
  padding: 2.5mm 3mm; overflow-x: auto; break-inside: avoid;
}}
pre code {{ background: none; padding: 0; font-size: 8.3pt; line-height: 1.42; }}
hr {{ border: none; border-top: 0.6pt solid {RULE}; margin: 6mm 0; }}
a {{ color: {BLUE}; text-decoration: none; }}

table {{
  border-collapse: collapse; width: 100%; margin: 0 0 3.2mm;
  font-size: 8.7pt; break-inside: auto;
}}
thead {{ display: table-header-group; }}
tr {{ break-inside: avoid; }}
th {{
  background: #eef1f5; color: {INK}; font-weight: 650; text-align: left;
  border: 0.5pt solid #c9ccd1; padding: 1.5mm 2mm; line-height: 1.32;
}}
td {{ border: 0.5pt solid {RULE}; padding: 1.5mm 2mm; vertical-align: top; line-height: 1.38; }}
tbody tr:nth-child(even) td {{ background: #faf9f7; }}

blockquote {{
  margin: 3mm 0; padding: 2.4mm 3mm 2.4mm 3.5mm;
  border-left: 2.2pt solid {BLUE}; background: #f4f8fd;
  border-radius: 0 1.5mm 1.5mm 0; break-inside: avoid;
}}
blockquote p {{ margin: 0 0 1.5mm; }}
blockquote p:last-child {{ margin-bottom: 0; }}
blockquote.warn {{ border-left-color: {ORANGE}; background: #fdf3ee; }}

ul.task-list {{ list-style: none; padding-left: 0.5mm; }}
ul.task-list li {{ padding-left: 6.5mm; position: relative; margin-bottom: 1.8mm; }}
ul.task-list li input {{ display: none; }}
ul.task-list li::before {{
  content: ""; position: absolute; left: 0; top: 0.7mm;
  width: 3.5mm; height: 3.5mm; border: 0.7pt solid #8a8a86; border-radius: 0.7mm;
  background: #fff;
}}
.docfoot {{ display: none; }}

span.blank {{
  display: inline-block; border-bottom: 0.6pt solid #9a9a96;
  height: 3.1mm; vertical-align: baseline; margin: 0 0.6mm;
}}
span.box {{
  display: inline-block; width: 3.2mm; height: 3.2mm; margin-right: 1.2mm;
  border: 0.7pt solid #8a8a86; border-radius: 0.7mm; background: #fff;
  vertical-align: -0.3mm;
}}
"""


def protect(src: str) -> str:
    """Turn fill-in blanks and ballot boxes into styled spans.

    Runs of 2+ underscores are otherwise parsed as markdown bold/italic
    markers, which silently destroys every blank in the data tables.
    Code spans are left alone so filenames keep their underscores.
    """
    out, parts = [], re.split(r"(`[^`]*`)", src)
    for i, part in enumerate(parts):
        if i % 2 == 0:
            part = re.sub(
                r"_{2,}",
                lambda m: f'<span class="blank" style="width:'
                          f'{max(11, min(46, len(m.group(0)) * 1.7)):.0f}mm"></span>',
                part,
            )
            part = part.replace("☐", '<span class="box"></span>')
        out.append(part)
    return "".join(out)

HTML = """<!DOCTYPE html><html><head><meta charset="utf-8">
<style>{css}</style></head><body>{body}</body></html>"""


def convert(md_path: Path) -> Path:
    src = protect(md_path.read_text())
    html_body = markdown.markdown(
        src,
        extensions=["tables", "fenced_code", "attr_list", "sane_lists",
                    "pymdownx.tasklist", "pymdownx.tilde"],
        extension_configs={"pymdownx.tasklist": {"custom_checkbox": False}},
    )
    # tag warning callouts so they get the orange treatment
    html_body = re.sub(r"<blockquote>\s*<p>(⚠️|🔴)",
                       r'<blockquote class="warn"><p>\1', html_body)

    OUT.mkdir(exist_ok=True)
    pdf_path = OUT / (md_path.stem + ".pdf")
    with tempfile.TemporaryDirectory() as td:
        html_file = Path(td) / "doc.html"
        html_file.write_text(HTML.format(css=CSS, body=html_body))
        subprocess.run(
            [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
             f"--user-data-dir={td}/cd", "--no-pdf-header-footer",
             f"--print-to-pdf={pdf_path}", html_file.as_uri()],
            check=True, capture_output=True, timeout=120,
        )
    stamp(pdf_path, md_path.stem)
    return pdf_path


def stamp(pdf_path: Path, name: str):
    """Add a footer rule, document name and page numbers."""
    doc = fitz.open(pdf_path)
    n = doc.page_count
    left = f"{name}.md  ·  {date.today().isoformat()}"
    for i, page in enumerate(doc, 1):
        w, h = page.rect.width, page.rect.height
        y = h - 30
        page.draw_line(fitz.Point(42, y), fitz.Point(w - 42, y),
                       color=(0.86, 0.86, 0.85), width=0.5)
        page.insert_text((42, y + 11), left, fontsize=7.2,
                         fontname="helv", color=(0.42, 0.42, 0.40))
        label = f"{i} / {n}"
        tw = fitz.get_text_length(label, fontname="helv", fontsize=7.2)
        page.insert_text((w - 42 - tw, y + 11), label, fontsize=7.2,
                         fontname="helv", color=(0.42, 0.42, 0.40))
    doc.save(str(pdf_path), incremental=True, encryption=fitz.PDF_ENCRYPT_KEEP)
    doc.close()


if __name__ == "__main__":
    targets = sys.argv[1:] or ["docs/bench-plan-2.md", "docs/bench-plan.md",
                               "docs/project-summary.md"]
    for t in targets:
        p = convert(ROOT / t)
        d = fitz.open(p)
        print(f"{p.relative_to(ROOT)}  —  {d.page_count} pages, {p.stat().st_size//1024} KB")
        d.close()
