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

![CAP during a network partition: the CP replica returns an error, and the AP replica returns the old value](../images/concepts/cap-partition.svg)

**Why "CA" is not a real option:** A system on more than one node cannot stop network failures. Thus, "select 2 of 3" is not correct. The real question is: during a partition, which do you give up, C or A?

**Note:** The C in CAP is not the C in ACID.

- CAP consistency means that all nodes show the same latest data (linearizability).
- ACID consistency means that the data agrees with the database rules (constraints).

## PACELC: a better model for replication lag

CAP applies only during a network partition. But [replication lag](replication.md) occurs all the time, also when the network is good. PACELC adds this case:

- If a **P**artition occurs, select **A**vailability or **C**onsistency.
- **E**lse (the network is good), select **L**atency or **C**onsistency.

![PACELC: with a partition select availability or consistency; else select latency or consistency](../images/concepts/pacelc.svg)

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

## Check yourself

<details>
<summary>1. During a network partition, a replica cannot reach the primary. A user reads from it. What are the two possible answers?</summary>

CP: the replica returns an error, so it never shows stale data. AP: the replica returns its old value, so the user gets an answer, but it can be stale.
</details>

<details>
<summary>2. Why does PACELC matter more than CAP in most daily operation?</summary>

Network partitions are rare, but replication lag occurs all the time. PACELC adds the normal case: select low latency (asynchronous replicas, maybe stale) or consistency (synchronous replicas, slower writes).
</details>

<details>
<summary>3. Design a ticket site. Which features need consistency, and which can be available but stale?</summary>

The seat booking and the payment need consistency, because stale data can sell one seat two times. The event description, the list of events and the review count can be stale for some seconds.
</details>

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [03. Deal with contention](../patterns/03-contention.md)
- [Replication](replication.md)
- [Requirements](requirements.md)
