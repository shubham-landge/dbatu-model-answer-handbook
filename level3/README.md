# level3/ — text-only replies to turn into PDFs

When the AI had no code execution (Gemini app, ChatGPT or Claude without file tools), it answers at
Phase 7.0 **Level 3**: the scripts as Markdown with `svg` figure blocks. To get the PDFs:

- **Computer:** save the whole reply as `reply.md`, then
  `pip install markdown pymupdf` and `python3 tools/level3_to_pdf.py reply.md` (needs Google Chrome).
- **Phone:** github.com → this folder → *Add file → Create new file* → paste the reply → name it
  e.g. `uhv-w2026.md` → *Commit*. Then *Actions → Level 3 → PDF* → open the run → *Artifacts*.

The repository is public: anything committed here is public. Free, no API key.
