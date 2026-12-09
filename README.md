# DBATU model-answer handbook (v12)

A prompt for making **labelled practice model-answer scripts** ("Model Answer – Practice Copy" on every page) for DBATU engineering exam papers. Use it with a cloud AI tool that can browse the web.

## How to use
**On a phone:** see [MOBILE.md](MOBILE.md) or the mobile page https://shubham-landge.github.io/dbatu-model-answer-handbook/ (copy buttons, setup for ChatGPT, Claude and Gemini).

1. Open a chat in a cloud AI tool with web browsing (and code execution, if available).
2. Attach the question paper, then paste **[`prompt/core-v12.md`](prompt/core-v12.md)**. Edit only its SETTINGS block.
3. The tool fetches the one subject entry it needs from `subjects/`, plus the official syllabus and authorised textbook sources from the links in Part R.
4. It runs to the final PDFs without stopping and shows short progress lines. If the tool still cuts a reply (its own output or time limit), type `continue`; it resumes from its saved state.

## Hands-off run (no chat)
`tools/autorun.py` sends the paper and the prompt to Claude with web search, web fetch and code execution, continues automatically whenever the model stops early, and downloads the finished files:

```bash
pip install "anthropic>=2.14"
export ANTHROPIC_API_KEY=...   # or: ant auth login
python3 tools/autorun.py paper.pdf --scripts 3 --profiles "Topper, Good, Average"
```

Files land in `runs/<paper>-<time>/` with `run-log.md`. `--dry-run` checks the inputs without calling the API; `--max-rounds` caps cost.

## Files
| Path | What |
|---|---|
| `prompt/core-v12.md` | The prompt to paste (Parts A, B, C, E, R; about 28k tokens) |
| `prompt/core-v11.md` | Previous version (stops after each stage), kept for reference |
| `subjects/<ID>.md` | One Part D subject entry per file (units, books, must-draw figures, checklists, common mistakes); see [`subjects/INDEX.md`](subjects/INDEX.md) |
| `full/handbook-v12-full.md` | Everything in one file, for tools that accept very long input |
| `tools/autorun.py` | Hands-off runner: paper in, PDFs out |
| `tools/level3_to_pdf.py`, `level3/` | Turn a text-only (Level 3) reply, e.g. from the Gemini app, into the two PDFs; on a phone, commit the reply to `level3/` and the *Level 3 → PDF* workflow returns them |
| `books/` | Textbook reference packs (notation, sign conventions, standard figures; no copied text) and links to openly licensed books; see [`books/INDEX.md`](books/INDEX.md). Phase 1 checks it first |
| `docs/EVALUATION.md` | How to test whether a prompt change really improves accuracy |
| `prompt/launcher.md` | 1.7k-character prompt that makes the app open the full prompt from its link (for phones) |
| `prompt/launcher-10-high.md` | 4.7k-character prompt for 10 varied high-scoring scripts (each 51+/60, all MCQs right) in 3 batches; works in any chat app, no API key |
| `.github/workflows/autorun.yml` | Runs `autorun.py` on GitHub, started from the GitHub app |
| `docs/index.html` | The mobile page |
| `tools/check_links.py` | Re-checks every link; run it each semester |

## Sources and rules
- Syllabi come from dbatu.ac.in.
- Textbooks are looked up only in authorised sources: publisher sites, Google Books previews, Open Library, NPTEL, and openly licensed books.
- No copyrighted textbook content is stored in this repository.
