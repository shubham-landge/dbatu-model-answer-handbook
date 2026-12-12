"""Turn a Level 3 (text-only) reply into ScriptN_source.pdf and ScriptN_2up.pdf.

Use it when the AI had no code execution (Gemini app, ChatGPT without tools, Claude without
file creation) and pasted the scripts as Markdown with ```svg figure blocks instead of PDFs.

    pip install markdown pymupdf
    python3 tools/level3_to_pdf.py reply.md            # PDFs go to reply-pdf/
    python3 tools/level3_to_pdf.py reply.md --out out/

The reply must contain the scripts under headings such as `### SCRIPT 1 …`, `### SCRIPT 2 …`
(any heading level). Each main question (Q.2, Q.3 …) starts a new page; sub-questions continue.
Rendering uses headless Google Chrome or Chromium (set CHROME=/path/to/chrome if it is not found).
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LABEL = "Model Answer – Practice Copy"
MM = 72 / 25.4

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm; }
html { -webkit-print-color-adjust: exact; }
body { font-family: "DejaVu Serif", "Noto Serif", "Times New Roman", serif; font-size: 11pt;
       line-height: 1.42; color: #000; background: #fff; margin: 0; padding-left: 21mm; }
.pb { break-before: page; }
p { margin: 0 0 6pt; }
.qh { position: relative; margin-top: 4pt; }
.qn { position: absolute; left: -20mm; width: 18mm; font-weight: bold; }
blockquote { margin: 0 0 10pt; padding: 6pt 8pt; border: 0.6pt solid #000; text-align: center; }
blockquote p { margin: 0; }
table { border-collapse: collapse; margin: 4pt 0 8pt; font-size: 10pt; break-inside: avoid; }
th, td { border: 0.6pt solid #000; padding: 2pt 5pt; vertical-align: top; text-align: left; }
th { background: #f0f0f0; }
ul, ol { margin: 0 0 6pt; padding-left: 18pt; }
li { margin: 1pt 0; }
pre { font-family: "DejaVu Sans Mono", "Courier New", monospace; font-size: 9.5pt; white-space: pre-wrap;
      border-left: 1.2pt solid #999; padding-left: 6pt; break-inside: avoid; }
.boxed { display: inline-block; border: 1pt solid #000; padding: 3pt 8pt; margin: 3pt 0 8pt;
         font-weight: bold; break-inside: avoid; }
figure { margin: 6pt 0 10pt; text-align: center; break-inside: avoid; }
figure svg { max-width: 100%; height: auto; }
hr { display: none; }
"""

