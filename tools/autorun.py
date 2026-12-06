"""Run the model-answer prompt hands-off until the final PDFs are downloaded.

It sends the question paper plus the core prompt to Claude with web search, web fetch and
code execution. Whenever the model stops early (output limit, paused server turn, or a reply
without the completion line), it continues automatically. It downloads every file the
sandbox produced into the output folder.

Usage:
    pip install "anthropic>=2.14"
    export ANTHROPIC_API_KEY=...        # or: ant auth login
    python3 tools/autorun.py paper.pdf                       # PDF, JPG or PNG
    python3 tools/autorun.py paper.jpg --scripts 3 --profiles "Topper, Good, Average"
    python3 tools/autorun.py paper.pdf --dry-run             # check inputs, no API call
    python3 tools/autorun.py "https://…/paper.pdf"           # a link works too (incl. Google Drive share links)

Cost: one run is long (research, several scripts, rendering). --max-rounds caps it.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

CORE_URL = ("https://raw.githubusercontent.com/shubham-landge/"
            "dbatu-model-answer-handbook/main/prompt/core-v12.md")
DONE = "AUTORUN-COMPLETE"
KEEP_EXT = {".pdf", ".html", ".md", ".json", ".png", ".svg", ".txt", ".csv", ".zip"}

TOOLS = [
    {"type": "web_search_20260209", "name": "web_search"},
    {"type": "web_fetch_20260209", "name": "web_fetch"},
    {"type": "code_execution_20260521", "name": "code_execution"},
]

RUN_NOTE = """You are running under tools/autorun.py: an unattended run with web search, web fetch and a
code-execution sandbox. Nobody will answer questions. Follow OPERATING MODE exactly:
- Use Phase 7.0 Level 1 (PDF). Install missing libraries with pip in the sandbox if needed.
- Keep long text in sandbox files (work/…); write only short progress lines in the chat.
- At the end, put every final file (ScriptN_source.pdf, ScriptN_2up.pdf, answer_key.md,
  research.md, ScriptN_checks.md) in one folder, copy them to $OUTPUT_DIR if that variable is set, and list them
  with `ls -la` in the same command, so the files are returned to me.
