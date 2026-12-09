# Using the prompt from a phone (ChatGPT, Claude, Gemini)

Mobile page with copy buttons: **https://shubham-landge.github.io/dbatu-model-answer-handbook/**

## Ways to use it, easiest first

| Way | Setup | Each paper | Real PDF files? |
|---|---|---|---|
| **A. Project / Gem** (recommended) | Once, on the web site in Chrome (desktop view) | Open the project in the app, attach the photo, type `start` | Claude and ChatGPT: yes, with their code/file tools on. Gemini: often HTML/text; save as PDF via Chrome → Share → Print |
| **B. Short prompt** | None | Attach the photo, paste [`prompt/launcher.md`](prompt/launcher.md) (1.7k characters) | Same as A. Needs web browsing on, so the app can open the full prompt from its link |
| **B2. 10 high-scoring scripts** | None | Attach the photo, paste [`prompt/launcher-10-high.md`](prompt/launcher-10-high.md) (4.7k characters). Type `next` after each batch | Same as B. Makes 10 differently written scripts, each 51+/60, in 3 batches |
| **C. GitHub Actions** | Once: add your Anthropic API key as a repository secret | GitHub app → Actions → *Make model answers (autorun)* → Run workflow → paste the paper link | Yes; download from the run's Artifacts. Never stops early; billed to your API key |

## A. Set up once

**Claude (Project)**
1. claude.ai → Projects → New project.
2. Project knowledge: add `core-v12.md` (download from the raw link on the mobile page).
3. Project instructions: paste `prompt/launcher.md`.
4. Settings → Capabilities: turn on code execution / file creation; turn on web search in the chat.
5. Phone: Claude app → the project → attach the photo → `start`.

**ChatGPT (Project or custom GPT)**
1. Create a Project (or a GPT); add `core-v12.md` as a file.
2. Instructions: paste `prompt/launcher.md`, then add:
   *"Before anything else, open core-v12.md with Python and print it in parts until you have read all of it."*
   (ChatGPT otherwise searches large files in pieces and can miss rules.)
3. Phone: ChatGPT app → the project → attach the photo → `start`. PDFs come back as download links.

**Gemini (Gem)**
1. gemini.google.com → Gems → New Gem. Instructions: paste `prompt/launcher.md`. Add `core-v12.md` as a file.
2. Phone: Gemini app → the Gem → attach the photo → `start`.
3. The Gemini app cannot send files, so it gives the scripts as text (Level 3). Copy the reply, open https://shubham-landge.github.io/dbatu-model-answer-handbook/pdf.html , paste, tap **Read scripts → Save as PDF**, then make the 2-up print copy on the same page. Everything stays on the phone. (Other route: commit the reply to `level3/`; see [level3/README.md](level3/README.md).)

## C. Set up GitHub Actions once
1. Get an API key at console.anthropic.com.
2. github.com → this repository → Settings → Secrets and variables → Actions → New repository secret: name `ANTHROPIC_API_KEY`, value your key. Only you (the repo owner) can start the workflow; the key is never shown in logs.
3. Paper link: a published paper link (e.g. batuonline), a Google Drive file shared as "Anyone with the link", or a file uploaded to `papers/` in this repo (public: published papers only).

## Tips
- Use the app's strongest model and turn on its thinking/reasoning mode.
- Phone apps may cut long replies sooner than the web. Type `continue`; the prompt resumes from its saved state.
- A clear, flat photo (all four corners, no shadow) gives the best Phase 0 reading.
