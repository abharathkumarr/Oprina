"""One-off script to render Workbook2_Draft_Sections.md to a readable PDF.

Not part of the application - just a documentation-build helper.
"""
import os
import markdown
from xhtml2pdf import pisa

DOCS_DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(DOCS_DIR, "Workbook2_Draft_Sections.md")
OUT = os.path.join(DOCS_DIR, "Workbook2_Draft_Sections.pdf")

with open(SRC, "r", encoding="utf-8") as f:
    md_text = f.read()

body_html = markdown.markdown(
    md_text,
    extensions=["tables", "fenced_code", "sane_lists"],
)

# Resolve relative image paths (docs/images/...) to absolute file:// paths
body_html = body_html.replace('src="docs/images/', f'src="{DOCS_DIR}/images/')
body_html = body_html.replace('src="images/', f'src="{DOCS_DIR}/images/')

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page {{ size: letter; margin: 1.0cm; }}
  body {{ font-family: Helvetica, Arial, sans-serif; font-size: 9.4pt; line-height: 1.36; color: #111; }}
  h1 {{ font-size: 18pt; border-bottom: 2px solid #333; padding-bottom: 4px; margin-top: 8px; }}
  h2 {{ font-size: 14pt; margin-top: 18px; border-bottom: 1px solid #999; padding-bottom: 3px; page-break-after: avoid; }}
  h3 {{ font-size: 12pt; margin-top: 14px; color: #222; page-break-after: avoid; }}
  h4 {{ font-size: 11pt; margin-top: 12px; color: #333; page-break-after: avoid; }}
  p {{ margin: 5px 0 7px 0; }}
  table {{ border-collapse: collapse; width: 100%; margin: 8px 0 12px 0; table-layout: fixed; page-break-inside: auto; }}
  th, td {{ border: 1px solid #888; padding: 3px 5px; font-size: 7.5pt; text-align: left; vertical-align: middle; word-wrap: break-word; overflow-wrap: anywhere; line-height: 1.25; }}
  th {{ background-color: #ddd; font-weight: bold; }}
  code {{ font-family: Courier, monospace; background-color: #f0f0f0; padding: 1px 3px; font-size: 7.5pt; }}
  pre {{ font-family: Courier, monospace; background-color: #f5f5f5; border: 1px solid #ccc; padding: 7px; font-size: 7.5pt; white-space: pre-wrap; overflow-wrap: anywhere; margin: 7px 0 10px 0; }}
  hr {{ border: none; border-top: 1px solid #999; margin: 12px 0; }}
  em {{ color: #333; font-size: 8.5pt; font-style: italic; display: block; margin: 2px 0 10px 0; text-align: left; }}
  img {{ max-width: 100%; margin: 6px 0 2px 0; page-break-inside: avoid; page-break-before: avoid; }}
  ul, ol {{ margin: 5px 0 9px 18px; }}
  li {{ margin-bottom: 3px; }}
  strong {{ font-weight: bold; }}
  h2 + p, h3 + p {{ page-break-before: avoid; }}
  h3 + p + img, h3 + img {{ page-break-before: avoid; }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""

with open(OUT.replace(".pdf", "_render.html"), "w", encoding="utf-8") as f:
    f.write(html)

with open(OUT, "wb") as f:
    result = pisa.CreatePDF(html, dest=f)

if result.err:
    print(f"Completed with {result.err} errors")
else:
    print(f"PDF written to {OUT}")
