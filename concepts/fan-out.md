# Fan-out

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 4 of 9: Many writes** · [Learning path](../README.md#learning-path)

## What it is

Fan-out means that one action causes many smaller operations. In a feed, it answers one question: when do we collect the tweets for a user?

- **Fan-out on read:** when the user opens the feed.
- **Fan-out on write:** when another user posts.

## Why?

- **Without it:** You do not know which work makes the feed slow, or who waits for it.
- **With it:** You decide who does the work: the reader who waits, or the system before the reader comes.
- **Simple idea:** Do the work when people read, or do it when people write. Select the side that has less work.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| A feed from many sources | Twitter, Instagram, a news feed |
| A strict limit for the read time | "The feed must load in less than 200 ms." |
| Some users have very many followers | A user with 10 million followers |

## How to introduce it?

1. **Start with fan-out on read.** It is simple, and it is sufficient for a small app.
2. **Tell when it is too slow:** the user follows many users, and the reader waits.
3. **Change to fan-out on write,** and compare the numbers.
4. **Name the problem before the interviewer does:** a user with 10 million followers.
5. **End with the hybrid.**

## The options

### Fan-out on read

![Fan-out on read: the feed request reads the newest tweets of each followed user, and then sorts them](../images/concepts/fan-out-read.svg)

The system builds the feed when the user opens it.

| Pros | Cons |
|---|---|
| A new tweet needs only one write. | The read is slow if the user follows many users. |
| Simple: no second copy of the feed. | The user waits while the system does the work. |

**Use it when:** The app is small, or a user has very many followers.

### Fan-out on write

![Fan-out on write: the system saves the tweet one time, and adds only the tweet ID to the feed list of each follower](../images/concepts/fan-out-write.svg)

When a user posts, the system saves the tweet one time. Then it adds only the tweet ID to the feed list of each follower.

| Pros | Cons |
|---|---|
| The read is fast, because the feed is ready. | A user with 10 million followers causes 10 million writes for one tweet. |
| The work occurs before the user opens the feed. | A follower can see the tweet some seconds late. |

**Use it when:** People read much more frequently than they post, and the authors have few followers, for example 200.

### Hybrid

![Hybrid fan-out: tweet IDs of usual users come from the ready feed list, tweets of users with very many followers come from a cache, and the system merges the two by time](../images/concepts/fan-out-hybrid.svg)

Use the two methods together. When the user opens the feed, merge the two lists by time.

- **Usual users (200 followers):** fan-out on write.
- **Users with very many followers (10 million):** fan-out on read. Keep their newest tweets in a [cache](cache.md), because all followers read the same data.

| Pros | Cons |
|---|---|
| Fast reads, and no tweet causes 10 million writes. | Two paths to build and to operate. |
| The cache serves the popular tweets. | Each read must merge two lists. |

**Use it when:** Most users have few followers, but some have millions.

## Example: why fan-out on write?

People open the feed more frequently than they post. Ani follows 200 users. Each one posts 2 tweets each day, and Ani opens the feed 10 times each day.

| Method | Work each day for Ani's feed | When |
|---|---|---|
| Fan-out on read | 10 × 200 = 2,000 lookups | While Ani waits |
| Fan-out on write | 200 × 2 = 400 small ID writes, and 10 list reads | The writes occur before Ani opens the feed |

## Check yourself

<details>
<summary>1. Why does fan-out on write save only the tweet ID in each feed list?</summary>

The tweet is saved one time, so there are no copies of the text to keep correct. An ID is also much smaller than the full tweet.
</details>

<details>
<summary>2. A user with 10 million followers posts a tweet. What goes wrong with fan-out on write, and what is the fix?</summary>

One tweet causes 10 million writes. For this user, use fan-out on read with a cache, and merge the result with the ready feed list.
</details>

<details>
<summary>3. You design a feed for a small app. Which method do you select?</summary>

Fan-out on read. It is simpler and sufficient. Change it only when the feed becomes too slow.
</details>

## Related

- [High-level design](high-level-design.md): the simple Twitter design before this deep dive.
- [01. Scale reads](../patterns/01-scale-reads.md), [02. Scale writes](../patterns/02-scale-writes.md)
- [Sharding: Hot spots](sharding.md#hot-spots): the same problem in a database.

---

← Previous: [01. Scale reads](../patterns/01-scale-reads.md) · Next: [02. Scale writes](../patterns/02-scale-writes.md) →