- Your very last line must be `AUTORUN-COMPLETE: <file names>` and only once every file exists."""

NUDGE = ("continue — this is an unattended run. Do not stop or summarise. Read work/state.json "
         "(or your last STATE block) and carry on from the next unfinished step until every final "
         "file exists and the last line is `AUTORUN-COMPLETE: …`.")
NUDGE_FILES = ("The final files did not come back as downloadable files. In one code-execution "
               "command, copy every final PDF and report into $OUTPUT_DIR (or ./outputs if unset) "
               "and run `ls -la` on that folder. Then end with the AUTORUN-COMPLETE line again.")


MAGIC = {b"%PDF": ".pdf", b"\x89PNG": ".png", b"\xff\xd8\xff": ".jpg", b"RIFF": ".webp"}


def fetch_paper(url: str, folder: Path) -> Path:
    """Download a paper from a link (Google Drive share links are converted to direct downloads)."""
    m = re.search(r"drive\.google\.com/(?:file/d/|open\?id=|uc\?.*id=)([\w-]+)", url)
    if m:
        url = f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    req = urllib.request.Request(url, headers={"User-Agent": "autorun/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310 (link given by the user)
        data = r.read(40_000_000)
    ext = next((e for k, e in MAGIC.items() if data.startswith(k)), None)
    if not ext:
        sys.exit("The link did not return a PDF or image (for Google Drive, share it as 'Anyone with the link').")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"paper{ext}"
    path.write_bytes(data)
    return path


def load_prompt(src: str) -> str:
    if src.startswith("http"):
        with urllib.request.urlopen(src, timeout=60) as r:  # noqa: S310 (fixed https URL)
            return r.read().decode("utf-8")
    return Path(src).read_text(encoding="utf-8")


def paper_block(path: Path) -> dict:
    mime = mimetypes.guess_type(path.name)[0] or ""
    data = base64.standard_b64encode(path.read_bytes()).decode("ascii")
    if mime == "application/pdf":
        return {"type": "document", "source": {"type": "base64", "media_type": mime, "data": data}}
    if mime in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
        return {"type": "image", "source": {"type": "base64", "media_type": mime, "data": data}}
    sys.exit(f"Unsupported paper type {mime or path.suffix}: use PDF, JPG, PNG or WEBP.")


def first_message(args, paper: Path) -> dict:
    settings = [f"Number of scripts      : {args.scripts}"]
    if args.profiles:
        settings.append(f"Script profiles        : {args.profiles}")
    if args.styles:
        settings.append(f"Writing styles         : {args.styles}")
    text = (f"Question paper attached ({paper.name}).\n\nSETTINGS overrides (all other SETTINGS as in the prompt):\n"
            + "\n".join(settings) + "\n\n" + RUN_NOTE + "\n\nStart now with Phase 0.")
    return {"role": "user", "content": [paper_block(paper), {"type": "text", "text": text}]}


def output_files(content) -> list[str]:
    """file_ids of files the sandbox returned in this response."""
    ids = []
    for b in content:
        if getattr(b, "type", "") != "bash_code_execution_tool_result":
            continue
        res = b.content
        if getattr(res, "type", "") == "bash_code_execution_result":
            for f in res.content or []:
                if getattr(f, "type", "") == "bash_code_execution_output":
                    ids.append(f.file_id)
    return ids


def text_of(content) -> str:
    return "\n".join(b.text for b in content if getattr(b, "type", "") == "text")


def download(client, file_id: str, out: Path) -> str | None:
    meta = client.files.retrieve_metadata(file_id)
    name = os.path.basename(meta.filename or "")
    if not name or name in {".", ".."} or Path(name).suffix.lower() not in KEEP_EXT:
        return None
    client.files.download(file_id).write_to_file(out / name)  # later versions overwrite earlier
    return name


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paper", help="paper file (PDF/JPG/PNG/WEBP) or a link to one")
    ap.add_argument("--prompt", default=CORE_URL, help="core prompt path or URL (default: repo core-v12)")
    ap.add_argument("--scripts", type=int, default=2)
    ap.add_argument("--profiles", default="")
    ap.add_argument("--styles", default="")
    ap.add_argument("--out", type=Path, default=None, help="output folder (default: runs/<paper>-<time>)")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="high", choices=["medium", "high", "xhigh", "max"])
    ap.add_argument("--max-rounds", type=int, default=40, help="API calls before giving up")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.paper.startswith(("http://", "https://")):
        args.paper = fetch_paper(args.paper, Path("runs") / "_downloads")
    args.paper = Path(args.paper)
    if not args.paper.is_file():
        sys.exit(f"Paper not found: {args.paper}")
    prompt = load_prompt(args.prompt)
    messages = [first_message(args, args.paper)]
    out = args.out or Path("runs") / f"{args.paper.stem}-{time.strftime('%Y%m%d-%H%M%S')}"
    print(f"prompt: {len(prompt):,} chars from {args.prompt}\npaper: {args.paper} "
          f"({args.paper.stat().st_size:,} bytes, {messages[0]['content'][0]['type']})\nout: {out}")
    if args.dry_run:
        print("dry run: inputs OK, no API call made")
        return 0

    import anthropic
    client = anthropic.Anthropic()
    out.mkdir(parents=True, exist_ok=True)
    log = (out / "run-log.md").open("a", encoding="utf-8")
    saved: dict[str, str] = {}
    container = None
    nudged_files = 0
    finished = False

    for rnd in range(1, args.max_rounds + 1):
        kw = dict(
            model=args.model, max_tokens=64000, system=prompt, messages=messages, tools=TOOLS,
            thinking={"type": "adaptive"}, output_config={"effort": args.effort},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            cache_control={"type": "ephemeral"},
        )
        if container:
            kw["container"] = container
        try:
            with client.beta.messages.stream(**kw) as stream:
                resp = stream.get_final_message()
        except anthropic.AuthenticationError:
            sys.exit("No valid Anthropic credentials. Set ANTHROPIC_API_KEY or run `ant auth login`.")
        except (anthropic.RateLimitError, anthropic.APIConnectionError, anthropic.InternalServerError) as e:
            print(f"round {rnd}: {type(e).__name__}, retrying in 30 s")
            time.sleep(30)
            continue

        if getattr(resp, "container", None):
            container = resp.container.id
        messages.append({"role": "assistant", "content": resp.content})
        txt = text_of(resp.content)
        log.write(f"\n\n## Round {rnd} ({resp.stop_reason})\n\n{txt}\n")
        log.flush()
        for fid in output_files(resp.content):
            name = download(client, fid, out)
            if name:
                saved[name] = fid
        last = txt.strip().splitlines()[-1] if txt.strip() else ""
        print(f"round {rnd}: {resp.stop_reason}, {resp.usage.output_tokens:,} out tokens, "
              f"files {len(saved)} | {last[:90]}")

        if resp.stop_reason == "refusal":
            print("The model declined this request (after fallback). See run-log.md.")
            break
        if resp.stop_reason == "pause_turn":
            continue  # server resumes the paused turn; no new user message
        if DONE in txt and resp.stop_reason == "end_turn":
            if any(n.lower().endswith(".pdf") for n in saved) or nudged_files >= 2:
                finished = True
                break
            nudged_files += 1
            messages.append({"role": "user", "content": NUDGE_FILES})
            continue
        messages.append({"role": "user", "content": NUDGE})

    log.close()
    (out / "files.json").write_text(json.dumps(saved, indent=2))
    print(("DONE" if finished else "STOPPED before completion") + f": {len(saved)} files in {out}")
    for n in sorted(saved):
        print("  ", n)
    return 0 if finished else 1


if __name__ == "__main__":
    sys.exit(main())
