# CAP and PACELC

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

CAP and PACELC are two models for a distributed database that keeps copies of the data on many nodes. They tell you what you must give up when the copies cannot agree immediately.

- **CAP:** What occurs during a network failure between nodes.
- **PACELC:** What occurs during a network failure, and also during normal operation.

## Why?

- **Without it:** You promise data that is always correct and always available. The design then fails when the network fails or a replica is behind.
- **With it:** For each feature, you decide in advance what occurs when nodes do not agree: show an error, or show old data.
- **Simple idea:** When copies cannot agree, you must select correct data or a fast answer. You cannot always get both.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| The data has copies on many nodes or regions | Read replicas, a multi-region database |
| The interviewer asks about consistency | "What if two users read different values?" |
| Money, stock or bookings | Ticket booking, payments, inventory |
| A failure scenario | "What occurs if one region loses its network?" |

## How to introduce it?

1. **Do not label the full system.** List the main features.
2. **For each feature, select consistency or availability,** and tell why.
3. **Connect each choice to a mechanism.** Consistency: read from the primary, synchronous replication or a quorum. Availability: asynchronous replicas or a cache.
4. **Tell what the user sees during a failure:** an error, or old data.

## CAP theorem

A distributed system has three properties:

- **Consistency (C):** Each read gets the most recent write, or an error.
- **Availability (A):** Each request to a node that operates gets a response that is not an error. The response can be stale.
- **Partition tolerance (P):** The system continues to operate when the network between nodes fails.

A network partition can always occur, so you must accept P. During a partition, you must select C or A:

- **CP:** The system rejects some requests, so that it does not give stale data. Example: a replica that cannot reach the primary returns an error.
- **AP:** The system answers all requests, but some answers can be stale. Example: a replica that cannot reach the primary continues to serve its old data.

**Note:** The C in CAP is not the C in ACID.

- CAP consistency means that all nodes show the same latest data (linearizability).
- ACID consistency means that the data agrees with the database rules (constraints).

## PACELC: a better model for replication lag

CAP applies only during a network partition. But [replication lag](replication.md) occurs all the time, also when the network is good. PACELC adds this case:

- If a **P**artition occurs, select **A**vailability or **C**onsistency.
- **E**lse (the network is good), select **L**atency or **C**onsistency.

```mermaid
flowchart TD
    Q{Network partition?} -->|Yes| PA{Select}
    PA --> A["Availability: answer, maybe with stale data"]
    PA --> C1["Consistency: give an error, never stale data"]
    Q -->|No| EL{Select}
    EL --> L["Latency: asynchronous replicas, fast"]
    EL --> C2["Consistency: synchronous replicas, slower writes"]
```

Asynchronous replicas select L: reads and writes are fast, but stale reads are possible.
Synchronous replicas select C: there are no stale reads, but writes are slower.

## Consistency levels

From strongest to weakest:

| Level | What the user sees |
|---|---|
| Strong (linearizable) | Each read shows the latest write. |
| Read-your-writes | A user always sees their own changes. Other users can see them later. |
| Monotonic reads | A user never sees older data after newer data. |
| Eventual | All nodes show the same data after some time, if no new writes occur. |

## Select for each feature

| Feature | Select | Why |
|---|---|---|
| Ticket booking, bank balance, inventory | Consistency | Stale data can cause a double sale or a negative balance. |
| Social feed, likes, view count | Availability and low latency | Data that is some seconds old is acceptable. |
| User profile after an edit | Read-your-writes | The user must see the change immediately. Other users can see it some seconds later. |

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [03. Deal with contention](../patterns/03-contention.md)
- [Replication](replication.md)
