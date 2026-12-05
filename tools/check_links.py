"""Check every https link in the prompt and subject files. Run each semester:  python3 tools/check_links.py"""
import re
import sys
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent.parent
urls = set()
for f in list(root.glob("prompt/*.md")) + list(root.glob("subjects/*.md")):
    for u in re.findall(r"https://[^\s)|`\"']+", f.read_text(encoding="utf-8")):
        if "<" in u or "intitle:" in u:  # templates like .../subjects/<ID>.md, search patterns
            continue
        urls.add(u.rstrip(".,"))
bad = 0
for u in sorted(urls):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-1000"})
        code = urllib.request.urlopen(req, timeout=40).status
    except Exception as e:  # noqa: BLE001
        code = getattr(e, "code", str(e)[:40])
    if code not in (200, 206):
        bad += 1
        print(code, u)
print(f"{len(urls)} links checked, {bad} not OK")
sys.exit(1 if bad else 0)
