#!/usr/bin/env python3
"""Markdown -> styled A4 PDF (CJK-safe). Usage: python3 md2pdf.py in.md out.pdf ["Title"]"""
import os, sys, re
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
* { box-sizing: border-box; }
body { font-family: "Noto Sans CJK SC","Noto Sans SC",sans-serif; font-size: 10.5pt;
       line-height: 1.65; color: #1a1a1a; margin: 0; }
h1 { font-size: 20pt; margin: 0 0 4mm; letter-spacing: -0.2pt; }
h2 { font-size: 13pt; margin: 7mm 0 2.5mm; padding-bottom: 1.5mm;
     border-bottom: 1px solid #e5e5e5; }
h3 { font-size: 11pt; margin: 5mm 0 2mm; }
p { margin: 0 0 2.4mm; }
ul, ol { margin: 0 0 2.6mm; padding-left: 5mm; }
li { margin-bottom: 1mm; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 4mm; font-size: 9.5pt; }
th { background: #f4f4f5; text-align: left; font-weight: 600; }
th, td { border: 1px solid #e4e4e7; padding: 2mm 2.4mm; vertical-align: top; }
code { background: #f4f4f5; padding: 0.5mm 1.2mm; border-radius: 2px;
       font-family: "DejaVu Sans Mono", monospace; font-size: 9pt; }
pre { background: #f7f7f8; border: 1px solid #ececee; border-radius: 3px;
      padding: 3mm; overflow-wrap: anywhere; white-space: pre-wrap; }
pre code { background: none; padding: 0; }
blockquote { margin: 2mm 0 3mm; padding: 2.5mm 4mm; border-left: 2.5px solid #d4d4d8;
             background: #fafafa; color: #3f3f46; }
strong { font-weight: 650; }
hr { border: 0; border-top: 1px solid #e5e5e5; margin: 5mm 0; }
.foot { margin-top: 6mm; color: #a1a1aa; font-size: 8pt; }
"""


def main():
    src, dst = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    title = sys.argv[3] if len(sys.argv) > 3 else src.stem
    html_body = markdown.markdown(src.read_text(), extensions=["tables", "fenced_code", "sane_lists"])
    html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<title>{title}</title><style>{CSS}</style></head><body>{html_body}
<div class="foot">自动扫描基线 · WCAG 2.2 AA · 非合规认证 · 证据可复核</div>
</body></html>"""
    tmp = dst.with_suffix(".html")
    tmp.write_text(html)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None, args=["--no-sandbox"])
        pg = b.new_page()
        pg.goto(tmp.as_uri(), wait_until="load")
        pg.pdf(path=str(dst), format="A4", print_background=True,
               display_header_footer=True,
               header_template="<div></div>",
               footer_template="<div style='font-size:7pt;color:#a1a1aa;width:100%;"
                               "padding:0 16mm;display:flex;justify-content:space-between;'>"
                               "<span>Confidential · prepared for agency use</span>"
                               "<span><span class='pageNumber'></span> / <span class='totalPages'></span></span></div>")
        b.close()
    print(f"{dst} ({dst.stat().st_size//1024} KB)")


if __name__ == "__main__":
    main()
