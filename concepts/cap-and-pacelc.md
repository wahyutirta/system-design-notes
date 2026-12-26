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
3. **Connect each choice to a mechanism.** Consistency: read from the primary, synchronous replication or a quorum. Availability: asynchronous replicas or a cache. See [Design choices](#design-choices).
4. **Tell what the user sees during a failure:** an error, or old data.

**Hints:**

- Start the [non-functional requirements](requirements.md#non-functional-checklist) with this choice, because it changes the design.
- A safe answer is eventual consistency. Select strong consistency for money, inventory and limited bookings.

**What interviewers expect:**

| Level | What to show |
|---|---|
| Junior and mid level | Explain C, A and P. Select C or A, and give a reason. |
| Senior and staff level | Also select for each feature, and name the [consistency level](#consistency-levels). |

## CAP theorem

A distributed system has three properties:

- **Consistency (C):** Each read gets the most recent write, or an error.
- **Availability (A):** Each request to a node that operates gets a response that is not an error. The response can be stale.
- **Partition tolerance (P):** The system continues to operate when the network between nodes fails.

A network partition can always occur, so you must accept P. During a partition, you must select C or A:

- **CP:** The system rejects some requests, so that it does not give stale data. Example: a replica that cannot reach the primary returns an error.
- **AP:** The system answers all requests, but some answers can be stale. Example: a replica that cannot reach the primary continues to serve its old data.

![CAP during a network partition: the CP replica returns an error, and the AP replica returns the old value](../images/concepts/cap-partition.svg)

**Example:** One server is in the USA, and one is in Europe. A user changes their name in the USA. The network between the servers fails before the change arrives in Europe. Then a user in Europe opens the profile.

- **Consistency:** The server in Europe shows an error.
- **Availability:** The server in Europe shows the old name.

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
| Causal | Related events have the correct order for all users. Example: a reply never shows before its post. |
| Read-your-writes | A user always sees their own changes. Other users can see them later. |
| Monotonic reads | A user never sees older data after newer data. |
| Eventual | All nodes show the same data after some time, if no new writes occur. |
| Weak | No promise that a read shows the latest write, or that the copies become the same. |

Eventual consistency is one type of weak consistency, with one more promise: the copies become the same.

## Select for each feature

| Feature | Select | Why |
|---|---|---|
| Ticket booking, bank balance, inventory | Consistency | Stale data can cause a double sale or a negative balance. |
| Social feed, likes, view count | Availability and low latency | Data that is some seconds old is acceptable. |
| User profile after an edit | Read-your-writes | The user must see the change immediately. Other users can see it some seconds later. |

One app can need both:

| App | Consistency | Availability |
|---|---|---|
| Ticketmaster | Book a seat | Show the event details |
| Tinder | A match: the two users must see it immediately | Show a profile: an old photo is acceptable |

**Important: a strong read alone does not prevent a double booking.** Two users can read "free" at the same time, and both answers are correct. Then both users book the seat. Check and change the seat in one step, for example with a [conditional write](../patterns/03-contention.md#conditional-write).

## Design choices

| You select | Usual design |
|---|---|
| Consistency | One primary for reads and writes. [Synchronous replication](replication.md#replication-modes). [Two-phase commit](../patterns/03-contention.md#two-phase-commit-2pc) only if it is necessary. |
| Availability | Many replicas with asynchronous replication. [Change data capture](cache.md#the-dual-write-problem) to update caches and other systems. |

## How tools do this

| Tool | What it does |
|---|---|
| DynamoDB | Each read request on a table selects eventual (default) or strong consistency. Reads from a global secondary index are always eventual. |
| Redis Cluster | During a network partition, the side with fewer primaries stops its service after a short time. Some confirmed writes can be lost, because the replication is asynchronous. |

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

<details>
<summary>4. Each read is strongly consistent. Can two users still book the same seat?</summary>

Yes. Both users can read "free" before one of them writes. Check and change the seat in one step: `UPDATE ... WHERE id = 42 AND status = 'free'`. If 0 rows change, the seat is not free.
</details>

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [03. Deal with contention](../patterns/03-contention.md)
- [Replication](replication.md)
- [Requirements](requirements.md)

## Sources

- [Amazon DynamoDB documentation: Read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html)
- [Redis Cluster specification: write safety and availability](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/)
- [Werner Vogels: Eventually consistent](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html)
- [Hello Interview: CAP theorem](https://www.hellointerview.com/learn/system-design/core-concepts/cap-theorem)
