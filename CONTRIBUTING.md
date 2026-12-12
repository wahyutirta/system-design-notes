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
- **Shard** means a part of the data on one server. **Network partition** means a network failure between nodes. Do not write "partition" alone, because it has two meanings.

## File types

| Folder | Content | Template |
|---|---|---|
| `patterns/` | One design pattern that solves one type of problem | [templates/pattern.md](templates/pattern.md) |
| `concepts/` | A general topic that many patterns use | [templates/concept.md](templates/concept.md) |
| `problems/` | A sample interview problem | [templates/problem.md](templates/problem.md) |

## File names

- Use lowercase letters and hyphens: `consistent-hashing.md`.
- Pattern files start with a two-digit number: `09-rate-limiting.md`.

## Links

- Use relative links, for example `[Caching patterns](../concepts/caching-patterns.md)`.
- Each file starts with a navigation line to Home, Cheatsheet and Glossary.
- Each pattern file ends with links to the previous and next pattern.

## Diagrams

Use Mermaid diagrams in a `mermaid` code block. GitLab shows them as pictures.

- Use `sequenceDiagram` for a flow between components over time.
- Use `flowchart LR` for an architecture.
- Do not start a label with a number and a period (for example "1. Upload"). Some Mermaid versions show this as a list error.

## Checklist before you commit

- [ ] The note follows the writing rules.
- [ ] The note has an interview tip and related links.
- [ ] Facts that can change have a source.
- [ ] `README.md` has a link to the note.
- [ ] `glossary.md` has each new technical name.
- [ ] All relative links work.
