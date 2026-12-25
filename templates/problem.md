# Sample problem: design PRODUCT

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Why?

- **Why interviewers ask it:** Which patterns the problem uses.
- **What it tests:** The main difficulty of the problem.
- **Simple idea:** The core of the design in one sentence.

## Requirements

**Functional:**

- A user does X.

**Non-functional:**

- Speed, scale, availability, consistency.

Give a number to each non-functional requirement. See [Requirements](../concepts/requirements.md).

Ask the interviewer for the scale.

## Patterns that this problem uses

| Requirement | Pattern | Design |
|---|---|---|
| Requirement | [NN. Pattern](../patterns/NN-pattern-name.md) | Short design |

## Architecture

![Architecture: client, API servers and database](../images/problems/problem-name-architecture.svg)

Make the picture with `scripts/pictures/problems.py`. See "Pictures" in CONTRIBUTING.md.

## Main flows

1. First step.
2. Next step.

## Data model

| Table | Columns | Shard key |
|---|---|---|
| `table_name` | `id`, ... | `id` |

## Possible follow-up questions

- Question? (Short answer.)

## Check yourself

<details>
<summary>1. A question that tests the main idea of this note?</summary>

The answer, in 1 to 3 sentences.
</details>

<details>
<summary>2. A question about a trade-off or a failure case?</summary>

The answer, in 1 to 3 sentences.
</details>

## Related

- [Cheatsheet](../cheatsheet.md)
