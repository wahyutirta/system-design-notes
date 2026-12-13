# Instructions for Claude

This repo holds system design study notes. The owner sends short, rough notes. Your job is to fill the gaps and add the notes to this repo.

## When the owner sends new notes

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Follow its writing rules and file structure.
2. Find the correct folder: `patterns/`, `concepts/`, `technologies/` or `problems/`. A note about one tool or product goes in `technologies/`. A general idea that many patterns use goes in `concepts/`.
3. If a file for the topic exists, add to that file. Do not make a duplicate file.
4. For a new file, start from the correct file in `templates/`.
5. Separate the generic knowledge from the tool-specific knowledge. Follow "Generic or tool-specific" in CONTRIBUTING.md. A note from a video about one tool usually needs changes in two places: the generic note and the `technologies/` file.
6. Fill the gaps:
   - Start each note with the sections in "Note structure" in CONTRIBUTING.md. For a concept or a technology: What it is, Why?, When to bring it up?, How to introduce it?. Explain the idea before the details.
   - Complete the shorthand.
   - Add the reason for each choice.
   - Add the trade-offs, an interview tip and the related notes.
   - If the owner gives an incorrect fact, correct it.
7. Correct typos in technical names, for example "raw lock" to "row lock". Tell the owner which terms you corrected.
8. Before you write a fact that can change (a software version, a product limit, a default value), look it up. Add the source to the "Sources" section of the file.
9. Update these files:
   - `README.md`: the "Contents" tables and the "Sources" table.
   - `cheatsheet.md`: the "Simple idea" of each new note. For a new pattern, also the patterns table.
   - `glossary.md`: each new technical name.
10. Link terms to their notes. Follow "Links to other notes" in CONTRIBUTING.md. When you add a new note, also add links to it from the existing notes that mention its term. Then run `python3 scripts/check-links.py`. It must report 0 broken links.
11. Commit with a short message, for example `Add note: consistent hashing`. Push only when the owner asks.

## Do not

- Do not remove content that the owner wrote, unless it is incorrect. If you remove it, tell the owner why.
- Do not use a different word for a term that the glossary already defines.
- Do not write long paragraphs. Use lists and tables.
- Do not put tool settings, default values or tool behavior in `patterns/` or `concepts/`. Put them in `technologies/`.
