# High-level design

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 2 of 9: Simple design** · [Learning path](../README.md#learning-path) · Part of the [delivery framework](delivery-framework.md)

## What it is

The high-level design is a simple drawing of the system. It must make each [API](api-design.md) endpoint work.

- **Boxes** are the components: servers, databases, caches and queues.
- **Arrows** show how the data moves.

The **deep dives** come after it. They make the simple design better, until it meets the non-functional requirements.

## Why?

- **Without it:** You talk about caches and shards, but no endpoint works from start to end.
- **With it:** You have a complete system early. Each later change has a clear reason.
- **Simple idea:** First make a simple design that works. Then make it better in the deep dives.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| The [API](api-design.md) is complete | "Now I will draw the design for each endpoint." |
| All endpoints work | "Now I will compare the design with the non-functional requirements." |

## How to introduce it?

1. **Take one API endpoint at a time.**
2. **Draw only the components** that this endpoint needs.
3. **Explain your thoughts aloud:** what does the request do, and which data changes?
4. **Write the important fields** next to the database when the request gets there. See [Data modeling](data-modeling.md).
5. **Continue** with the next endpoint.

**The downside:** A simple design is slow in some cases. Say so, and correct it in the deep dives.

**Which tool for each box?** See [Key technologies](key-technologies.md).

**Before the interview:** Ask the recruiter which drawing tool the interview uses, for example Excalidraw. Practice with it.

## Keep it simple

- Complete the functional requirements first. Do not add caches or queues too early.
- If you see a possible improvement, say it, write it down, and continue.
- Do not write each field. The interviewer knows that a User has a name and an email.

## Example: Twitter

![Simple Twitter design: the client sends requests through a load balancer to the API servers, which read and write the Tweet and Follow data in one database](../images/concepts/twitter-simple-design.svg)

All three endpoints use the same path: client, [load balancer](load-balancing.md), API server, database.

| Endpoint | What occurs | Important fields |
|---|---|---|
| Post a tweet | Save one tweet | Tweet: `id`, `author_id`, `text`, `created_at` |
| Follow a user | Save one follow. The `follower_id` comes from the auth token, and the `followee_id` from the request body. | Follow: `follower_id`, `followee_id` |
| Get the feed | 1. Read the users that this user follows. 2. Read their newest tweets. 3. Sort by time, and return one page. | Uses Follow and Tweet |

The feed is slow for a user who follows many users. This is a topic for a deep dive.

## Deep dives

The deep dives take approximately 10 minutes.

1. **Examine each [non-functional requirement](requirements.md#non-functional-checklist).** Does the design meet it?
2. **Find the bottlenecks,** and correct them.
3. **Examine the edge cases.** Example: a server stops during a post.
4. **Improve the design** when the interviewer asks about a part.

**Who leads?** A junior candidate can wait for questions. A senior candidate must find the problems and lead the discussion.

**Do not talk all the time.** Stop after each topic, and let the interviewer ask questions. The interviewer wants to examine specific skills.

### Twitter deep dives

| Problem | Improvement | Note |
|---|---|---|
| More requests than one API server can do | More servers behind the load balancer (horizontal scaling) | [Load balancing](load-balancing.md) |
| Many reads | A [cache](cache.md) and read replicas | [01. Scale reads](../patterns/01-scale-reads.md) |
| Many writes, or much data | Database [shards](sharding.md) | [02. Scale writes](../patterns/02-scale-writes.md) |
| The feed must load in less than 200 ms | Build the feed before the user opens it | [Fan-out](fan-out.md) |

## Check yourself

<details>
<summary>1. You start the high-level design of Twitter. What do you draw first?</summary>

The path of one endpoint, for example "post a tweet": client, load balancer, API server, database. Then write the important Tweet fields next to the database.
</details>

<details>
<summary>2. Why not add a cache in the first drawing?</summary>

No requirement shows yet that you need it. Write the idea down, complete the endpoints, and add the cache in the deep dives.
</details>

<details>
<summary>3. The simple design is complete. How do you find a topic for a deep dive?</summary>

Compare the design with each non-functional requirement. Example: the feed must load in 200 ms, but the design reads the tweets of each followed user.
</details>

## Related

- [API design](api-design.md): the step before.
- [Data modeling](data-modeling.md): tables, fields and keys.
- [Fan-out](fan-out.md): the feed deep dive.
- [Sample problem: design Twitter](../problems/twitter.md): draw it yourself.

## Sources

- [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)

---

← Previous: [API design](api-design.md) · Next: [01. Scale reads](../patterns/01-scale-reads.md) →
