# DBATU model-answer handbook (v11)

A prompt for making **labelled practice model-answer scripts** ("Model Answer – Practice Copy" on every page) for DBATU engineering exam papers. Use it with a cloud AI tool that can browse the web.

## How to use
1. Open a chat in a cloud AI tool with web browsing (and code execution, if available).
2. Attach the question paper, then paste **[`prompt/core-v11.md`](prompt/core-v11.md)**. Edit only its SETTINGS block.
3. The tool fetches the one subject entry it needs from `subjects/`, plus the official syllabus and authorised textbook sources from the links in Part R.
4. It replies in stages. Type `continue` after each stage.

## Files
| Path | What |
|---|---|
| `prompt/core-v11.md` | The prompt to paste (Parts A, B, C, E, R; about 27k tokens) |
| `subjects/<ID>.md` | One Part D subject entry per file (units, books, must-draw figures, checklists, common mistakes); see [`subjects/INDEX.md`](subjects/INDEX.md) |
| `full/handbook-v11-full.md` | Everything in one file, for tools that accept very long input |
| `tools/check_links.py` | Re-checks every link; run it each semester |

## Sources and rules
- Syllabi come from dbatu.ac.in.
- Textbooks are looked up only in authorised sources: publisher sites, Google Books previews, Open Library, NPTEL, and openly licensed books.
- No copyrighted textbook content is stored in this repository.
