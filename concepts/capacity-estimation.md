# Capacity estimation

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 1 of 9: Method** · [Learning path](../README.md#learning-path) · Part of the [delivery framework](delivery-framework.md)

## What it is

Capacity estimation is quick, approximate math about the load and the size of the data. It answers one design question, for example "Can one server hold this data?"

## Why?

- **Without it:** You add [shards](sharding.md) that you do not need, or you select one server that is too small. Or, you calculate many numbers and then only say "OK, that is large".
- **With it:** A number gives the reason for a design choice.
- **Simple idea:** Calculate only when the result can change the design.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| You must select between one server and [shards](sharding.md) | "Can one server count all the hashtags?" |
| You must select the type of storage | "Where do the videos go?" |
| The math cannot change your design | Do not calculate. Assume that the system is large and distributed. |

## How to introduce it?

1. **Skip the estimates at the start, and say so.** "I will calculate during the design, if a number can change a decision."
2. **Ask the design question first.** "Does this data fit in the memory of one server?"
3. **Say your assumptions,** and round the numbers.
4. **End with a decision.** "It is 1 GB, so one server is sufficient." For the limits of one server, see [Numbers to know](numbers-to-know.md).

**The downside:** Math uses interview time. Storage, daily active users (DAU) and queries per second (QPS) with no decision show only that you are good at math.

## Example 1: memory for the top 10 trending hashtags

**Question:** Can one server hold all the counts in memory?

| Part of one entry | Size |
|---|---|
| Hashtag text (approximately 40 English characters) | 40 bytes |
| Count | 8 bytes |
| Extra memory of the hash map | 50 bytes |
| **Total** | **Approximately 100 bytes** |

Thus, 100 bytes is the size of the full entry. It does not mean a hashtag of 100 characters.

| Number of hashtags | Memory | Decision |
|---|---|---|
| 10 million | 10 million × 100 bytes = 1 GB | One server is sufficient. |
| 10 billion | 10 billion × 100 bytes = 1 TB | Use [shards](sharding.md). |

**Text size:** In UTF-8, 1 English character is 1 byte. Other characters use 2 to 4 bytes.

## Example 2: storage for the tweet app

**Question:** Can the database hold the tweets and the videos?

**Assumptions:**

- 10 million daily users × 2 tweets = 20 million tweets each day.
- One tweet is 500 bytes (text, IDs and time).
- 1 of 10 tweets has a video. One video is 5 MB.

| Data | Each day | Each year | Decision |
|---|---|---|---|
| Text | 20 million × 500 bytes = 10 GB | Approximately 3.7 TB | A database. Plan for [shards](sharding.md) when it grows. |
| Video | 2 million × 5 MB = 10 TB | Approximately 3.7 PB | [Object storage](../patterns/04-large-blobs.md) with a CDN |

The videos use 1,000 times more storage than the text. This is why the two types of data go to different places.

## The order selects the data structure

An estimate tells you the size of a data structure. The necessary order tells you which one to use.

![Queue, stack and min-heap: a queue gives the oldest item first, a stack gives the newest item first, and a min-heap gives the smallest item first](../images/concepts/order-structures.svg)

| Structure | Which item comes out first | Example |
|---|---|---|
| Queue | The oldest: first in, first out (FIFO) | A notification service that sends messages in order |
| Stack | The newest: last in, first out (LIFO) | "Undo" in an editor |
| Min-heap | The smallest | Keep the top 10 trending topics |

- **Why a min-heap for the largest items?** The heap holds only 10 items, and the smallest is at the top. A new count replaces it only if the new count is larger.
- **What uses the memory?** The hash map of all the counts (1 GB or 1 TB), not the heap of 10 items.
- **Order in a distributed queue:** Many consumers can complete messages out of order. Use a [partition key](message-queues.md#partitions-and-ordering), for example the user ID.

## Check yourself

<details>
<summary>1. The interviewer says: "Design Twitter." Do you calculate the storage first?</summary>

No. Say that you will calculate during the design, when a result can change a decision.
</details>

<details>
<summary>2. One hashtag entry is 100 bytes. Can one server hold 10 million entries? And 10 billion?</summary>

10 million entries are 1 GB, so one server is sufficient. 10 billion entries are 1 TB, so use shards.
</details>

<details>
<summary>3. You need the 10 largest counts. Why use a min-heap, and not a max-heap?</summary>

The heap holds the current top 10. You must quickly find the smallest of them, because a larger count replaces it. A min-heap has that item at the top.
</details>

## Related

- [Requirements](requirements.md): the load of the tweet app, in tweets each second.
- [Numbers to know](numbers-to-know.md): the limits of one server.
- [Sharding](sharding.md), [Message queues](message-queues.md)
- [02. Scale writes](../patterns/02-scale-writes.md): an estimate for a ride app.
- [Sample problem: design YouTube](../problems/youtube.md): an estimate that selects a CDN.

## Sources

- [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)
- [RFC 3629: UTF-8](https://www.rfc-editor.org/rfc/rfc3629)

---

← Previous: [Requirements](requirements.md) · Next: [Core entities](core-entities.md) →
