# Delivery framework

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 1 of 9: Method** · [Learning path](../README.md#learning-path)

## What it is

The delivery framework is the sequence of steps in a system design interview. It starts with the requirements and ends with the deep dives.

![Delivery framework: requirements, core entities, API, high-level design and deep dives, in this sequence; capacity estimation is optional](../images/concepts/delivery-framework.svg)

## Why?

- **Without it:** You start with caches and shards. The time ends before you have a design that works.
- **With it:** You always know the next step, and each step uses the result of the step before.
- **Simple idea:** Agree on the problem, make a simple design that works, and then make it better.

## The steps

| Step | Goal | Result |
|---|---|---|
| 1. [Requirements](requirements.md) | Agree on what to build, and how well it must work | The top 3 functional requirements, and 3 to 5 qualities with numbers |
| [Capacity estimation](capacity-estimation.md) (only if necessary) | Answer one design question with math | A decision, for example "one server is sufficient" |
| 2. [Core entities](core-entities.md) | Name the main things of the system | A short list, for example User, Tweet, Follow |
| 3. [API design](api-design.md) | Define the contract with the clients | One endpoint for each functional requirement |
| 4. [High-level design](high-level-design.md) | Draw a simple system that makes each endpoint work | Boxes, arrows and the important fields |
| 5. [Deep dives](high-level-design.md#deep-dives) | Meet the non-functional requirements | A better design, with a reason for each change |

Capacity estimation has no number, because it has no fixed position. Do it when a result can change the design.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| The start of each design problem | "Design Twitter." |
| You do not know what to do next | Go to the next step of the framework. |
| The discussion goes too deep, too early | "I will write that down, and use it in the deep dives." |

## How to introduce it?

1. **Tell your plan in one sentence.** "I will start with the requirements, then the entities and the API, then a simple design, and then the deep dives."
2. **Say when you go to the next step.** Then the interviewer can follow you.
3. **Ask for agreement** after the requirements, before you design.

**The downside:** The framework is a guide, not a script. If the interviewer wants to go to a different part, go there.

## Check yourself

<details>
<summary>1. What are the steps, in sequence?</summary>

Requirements, core entities, API, high-level design, deep dives. Capacity estimation occurs only when a result can change the design.
</details>

<details>
<summary>2. You draw the first design, and you see that a cache can help. What do you do?</summary>

Say it, write it down and continue. Complete the functional requirements first, and use the cache in the deep dives.
</details>

<details>
<summary>3. Which step uses the functional requirements, and which step uses the non-functional requirements?</summary>

The high-level design makes the functional requirements work. The deep dives improve the design until it meets the non-functional requirements.
</details>

## Related

- [Requirements](requirements.md): the first step.
- [Sample problem: design YouTube](../problems/youtube.md)

## Sources

- [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)

---

Next: [Requirements](requirements.md) →
