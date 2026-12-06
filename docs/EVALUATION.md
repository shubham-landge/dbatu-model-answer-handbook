# Testing a prompt change

Use this before claiming that a new prompt version is "more accurate". It was moved here from the prompt's accuracy contract (December 2026 review), because it is guidance for whoever edits the prompt, not for the model doing a run.

1. **Fixed question set.** Build one set of papers with human-reviewed answer keys, and keep it unchanged between versions. Include:
   - clear and blurred scans
   - old/new scheme syllabus conflicts
   - faulty MCQs (no correct option, or two)
   - proofs with domain restrictions
   - numericals that need unit conversion and rounding
   - programs with edge cases, and SQL that SQLite runs differently from the paper's DBMS
2. **Same settings.** Run the old and the new prompt with the same model, effort and tools (e.g. `tools/autorun.py --model … --effort …`).
3. **Score separately:**
   - transcription fidelity
   - result correctness
   - citations that actually support the claim
   - appropriate uncertainty (unreadable data marked, not guessed)
   - false verification claims (a check reported as run when it was not)
4. **Repeat.** Run each paper several times per version and report the denominators (e.g. "41/48 results correct").
5. **No headline number without these results.** Do not state an accuracy percentage increase unless steps 1–4 were done.
