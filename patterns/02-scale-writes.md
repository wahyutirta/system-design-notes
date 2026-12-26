# 02. Scale writes

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 4 of 9: Many writes** · [Learning path](../README.md#learning-path)

## Problem

One database server has a maximum write rate. Read replicas do not help, because each replica must also apply all writes.

## Why?

- **Without it:** One server must accept all writes. At the peak, writes become slow, time out or get lost.
- **With it:** Shards divide the writes across servers. Queues and batches make the peaks smaller.
- **Simple idea:** If one server cannot do all the writes, divide them, delay them or combine them.

## Before you start

- [Calculate](../concepts/capacity-estimation.md) the writes per second first.
- Compare the result with one good database server. Examine the problem at more than 10,000 writes/s. Near 50,000 writes/s, one primary is probably not sufficient. See [Numbers to know](../concepts/numbers-to-know.md#storage-and-sharding).
- First, try a larger server (vertical scaling). Shard only when your estimate is more than one server can do.
- Remove the [indexes](../concepts/database-indexes.md#the-cost-slower-writes) that no main query uses. Each index adds a write to each insert, update and delete.

**Worked estimate: a ride app**

| Number | Assumption or calculation |
|---|---|
| Active drivers at the peak | 500,000 (assumption) |
| Location update from each driver | One each 5 seconds (assumption) |
| Writes each second | 500,000 / 5 = 100,000 writes/s |
| One database server | Approximately 10,000 to 50,000 simple writes/s |
| Result | Approximately 2 to 10 times more than one server. You need shards, or an in-memory store, and load shedding. |

Say the numbers aloud in the interview. The result tells you which steps you need.

### Vertical partitioning: separate different types of data

Put data with different write rates in separate tables or databases. Example: posts and view counts.

| Data | How it changes | Where to put it |
|---|---|---|
| Posts | Written one time, and rarely changed. No post can be lost. | A relational database |
| View counts | Changed on each view. A small loss is acceptable. | A separate table, or a separate fast store |

- **A separate table** stops the many updates of the counts from slowing down the posts table. But the server still does all the writes.
- **A separate database** on its own server divides the write load.

**Trade-off:** A read of a post with its view count needs two queries. For the difference from sharding, see [Partitioning or sharding?](../concepts/sharding.md#partitioning-or-sharding)

## A load balancer does not scale database writes

- A [load balancer](../concepts/load-balancing.md) spreads write requests across many stateless app servers. This scales the app tier.
- But all those app servers still write to one primary database. The load balancer cannot send a write to any database node, because each key belongs to one primary or one shard.
- To spread the database writes, route each write by its shard key: hash routing or [consistent hashing](../concepts/consistent-hashing.md). This is step 1 below.

| Tier | How to spread the writes |
|---|---|
| App servers | Load balancer (any algorithm, for example least connections) |
| Database | Shards. Each write goes to the shard that owns its key. |

## Solution

![The write path: the app routes writes by shard key, sends writes that can wait to a queue, workers write in batches, and low-value writes are dropped](../images/patterns/scale-writes.svg)

### Step 1. Shard the data

Split the data across many database servers. Each [shard](../concepts/sharding.md) holds one part of the rows, and gets only the writes for its part.

- **Select the shard key** from your most frequent query. Example: if most queries find data by `user_id`, shard by `user_id`. A good key has many distinct values and spreads the data equally.
- **Select the distribution method.** Hash with [consistent hashing](../concepts/consistent-hashing.md) is the usual default. Range sharding helps range queries, but an increasing key makes the last shard hot.
- **Plan for the problems:** a hot key can overload one shard, and a query without the shard key must ask all shards (scatter-gather).

| Method | In one line |
|---|---|
| Range | Each shard holds a range of keys. Range queries go to one shard. |
| Hash | `hash(key) mod N`. Equal spread, but most keys move when N changes. |
| Consistent hashing | Only approximately 1/N of the keys move when you add a shard. |
| Directory | A lookup table says where each key is. Full control, but one more lookup. |

For the picture of each method, the shard key rules, hot spots, cross-shard queries and cross-shard transactions, see [Sharding](../concepts/sharding.md).

### Step 2. Add a queue to absorb peaks

- The queue holds writes during a peak.
- Workers read from the queue and write to the database at a constant rate.

**Trade-off:** The write is not visible immediately. The user must accept a short delay.

### Step 3. Use load shedding

- When the system is overloaded, drop the least important writes.
- Example: a ride app can drop some driver location updates, because the next update comes in a few seconds.
- Do not drop writes that users cannot lose, for example payments.

### Step 4. Batch the writes

- Workers collect many writes and send them as one database operation.
- Example: count 1,000 "like" events in memory, then write one count update.

**Trade-off:** If a worker fails before it writes the batch, the batch is lost. Use this step only for data where a small loss is acceptable.

## Also know

- **Write-optimized databases:** Databases with an LSM tree (log-structured merge tree), for example Cassandra, can accept more writes than a usual relational database. An LSM tree first writes to memory and to an append-only log. Later, it writes sorted files to disk in large blocks. Sequential writes are much faster than the random writes of a B-tree. The cost: a read can need to look in many files. See [LSM tree](../concepts/database-indexes.md#lsm-tree).
- **Resharding:** When you add shards, you must move data. [Consistent hashing](../concepts/consistent-hashing.md) decreases the quantity of data that moves. See [Sharding: Add shards](../concepts/sharding.md#add-shards-rebalancing).

## Interview tip

1. **Calculate the writes per second** at the peak, and compare the result with what one server can do.
2. **Try a larger server first.** Shard only when the numbers show that you must.
3. **Select the shard key** from the most frequent query. Tell what occurs to the queries that do not use the key (scatter-gather).
4. **Name the hot key,** and how you spread it.
5. **Add a queue, batches or load shedding** only for writes that can wait or can be lost. Never for payments.

**Example answer:** "500,000 drivers each send a location every 5 seconds, so 100,000 writes each second. That is too much for one server. I shard by `driver_id` with consistent hashing. A lost location update is acceptable, because the next one comes in 5 seconds. Thus, when the system is overloaded, I drop updates."

## Check yourself

<details>
<summary>1. Why do read replicas not help with too many writes?</summary>

Each replica must also apply each write. All writes still go to one primary.
</details>

<details>
<summary>2. You shard orders by <code>user_id</code>. What occurs to the query "all orders from May"?</summary>

It must go to all shards, and the results are merged (scatter-gather). This is slow. If this query is frequent, keep a separate copy of the data for it, for example in an analytics store.
</details>

<details>
<summary>3. One celebrity gets 1,000 times more likes than other users. How do you spread the writes?</summary>

Add a suffix to the hot key, for example `post42_0` to `post42_9`. The writes spread across 10 shards. A read gets all 10 parts and adds them.
</details>

<details>
<summary>4. Which writes can you batch or drop, and which must you never drop?</summary>

Batch or drop writes where a small loss is acceptable: view counts, likes, location updates. Never drop payments, orders or other writes that users cannot lose.
</details>

## Related

- [Fan-out](../concepts/fan-out.md): one tweet that causes millions of writes.
- [Sharding](../concepts/sharding.md): shard keys, distribution methods, hot spots and cross-shard operations.
- [Load balancing](../concepts/load-balancing.md): why it scales the app tier but not database writes.
- [01. Scale reads](01-scale-reads.md)
- [03. Deal with contention](03-contention.md): shard so that contended data stays on one shard.
- [05. Manage long-running tasks](05-long-running-tasks.md): queues and workers.
- [Message queues](../concepts/message-queues.md): partitions, hot partitions and backpressure.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- [Hello Interview: Common patterns](https://www.hellointerview.com/learn/system-design/in-a-hurry/patterns)

---

← Previous: [Fan-out](../concepts/fan-out.md) · Next: [05. Manage long-running tasks](05-long-running-tasks.md) →
