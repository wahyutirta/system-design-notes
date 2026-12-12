# Instructions for Claude

This repo holds system design study notes. The owner sends short, rough notes. Your job is to fill the gaps and add the notes to this repo.

## When the owner sends new notes

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Follow its writing rules and file structure.
2. Find the correct folder: `patterns/`, `concepts/` or `problems/`.
3. If a file for the topic exists, add to that file. Do not make a duplicate file.
4. For a new file, start from the correct file in `templates/`.
5. Fill the gaps:
   - Complete the shorthand.
   - Add the reason for each choice.
   - Add the trade-offs, an interview tip and the related notes.
   - If the owner gives an incorrect fact, correct it.
6. Correct typos in technical names, for example "raw lock" to "row lock". Tell the owner which terms you corrected.
7. Before you write a fact that can change (a software version, a product limit, a default value), look it up. Add the source to the "Sources" section of the file.
8. Update these files:
   - `README.md`: the "Contents" tables and the "Sources" table.
   - `cheatsheet.md`: only for a new pattern.
   - `glossary.md`: each new technical name.
9. Make sure that all relative links work.
10. Commit with a short message, for example `Add note: consistent hashing`. Push only when the owner asks.

## Do not

- Do not remove content that the owner wrote, unless it is incorrect. If you remove it, tell the owner why.
- Do not use a different word for a term that the glossary already defines.
- Do not write long paragraphs. Use lists and tables.
