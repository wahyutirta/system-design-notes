# Requirements

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 1 of 9: Method** · [Learning path](../README.md#learning-path) · Part of the [delivery framework](delivery-framework.md)

## What it is

Requirements tell what you must design. They are the first step of a system design interview.

- **Functional requirement:** What a user can do. "A user can post a tweet."
- **Non-functional requirement:** How well the system does it. "The feed loads in less than 200 ms."

## Why?

- **Without it:** You design features that nobody asked for. You also cannot tell why you need a cache, a queue or a shard.
- **With it:** You have a short list of goals. Each part of the design has a reason.
- **Simple idea:** First agree on what the system does and how well it must do it. Then design only that.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| The start of each design problem | "Design Twitter." |
| The problem has many possible features | Tweets, search, messages, advertisements |
| A quality has no number | "It must be fast." |
| You must select between two designs | A stale feed or a slow feed |

## How to introduce it?

1. **Ask what users must do.** Select the 3 most important functional requirements.
2. **Say what you will not design.** Example: "I will not design search or messages."
3. **Select 3 to 5 non-functional requirements.** Use the [checklist](#non-functional-checklist), but do not say all of it.
4. **Give a number and a feature to each one.** Ask the interviewer to confirm the numbers.
5. **Use the list later.** Connect each design choice to one requirement.

**The downside:** A long list uses your interview time. Keep it short.

## Functional or non-functional?

Ask: "Is this an action of a user, or a quality of the system?"

| Statement | Type | Why |
|---|---|---|
| A user can post a short video. | Functional | It is an action. |
| A video starts in less than 1 second. | Non-functional | It is a quality with a number. |
| A user can retweet, quote and reply. | Functional | These are actions. |
| The system accepts 500 tweets/s. | Non-functional | It is a quantity of load. |
| Use object storage and a CDN. | Not a requirement | It is a solution. Put it in the design. |

## Write a requirement that you can measure

A good non-functional requirement names a **feature** and a **number**.

| Not clear | Clear |
|---|---|
| The system has low latency. | Search returns results in less than 500 ms for 99% of requests (p99). |
| Pages load rapidly. | The feed loads in less than 200 ms (p99). |
| The system scales. | The system supports 10 million daily users and 500 tweets/s at the peak. |
| The system does not lose data. | After the user sees "Posted", the tweet is not lost. |

## Non-functional checklist

Use this list to find the 3 to 5 qualities that make your system different.

| Quality | Question to ask | Possible design choice |
|---|---|---|
| Consistency or availability | During a network partition, does this feature show old data or an error? | See [CAP and PACELC](cap-and-pacelc.md) |
| Environment | Does the client have a small battery, little memory or a slow network (3G)? | Less [polling](../patterns/06-real-time-updates.md#polling), batches, small responses |
| Scalability | Are there more reads or more writes? When are the peaks? | [Scale reads](../patterns/01-scale-reads.md), [scale writes](../patterns/02-scale-writes.md) |
| Latency | How fast must the response be? Which requests need much work? | [Cache](cache.md), or do the work before the request |
| Durability | What occurs if the system loses saved data? | [Replication](replication.md), backups |
| Security | Who can read or change the data? | Authentication, authorization, encryption ([HTTPS](https.md)) |
| Fault tolerance | What occurs when one part fails? | Redundancy, [failover](replication.md#failover), [retries](retries.md) |
| Compliance | Which laws or standards apply? | Rules for storage location, deletion and audit |

### Consistency or availability

- Select for each feature, not for the full system. A feed can be stale. A payment cannot.
- **Availability:** Show stale data. **Consistency:** Wait, or return an error, until the data is in sync.
- You cannot select "no network partitions". They occur in each distributed system.
- High availability is a related but different idea. It is uptime, for example 99.9% of the time.

### Scalability

- **Peaks:** Ask about the time of day, events and holidays. A [message queue](message-queues.md) can absorb a short peak of writes.
- **Many reads:** Use indexes, replicas, a cache and a CDN.
- **Many writes:** Use [shards](sharding.md), queues and batches.

### Latency

Some requests need little work, and some need much work. Find the second type early, because it changes the design.

- **Little work:** Get one tweet by its ID.
- **Much work:** Search all tweets, or build a feed from 1,000 followed users.

Distance also adds delay. See [Users far from your servers](../patterns/01-scale-reads.md#users-far-from-your-servers).

One solution for much work is to do it before the request. For example, build the feed before the user opens it. See [Fan-out](fan-out.md).

### Durability

Durability means that **saved** data survives a crash or a disk failure. Decide how much loss is acceptable for each type of data:

| Data | Is a small loss acceptable? |
|---|---|
| Bank transfer | No |
| Tweet | No, after the user sees "Posted" |
| View count | Yes |

### Security and compliance

- **Authentication:** Who is the user? Example: a login, with a [session or a JWT](api-design.md#session-or-jwt).
- **Authorization:** What can the user do? Example: role-based access control (RBAC).
- **Data protection:** Encrypt the data on the network and on the disk.
- **Compliance:** Laws and standards that apply to the data. Examples: GDPR for personal data, PCI DSS for card data.

A VPN and a login are security controls. Compliance can be the reason that you need them.

### Fault tolerance

Each type of failure has a different solution:

| Failure | Solution |
|---|---|
| A server stops | Redundancy: a second server does the work. A [load balancer](load-balancing.md) or a failover sends traffic to it. |
| A temporary error | A retry, with an [idempotent](idempotency.md) operation |
| A service fails again and again | A [circuit breaker](circuit-breakers.md) |
| A later step in a process fails | A [saga](../patterns/07-multi-step-processes.md): compensation steps undo the completed steps. |

**Redundancy is not idempotency.** Redundancy is an extra copy of a component. Idempotency means that two runs give the same result as one run.

## Example: design a tweet app

**Functional:**

1. A user can post a tweet with text or a short video.
2. A user can follow other users.
3. A user can see a feed of tweets from the users that they follow.

Not in this design: retweets, quotes, long threads and search.

**Non-functional:**

| Requirement | Design choice |
|---|---|
| The feed loads in less than 200 ms (p99). It can be some seconds old. | A cache, and a feed that the system builds before the request |
| For the feed, availability is more important than consistency. | During a network partition, show a stale feed, not an error. |
| A short video starts in less than 1 second. | [Object storage](../patterns/04-large-blobs.md) and a CDN |
| The system accepts 500 tweets/s at the peak. | Measure one primary first. Add shards only if it is too small. |
| After the user sees "Posted", the tweet is not lost. A retry does not make a duplicate. | Replication and an idempotency key |

### Calculate the load

This result can change the design: it tells you if one primary is sufficient. See [Capacity estimation](capacity-estimation.md). The numbers are assumptions for practice. Start from the daily users:

1. 10 million daily users × 2 tweets = 20 million tweets each day.
2. 20 million / 86,400 s = approximately 230 tweets/s.
3. The peak is approximately 2 times the average: approximately 500 tweets/s.

### What occurs if the server crashes during a post?

1. The app saves the draft on the device, with a unique [idempotency](idempotency.md) key.
2. The app sends the tweet and the key to the server.
3. The server saves the tweet and the key in one database transaction.
4. The server replies "success" only after the transaction is complete.
5. The app deletes the draft only after it gets "success".

If there is no reply, the app keeps the draft and sends it again with the same key.

| When the server crashes | Result |
|---|---|
| Before the transaction is complete | There is no tweet. The retry creates it. |
| After the transaction, before the reply | The tweet exists, but the app does not know. The server finds the same key on the retry, and does not create a duplicate. |

## Check yourself

<details>
<summary>1. "The system must support retweets." Is this functional or non-functional?</summary>

Functional. A retweet is an action of a user. A non-functional requirement tells how well the system does it, for example "A retweet shows in less than 1 second".
</details>

<details>
<summary>2. What is wrong with "The system must have low latency"?</summary>

It has no feature and no number. Write: "The feed loads in less than 200 ms (p99)."
</details>

<details>
<summary>3. A user says: "100 users each minute make 500 tweets each second." Is this possible?</summary>

Not for usual users. 500 tweets/s is 30,000 tweets each minute, so each user makes 300 tweets each minute. Start from the daily users and calculate the load.
</details>

<details>
<summary>4. The server saves a tweet and crashes before it replies. The app sends the tweet again. How do you prevent a duplicate?</summary>

The app sends the same idempotency key. The server finds the key in the database and returns the first result.
</details>

## Related

- [Delivery framework](delivery-framework.md): all the steps of the interview.
- [CAP and PACELC](cap-and-pacelc.md)
- [Idempotency](idempotency.md)
- [Replication](replication.md)
- [Sample problem: design YouTube](../problems/youtube.md)

## Sources

- [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)

---

← Previous: [Delivery framework](delivery-framework.md) · Next: [Capacity estimation](capacity-estimation.md) →
