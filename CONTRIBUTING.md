# How to write notes

[Home](README.md)

## Writing rules

All notes use ASD-STE100 Simplified Technical English (STE). These are the most important rules:

| Rule | Limit or example |
|---|---|
| Sentence length | 20 words maximum for an instruction. 25 words maximum for a description. |
| Instructions | One instruction in each sentence. Start with a verb: "Set a TTL on each key." |
| Voice | Active voice only. Write "The primary sends the write", not "The write is sent". |
| Tense | Simple present, simple past or simple future only. |
| Paragraph length | 6 sentences maximum. |
| One meaning | One word for each meaning, and one meaning for each word. |
| Structure | Use a list for steps. Use a table for a comparison. |

## Words to use

| Do not write | Write |
|---|---|
| utilize | use |
| ensure | make sure |
| initiate, commence | start |
| terminate | stop |
| via | through |
| prior to | before |
| in order to | to |
| a lot of | many, much |
| optimal | best |

## Technical names

- You can use the technical names of system design: load balancer, cache, shard, replica, queue.
- If a name is not clear, give its meaning when you first use it. Also add it to the [glossary](glossary.md).
- "Partition" has three meanings. Use the full term:
  - **Shard:** a part of the data in a database, on one server.
  - **Network partition:** a network failure between nodes.
  - **Topic partition:** a part of a topic in a message queue. In message queue notes, you can write "partition" after you say this one time.

## Links to other notes

- In each `##` section, link the first mention of a term that has its own note. Example: the first "idempotent" in a section links to `concepts/idempotency.md`.
- Do not link each mention. One link in each section is sufficient.
- Link tool names (Kafka, Temporal) to their `technologies/` file.
- Do not add links in headings, in code, or in the "Related" and "Sources" sections.
- In the glossary, link the term to the note that explains it.

## File types

| Folder | Content | Template |
|---|---|---|
| `patterns/` | One design pattern that solves one type of problem | [templates/pattern.md](templates/pattern.md) |
| `concepts/` | A general topic that many patterns use | [templates/concept.md](templates/concept.md) |
| `technologies/` | A deep dive into one tool or product, for example Temporal or Kafka | [templates/technology.md](templates/technology.md) |
| `problems/` | A sample interview problem | [templates/problem.md](templates/problem.md) |

## Note structure: what, why, when, how

Each note starts with the same sections, in this sequence:

| File type | Sections at the start |
|---|---|
| Concept and technology | What it is → Why? → When to bring it up? → How to introduce it? |
| Pattern | Problem → Why? → Solution |
| Sample problem | Why? → Requirements |

1. **What it is** (or **Problem** for a pattern): Explain the idea before the details. Do not start with a list of options.
2. **Why?**: Tell why we use it. Use these three bullets:
   - **Without it:** What goes wrong without it. Give a concrete example.
   - **With it:** What you get with it.
   - **Simple idea:** The core idea in one sentence that a beginner understands.
3. **When to bring it up?**: The signals in an interview that make this idea necessary: a requirement, a number or a question. Use a table: "Signal in the interview" and "Example". For a technology, use "Use it when" and "Do not use it when".
4. **How to introduce it?**: Numbered steps that tell what to say in an interview, in sequence. Include the main decisions and the downsides. This replaces the old "Interview tip" section.

Then write the details (how it works, options, trade-offs). A sample problem uses different bullets in "Why?": "Why interviewers ask it", "What it tests" and "Simple idea".

A pattern ends with an **Interview tip**: numbered steps that tell what to say, in sequence, and an **Example answer** with real numbers.

### Check yourself

Each note has a "Check yourself" section before "Related". It helps the reader test their memory before they read the answer.

- Write 3 or 4 questions. Ask about the main idea, a trade-off and a failure case. A good question has a concrete situation: "A worker crashes in the middle of a job. What occurs?"
- Put each answer in a `<details>` block, so that it stays hidden until the reader opens it.
- Keep each answer to 1 to 3 sentences. Link to the section that explains it, if necessary.

Copy each new "Simple idea" to [cheatsheet.md](cheatsheet.md).

## Generic or tool-specific

Keep general knowledge separate from the knowledge of one tool. Then the notes do not depend on one tool, and you can compare tools.

| Folder | Content | Rules |
|---|---|---|
| `patterns/`, `concepts/` | Generic knowledge | Explain the idea without a specific tool. Use tools only as examples. Give two or more examples when possible. Do not write tool settings or default values here. |
| `technologies/` | Knowledge of one tool | Start with the table "Generic concepts and how TOOL implements them". Link to the generic note for each idea. Do not explain the generic idea again. |
| `problems/` | A sample design | You can select a tool. Tell why, and give an alternative. |

**Test for each fact:** "Is this fact also true for a different tool?"

- If yes, it goes in `patterns/` or `concepts/`.
- If no (a setting name, a default value, a limit, a behavior of one tool), it goes in `technologies/`, with a source.

## File names

- Use lowercase letters and hyphens: `consistent-hashing.md`.
- Pattern files start with a two-digit number: `09-rate-limiting.md`.

## Links

- Use relative links, for example `[Caching and caching patterns](../concepts/cache.md)`.
- Each file starts with a navigation line to Home, Cheatsheet and Glossary.
- The [learning path](README.md#learning-path) in the README sets the reading sequence. It is not the sequence of the pattern numbers.
- Each note on the path has a stage line below the navigation line, and ends with links to the previous and next note on the path.
- When you add a note to the path, update the README table and the links in the notes before and after it.

## Pictures

Use designed SVG pictures, not Mermaid.

- Add a picture when a flow, a change of state or an architecture is easier to see than to read. A table that already shows the idea does not need a picture.
- Put each picture in `images/<folder>/`, for example `images/concepts/ack.svg`. Link it with `![Title: short description](../images/concepts/ack.svg)`. The text in the brackets describes the picture for readers who cannot see it.
- Do not draw a picture by hand. Write a function in `scripts/pictures/<folder>.py`, and add it to `PICTURES` in that file. Then run `python3 scripts/make-pictures.py <folder>`. The caching pictures have their own script: `python3 scripts/make-caching-pictures.py images/caching`.
- Look at each new picture in a browser before you commit. Text must not overlap lines or other text.
- Use the same colors in all pictures:

| Color | Meaning |
|---|---|
| Blue | Read |
| Orange | Write |
| Purple | Background work: queues, workers, replication |
| Grey, dashed | Response |
| Red | Delete, failure or risk |
| Green | Success |

### Compare options with picture blocks

When a note compares options that work in different ways (for example, the caching patterns or the shard methods), give each option its own block. Do not put the options in one table, with the pictures far from it. Each block has:

1. A heading with the name of the option.
2. A picture of that option.
3. One or two sentences: how it works.
4. A `| Pros | Cons |` table.
5. `**Use it when:**` and the situation.

Keep a table for reference data that does not need a picture, for example a list of tools, settings or algorithms.

## Checklist before you commit

- [ ] The note follows the writing rules.
- [ ] The note starts with the sections in "Note structure" for its file type.
- [ ] A pattern has an interview tip with an example answer. A concept or technology has "How to introduce it?". Each note has "Check yourself" and related links.
- [ ] Facts that can change have a source.
- [ ] `README.md` has a link to the note.
- [ ] `glossary.md` has each new technical name.
- [ ] Important terms link to their notes (first mention in each section).
- [ ] All relative links work. Run `python3 scripts/check-links.py`.
