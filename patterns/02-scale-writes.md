# 02. Scale writes

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

One database server has a maximum write rate. Read replicas do not help, because each replica must also apply all writes.

## Why?

- **Without it:** One server must accept all writes. At the peak, writes become slow, time out or get lost.
- **With it:** Shards divide the writes across servers. Queues and batches make the peaks smaller.
- **Simple idea:** If one server cannot do all the writes, divide them, delay them or combine them.

## Before you start

- Calculate the writes per second first.
- One database server can usually do thousands of simple writes each second.
- First, try a larger server (vertical scaling). Shard only when your estimate is more than one server can do.

## A load balancer does not scale database writes

- A [load balancer](../concepts/load-balancing.md) spreads write requests across many stateless app servers. This scales the app tier.
- But all those app servers still write to one primary database. The load balancer cannot send a write to any database node, because each key belongs to one primary or one shard.
- To spread the database writes, route each write by its shard key: hash routing or [consistent hashing](../concepts/load-balancing.md#consistent-hashing). This is step 1 below.

| Tier | How to spread the writes |
|---|---|
| App servers | Load balancer (any algorithm, for example least connections) |
| Database | Shards. Each write goes to the shard that owns its key. |

## Solution

### Step 1. Shard the data

Each shard holds one part of the data. Each shard is on a different server.

**Select a shard method:**

#### Hash sharding

![Hash sharding: the router hashes user_id and sends each user to one of 3 shards](../images/patterns/hash-sharding.svg)

`shard = hash(user_id) mod N`. The same key always goes to the same shard, and neighbor keys go to different shards.

| Pros | Cons |
|---|---|
| The data spreads equally across the shards. | A range query (for example, "all orders in May") must go to all shards. |

**Use it when:** Most queries find data by one key, for example `user_id`.

#### Range sharding

![Range sharding: each shard holds a range of IDs, and all new IDs go to the last shard](../images/patterns/range-sharding.svg)

Each shard holds a range of keys, for example user IDs 1 to 1,000,000.

| Pros | Cons |
|---|---|
| Range queries go to one shard. | New data frequently goes to the same shard (hot shard). |

**Use it when:** Range queries are frequent, and new data does not all have the newest keys.

**Rules for the shard key:**

- Select the shard key from your most frequent query. Example: if most queries find data by `user_id`, shard by `user_id`.
- If a query needs data from many shards, the system must query all of them and merge the results (scatter-gather). Scatter-gather is slow.
- Use [consistent hashing](../concepts/load-balancing.md#consistent-hashing). When you add a shard, you then move only a small part of the data, not all of it.

**Problem: hot key.** One very popular user can overload one shard.
Fix: add a suffix to the hot key (for example, `user42_0` to `user42_9`). This spreads its data across 10 shards. A read must then get all 10 parts and merge them.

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

- **Write-optimized databases:** Databases with an LSM tree, for example Cassandra, can accept more writes than a usual relational database.
- **Resharding:** When you add shards, you must move data. [Consistent hashing](../concepts/load-balancing.md#consistent-hashing) decreases the quantity of data that moves.

## Interview tip

Calculate the writes per second, and compare the result with what one server can do. Then add steps only as necessary.

## Related

- [Load balancing](../concepts/load-balancing.md): why it scales the app tier but not database writes.
- [01. Scale reads](01-scale-reads.md)
- [03. Deal with contention](03-contention.md): shard so that contended data stays on one shard.
- [05. Manage long-running tasks](05-long-running-tasks.md): queues and workers.
- [Message queues](../concepts/message-queues.md): partitions, hot partitions and backpressure.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [01. Scale reads](01-scale-reads.md) · Next: [03. Deal with contention](03-contention.md) →