CHROME_PATHS = [
    os.environ.get("CHROME", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_chrome() -> str:
    for c in CHROME_PATHS:
        if c and (Path(c).is_file() or shutil.which(c)):
            return shutil.which(c) or c
    sys.exit("Chrome/Chromium not found. Install it or set CHROME=/path/to/chrome.")


def split_scripts(text: str) -> list[tuple[str, str]]:
    """Return [(number, markdown)] for each `SCRIPT N` heading section."""
    heads = list(re.finditer(r"^(#{1,6})\s*\**\s*SCRIPT\s+(\d+)\b.*$", text, re.M | re.I))
    out = []
    for i, m in enumerate(heads):
        level = len(m.group(1))
        start = m.end()
        stop = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        # a heading of the same or a higher level that is not a script also ends the section
        nxt = re.compile(r"^#{1,%d}\s+(?!\**\s*SCRIPT)" % level, re.M | re.I).search(text, start, stop)
        if nxt:
            stop = nxt.start()
        out.append((m.group(2), text[start:stop]))
    return out


def inline_math(s: str) -> str:
    def fix(m):
        t = m.group(1)
        t = re.sub(r"_\{([^}]*)\}|_(\w)", lambda x: f"<sub>{x.group(1) or x.group(2)}</sub>", t)
        t = re.sub(r"\^\{([^}]*)\}|\^(\w+)", lambda x: f"<sup>{x.group(1) or x.group(2)}</sup>", t)
        return t
    return re.sub(r"\$([^$\n]{1,80})\$", fix, s)


def braces_math(t: str) -> str:
    """x^{1/3} -> x<sup>1/3</sup>, a_{n-1} -> a<sub>n-1</sub> in plain text (one nesting level)."""
    t = re.sub(r"\^\{((?:[^{}]|\{[^{}]*\})*)\}", lambda x: f"<sup>{x.group(1)}</sup>", t)
    t = re.sub(r"_\{((?:[^{}]|\{[^{}]*\})*)\}", lambda x: f"<sub>{x.group(1)}</sub>", t)
    return t


def boxes_and_powers(md: str) -> str:
    """Untagged fenced blocks of up to 4 lines are boxed results (serif, full border);
    tagged blocks (```c, ```java …) and longer blocks stay as code. Powers in braces are
    converted everywhere except inside code."""
    import html
    out, pos = [], 0
    for m in re.finditer(r"```([^\n`]*)\n(.*?)```", md, flags=re.S):
        out.append(braces_math(md[pos:m.start()]))
        lang, body = m.group(1).strip(), m.group(2).rstrip("\n")
        if not lang and len(body.splitlines()) <= 4:
            inner = "<br>".join(braces_math(html.escape(l)) for l in body.splitlines())
            out.append(f'\n\n<div class="boxed">{inner}</div>\n\n')
        else:
            out.append(m.group(0))
        pos = m.end()
    out.append(braces_math(md[pos:]))
    return "".join(out)


def script_html(md_text: str, title: str) -> str:
    import markdown
    md_text = re.sub(r"\[cite:[^\]]*\]", "", md_text)
    md_text = re.sub(r"^[ \t]*>.*$\n?", "", md_text, flags=re.M)  # no university/subject header block
    # "i) …", "ii) …" written on consecutive lines: keep each on its own line
    md_text = re.sub(r"\n(?=[ \t]*\(?(?:[ivx]{1,4}|[a-h])\)\s)", "\n\n", md_text)
    figs: list[str] = []

    def keep_svg(m):
        figs.append(m.group(1).strip())
        return f"\n\nFIGURE{len(figs) - 1}END\n\n"
    md_text = re.sub(r"```\s*svg\s*\n(.*?)```", keep_svg, md_text, flags=re.S | re.I)
    md_text = re.sub(r"(?s)<svg\b.*?</svg>", lambda m: keep_svg(re.match(r"(?s)(.*)", m.group(0))), md_text)

    # page break before each new main question number (sub-questions continue)
    lines, last_main, seen_q = [], None, False
    for ln in md_text.splitlines():
        m = re.match(r"^\s*\*\*\s*Q\.?\s*(\d+)", ln)
        if m:
            if seen_q and m.group(1) != last_main:
                lines.append('\n<div class="pb"></div>\n')
            last_main, seen_q = m.group(1), True
        lines.append(ln)
    body = markdown.markdown(boxes_and_powers(inline_math("\n".join(lines))), extensions=["tables", "fenced_code", "sane_lists"])

    # question number into the margin column, once per label
    last = {"q": None}

    def margin(m):
        label, rest = m.group(1).strip(), m.group(2)
        key = re.sub(r"\s+", "", label)
        show = "" if key == last["q"] else label
        last["q"] = key
        return f'<p class="qh"><span class="qn">{html.escape(show, quote=False) if show else ""}</span><strong>{rest}'
    body = re.sub(r"<p><strong>\s*(Q\.?\s*\d+\s*\)?(?:\s*[A-C]\))?)\s*(.*?)", margin, body)
    for i, svg in enumerate(figs):
        body = re.sub(rf"<p>FIGURE{i}END</p>|FIGURE{i}END", lambda _: f"<figure>{svg}</figure>", body)
    return (f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def stamp(pdf: Path, header: str) -> int:
    import fitz
    doc = fitz.open(pdf)
    n = doc.page_count
    for i, page in enumerate(doc):
        w, h = page.rect.width, page.rect.height
        page.draw_line((33 * MM, 14 * MM), (33 * MM, h - 16 * MM), width=0.6)
        page.draw_line((14 * MM, h - 14 * MM), (w - 14 * MM, h - 14 * MM), width=0.4, color=(0.6, 0.6, 0.6))
        css = "* {font-family: sans-serif; font-size: 7.5pt; color: #333;}"
        page.insert_htmlbox(fitz.Rect(35 * MM, 6 * MM, w - 14 * MM, 13 * MM), html.escape(header[:120]), css=css)
        page.insert_htmlbox(fitz.Rect(35 * MM, h - 13 * MM, w - 60 * MM, h - 6 * MM), LABEL, css=css)
        page.insert_htmlbox(fitz.Rect(w - 60 * MM, h - 13 * MM, w - 14 * MM, h - 6 * MM),
                            f"<div style='text-align:right'>Page {i + 1} of {n}</div>", css=css)
    doc.save(str(pdf) + ".tmp", garbage=3, deflate=True)
    doc.close()
    os.replace(str(pdf) + ".tmp", pdf)
    return n


def two_up(src: Path, dst: Path) -> int:
    import fitz
    s = fitz.open(src)
    out = fitz.open()
    W, H = fitz.paper_size("a4-l")
    m, gut = 5 * MM, 4 * MM
    cw, ch = (W - 2 * m - gut) / 2, H - 2 * m
    for i in range(0, s.page_count, 2):
        page = out.new_page(width=W, height=H)
        for k in range(2):
            x0 = m + k * (cw + gut)
            pw, ph = s[0].rect.width, s[0].rect.height
            sc = min(cw / pw, ch / ph)
            r = fitz.Rect(x0 + (cw - pw * sc) / 2, m + (ch - ph * sc) / 2,
                          x0 + (cw + pw * sc) / 2, m + (ch + ph * sc) / 2)
            if i + k < s.page_count:
                page.show_pdf_page(r, s, i + k)
                page.draw_rect(r, color=(0xB8 / 255, 0xC2 / 255, 0xD1 / 255), width=0.5)
    out.save(dst, garbage=3, deflate=True)
    return out.page_count


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reply", type=Path, help="the AI's Level 3 reply saved as a .md/.txt file")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    text = args.reply.read_text(encoding="utf-8")
    scripts = split_scripts(text)
    if not scripts:
        sys.exit("No '### SCRIPT 1' style headings found in the reply.")
    out = args.out or args.reply.with_name(args.reply.stem + "-pdf")
    out.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome()
    header = LABEL  # running header: label only, no subject code/name
    with tempfile.TemporaryDirectory() as tmp:
        for num, md_text in scripts:
            page = Path(tmp) / f"Script{num}.html"
            page.write_text(script_html(md_text, f"Script {num}"), encoding="utf-8")
            (out / f"Script{num}.html").write_text(page.read_text(encoding="utf-8"), encoding="utf-8")
            src = out / f"Script{num}_source.pdf"
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                            "--print-to-pdf-no-header", f"--user-data-dir={tmp}/profile",
                            f"--print-to-pdf={src}", page.as_uri()],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
            n = stamp(src, header)
            sheets = two_up(src, out / f"Script{num}_2up.pdf")
            print(f"Script {num}: {n} source pages, {sheets} 2-up sheets -> {out}")
    print("Print the 2-up PDF at 'Actual size / 100%'; for double-sided printing flip on the short edge.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
