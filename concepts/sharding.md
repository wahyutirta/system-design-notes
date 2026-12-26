# Sharding

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Sharding splits one large database into many smaller databases. Each small database is a **shard**. It holds a part of the rows, on its own server. Together, the shards hold all the data.

- Each row belongs to exactly one shard.
- The **shard key** is the column that decides which shard holds a row, for example `user_id`.
- The **distribution method** maps each key to a shard: by range, by hash, or with a lookup table (a directory).

**Sharding is not replication.** [Replication](replication.md) copies all the data to more servers. Sharding divides the data. Most systems use both: each shard has its own replicas.

### Partitioning or sharding?

![Partitioning or sharding: horizontal partitioning splits the rows in one server, vertical partitioning splits the columns in one server, and sharding splits the rows across servers](../images/concepts/partitioning-or-sharding.svg)

Partitioning splits a table inside one database server. Sharding splits the data across many servers.

| Term | What it splits | Example |
|---|---|---|
| Horizontal partitioning | The rows, in one server | One part for each year of orders |
| Vertical partitioning | The columns, in one server | A long biography in a separate part, away from the name and the email |
| Sharding | The rows, across many servers | Users 1 to 1,000,000 on server A, and the next users on server B |

- Vertical partitioning is not vertical scaling. Vertical scaling means a larger server.
- You can also move a vertical part to a separate database, for example the view counts. See [02. Scale writes](../patterns/02-scale-writes.md#vertical-partitioning-separate-different-types-of-data).
- Many engineers use "partitioning" and "sharding" for the same thing. In an interview, say if the data is on one server or on many.

## Why?

- **Without it:** One server holds all the data. At some point, a bigger server is too expensive or not available. Queries become slow, backups take hours, and the disk I/O or the CPU is always full.
- **With it:** Each shard holds a part of the data and gets a part of the traffic. When the data grows, you add shards.
- **Simple idea:** Split the data by a key, so each server holds and serves only its part.

**The cost:** Sharding solves a scale problem, but it adds new problems:

- One shard can get much more traffic than the others (a hot shard).
- A query that does not use the shard key must ask all shards.
- A transaction across two shards is difficult.
- When you add a shard, you must move data (rebalancing).

## When to bring it up?

Bring it up in the deep dive about scale. Justify it with a number. Do not shard by default.

| Signal in the interview | Example |
|---|---|
| Storage | The data is larger than one server can hold: "50 TB, and it grows 5 TB each month." |
| Write throughput | More writes than one primary can do. Read replicas do not help, because each replica also applies each write. |
| Read throughput | Only after [read replicas and a cache](../patterns/01-scale-reads.md) are not sufficient. |
| Symptoms on one server | Queries are slow even with good [indexes](database-indexes.md). Backups and restores take too long. The disk I/O or the CPU is saturated. |

![When to shard: try indexes and a bigger server first; shard for storage or writes; for reads, use replicas and a cache first](../images/concepts/when-to-shard.svg)

**Do not shard too early.** Say the number first, and then decide. These limits are approximate. They depend on the server, the row size and the queries.

| Example | Decision |
|---|---|
| 10,000 writes/s and 100 GB | Usually one good server is sufficient. |
| 500 million users × 5 KB = 2.5 TB on disk | One server can hold it. With 10 times more data (25 TB), plan for shards. |
| 50,000 writes/s | One primary will probably have problems, so consider shards. |

These sizes are on disk. Data that must stay in memory needs shards much earlier. See [Capacity estimation](capacity-estimation.md). For the limits of other components, see [Numbers to know](numbers-to-know.md).

## How to introduce it?

1. **Justify it:** the storage, the write throughput or the read throughput, with numbers.
2. **Propose a shard key** from the access patterns. Say its cardinality, its distribution and which queries it serves.
3. **Select the distribution method.** Hash with [consistent hashing](consistent-hashing.md) is the usual default. Range if range queries are frequent. A directory if you need full control.
4. **Call out the trade-offs:** hot shards, cross-shard queries and cross-shard transactions. Tell how you handle each one.
5. **Tell how you handle growth:** how you add a shard, and how much data moves.

**What interviewers expect:** In the source video, a senior candidate suggests consistent hashing without a prompt. A junior or mid-level candidate usually gets the question: "What occurs when you add a shard?"

## Two decisions

Each sharding design answers two questions:

1. **What to shard by?** Select the shard key: which column groups the data. See [Choose a shard key](#choose-a-shard-key).
2. **How to distribute the keys?** Select the method: range, hash, consistent hashing or a directory. See [Distribution methods](#distribution-methods).

## Choose a shard key

| Property | Good key | Bad key |
|---|---|---|
| Cardinality (the number of distinct values) | High. Example: `user_id` has millions of values. | Low. Example: `country` or `status`. You can never have more shards than values. |
| Distribution | Even. Each value has a similar quantity of data and traffic. | Uneven. One value has most of the data, for example one very large customer. |
| Alignment with queries | The most frequent query includes the key, so it goes to one shard. Example: "all posts of a user", with `user_id` as the key. | The main query must ask all shards (scatter-gather). |

**Example: why is `created_at` a bad shard key?**

- With range sharding, all new rows go to the newest shard. Most reads also ask for recent data. Thus, one shard gets almost all the traffic, and the other shards are idle.
- With hash sharding, the writes spread. But a query like "the posts of the last hour" must ask all shards.
- A better key is the column of the main query, for example `user_id`.

**Compound shard key:** Combine two columns, for example `user_id` and `month`. Then the data of one very active user spreads across many shards. The cost: a read of all the data of that user must ask many shards.

## Distribution methods

### Range-based sharding

![Range sharding: each shard holds a range of IDs, and all new IDs go to the last shard](../images/concepts/range-sharding.svg)

Each shard holds a range of keys, for example user IDs 1 to 1,000,000.

| Pros | Cons |
|---|---|
| Range queries go to one shard. | If the key always increases (an ID, a time), all new data goes to the last shard (hot shard). |
| Simple to understand and to split: divide one range into two. | The ranges can become unequal, so you must split and move them. |

**Use it when:** Range queries are frequent, and the key does not always increase. Example: MongoDB ranged sharding.

**Example: a multi-tenant system.** Many companies use the same system, and each company has its own range of keys. The users of a company read only that range, so their queries go to one shard. The risk: one very large company can overload its shard.

### Hash-based sharding

![Hash sharding: the router hashes user_id and sends each user to one of 3 shards](../images/concepts/hash-sharding.svg)

`shard = hash(key) mod N`. A hash function spreads the keys equally. The hash is not random: the same key always gives the same shard.

| Pros | Cons |
|---|---|
| The data and the traffic spread equally. | A range query (for example, "all orders in May") must go to all shards. |
| No lookup table. Each server can calculate the shard. | When N changes, most keys move. From 4 to 5 shards, approximately 80% of the keys move. |

**Use it when:** Most queries find data by one key, and you do not add shards frequently. Example: MongoDB hashed sharding.

### Consistent hashing

![Consistent hashing ring: servers A, B and C; new server D takes only the keys between A and D](../images/concepts/consistent-hashing.svg)

Put the shards and the keys on a ring. Each key belongs to the next shard clockwise. A new shard takes keys only from its neighbor. Full explanation: [Consistent hashing](consistent-hashing.md).

| Pros | Cons |
|---|---|
| When you add or remove a shard, only approximately 1/N of the keys move. | More complex than `mod N`. |
| Virtual nodes spread the keys equally, and give a bigger server more keys. | One hot key still goes to one shard. |

**Use it when:** The number of shards changes over time. This is the usual default in an interview. Example: Cassandra, with virtual nodes.

### Directory-based sharding

![Directory-based sharding: the app asks a lookup table where user 42 is, and then reads shard 2; the celebrity has its own shard](../images/concepts/directory-sharding.svg)

A lookup table (the directory) stores the shard for each key or each group of keys. Each read and each write asks the directory first.

| Pros | Cons |
|---|---|
| Full flexibility: any key can go to any shard. | Each request needs one more lookup. Cache the directory in the app servers. |
| You can move one key: change its row. Example: give a celebrity its own shard. | The directory is a single point of failure and a possible bottleneck. Replicate it. |
| Custom logic is possible, for example a shard for each region. | You must keep the directory and the data in agreement while data moves. |

**Use it when:** You need control over where each key goes, for example for very large customers or for data that must stay in one country.

## Add shards (rebalancing)

The data grows, so you add shards. Then some data must move.

| Method | What moves when you add a shard |
|---|---|
| Hash `mod N` | Most keys |
| Consistent hashing | Approximately 1/N of the keys |
| Directory | Only the keys that you select |

**Many small shards on few servers:** Create more logical shards than servers at the start, for example 1,024 logical shards on 8 servers. To grow, move complete logical shards to new servers. The key-to-shard mapping never changes.

**Move data without downtime:**

1. Copy the data to the new shard in the background.
2. Copy the new writes too, from the change log of the database.
3. When the new shard has caught up, send the reads and the writes for those keys to it.
4. Delete the old copy.

## Hot spots

**Problem:** One key gets much more traffic than the other keys, for example a celebrity with millions of followers (see [Fan-out](fan-out.md)). Its shard is overloaded, and the other shards are idle. A good hash function does not help, because one key always goes to one shard.

| Fix | How it works | Cost |
|---|---|---|
| Compound shard key | Add a second column to the key, for example `user_id` and `month`. | A read of all the data of that user asks many shards. |
| Key suffix (key salting) | Add a suffix to the hot key: `user7_0` to `user7_9`. The data spreads across 10 shards. | A read must get all 10 parts and merge them. |
| Dedicated shard | Give the hot key its own shard on a bigger server. Use a small directory for the hot keys, and [consistent hashing](consistent-hashing.md) for all other keys. | You must find the hot keys, and keep the directory up to date. |
| Shard splitting | Split one hot shard into two. Some databases do this automatically, for example DynamoDB. | It helps when many busy keys share a shard. It does not help when one row gets all the traffic. |
| Cache | For hot reads, put a [cache](cache.md#hot-keys) in front of the shard. | Stale data. It does not help hot writes. |

![Hot keys: the router looks up the hot-key directory first and sends user 7 to the celebrity shard; all other keys use consistent hashing](../images/concepts/hot-key-hybrid.svg)

## Cross-shard operations

**Problem:** A query needs data from many shards, because the shard key does not match the query. Example: posts are sharded by `user_id`, and a user asks for "all posts with the tag #cats". The system must ask all shards and merge the results (scatter-gather).

![Cross-shard query: a query with the shard key goes to one shard; a query without it goes to all shards, and the router merges the results](../images/concepts/scatter-gather.svg)

Scatter-gather is slow, because it waits for the slowest shard. With 64 shards:

- One query makes 64 times the requests, so all the shards have more work.
- The requests run at the same time. Thus, the latency is that of the slowest shard, not 64 times the latency.
- With more shards, the chance that one of them is slow is higher.

| Fix | How it works | Trade-off |
|---|---|---|
| Select a better shard key | Shard by the column of the most frequent query. | Other queries can become cross-shard. |
| Cache or precompute the result | Store the result of the cross-shard query, and refresh it regularly. | The result can be stale. See [CAP and PACELC](cap-and-pacelc.md). |
| [Denormalize](data-modeling.md#denormalization) | Store a copy of the data in the shard that needs it, so a query needs no join with another shard. | Each write must update many shards. |
| A second copy with a different key (a global index) | Keep a second table, sharded by the other column, for example by tag. | Each write updates two places, and the copy can be behind. |

**Rule:** If many of your queries go to many shards, the shard key is probably wrong. Change the key first. Then cache, precompute or denormalize.

## Transactions across shards

**Problem:** One operation changes rows on two shards. Each shard has its own local transactions, but no shard can make the full operation atomic.

**Example:** Transfer $5 from Bob (shard A) to Alice (shard B).

![Transfer $5 from Bob to Alice: with 2PC, a coordinator crash leaves both rows locked; with a saga, the failed credit to Alice causes a refund to Bob](../images/concepts/bank-transfer.svg)

| Method | How it works | Problem |
|---|---|---|
| [Two-phase commit (2PC)](../patterns/03-contention.md#two-phase-commit-2pc) | A central coordinator asks both shards to prepare. Each shard locks its row and answers "ready". Then the coordinator tells both shards to commit. | Slow, and it holds locks. If the coordinator fails after "ready", both rows stay locked until it recovers. |
| [Saga](../patterns/03-contention.md#saga) | A sequence of small local transactions: deduct $5 from Bob, then add $5 to Alice. If a step fails, a compensation step undoes the previous steps: refund Bob. | Not isolated. For a short time, other reads see Bob without the $5 and Alice without it too. |

**What can fail in 2PC:** If Alice's shard fails before it answers "ready", the coordinator aborts, and Bob's row is released. The long block occurs when the coordinator itself fails after both shards answered "ready".

**Mental model:**

1. Avoid cross-shard transactions. Select a shard key that keeps the data of one operation on one shard. Example: shard bank data by `account_id`, and keep all rows of one account together.
2. If an operation must change two shards, use a saga with compensation.
3. Use 2PC only if the result must be atomic, and you can accept the cost.

For more on sagas and compensation, see [07. Multi-step processes](../patterns/07-multi-step-processes.md).

## How tools do this

| Method | Examples |
|---|---|
| Range | MongoDB ranged sharding. Google Spanner: it splits the key range automatically, by size and by load. |
| Hash | MongoDB hashed sharding. Citus, an extension for PostgreSQL: each shard has a range of hash values. |
| Range of a calculated ID | Vitess, for MySQL: it calculates an ID from the shard key, with a method that you select. Each shard has a range of these IDs. |
| Consistent hashing | Cassandra (a token ring, with virtual nodes) |
| Directory | A lookup table that you build yourself, in a small replicated database |

## Check yourself

<details>
<summary>1. Why is <code>country</code> a bad shard key for a global social network?</summary>

Low cardinality and an uneven distribution. There are only approximately 200 values, so you can never have more than approximately 200 shards. A few countries also have most of the users.
</details>

<details>
<summary>2. You have 4 shards with <code>hash(key) mod 4</code>, and you add a fifth. What occurs, and what is the fix?</summary>

Approximately 80% of the keys move to a different shard. Use consistent hashing: then only approximately 1/N of the keys move.
</details>

<details>
<summary>3. Posts are sharded by <code>user_id</code>. The feed needs "the latest posts with tag #cats". What are your options?</summary>

The query must ask all shards (scatter-gather). Options: precompute or cache the result for each tag, or keep a second copy of the posts sharded by tag.
</details>

<details>
<summary>4. A celebrity overloads one shard. A better hash function does not help. Why, and what does?</summary>

One key always goes to one shard, whatever the hash function. Give the celebrity a dedicated shard through a small directory, add a suffix to spread the key, or cache the reads.
</details>

<details>
<summary>5. Bob sends $5 to Alice, and the two accounts are on different shards. How do you make it safe?</summary>

Use a saga: deduct $5 from Bob, then add $5 to Alice. If the second step fails, a compensation step refunds Bob. Each step must be idempotent, because a step can run again after a retry.
</details>

## Related

- [02. Scale writes](../patterns/02-scale-writes.md)
- [03. Deal with contention](../patterns/03-contention.md): keep contended data on one shard, 2PC and sagas.
- [Replication](replication.md): replicas for each shard.
- [Consistent hashing](consistent-hashing.md)
- [Load balancing](load-balancing.md)
- [Caching and caching patterns](cache.md): hot keys.
- [Message queues](message-queues.md#partitions-and-ordering): topic partitions have the same hot-key problem.

## Sources

- Video: [Sharding in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=L521gizea4s)
- [MongoDB documentation: Sharding](https://www.mongodb.com/docs/manual/sharding/)
- [Apache Cassandra documentation: Dynamo (consistent hashing and virtual nodes)](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)
- [Vitess documentation: Sharding](https://vitess.io/docs/24.0/reference/features/sharding/)
- [Citus documentation: Concepts](https://docs.citusdata.com/en/stable/get_started/concepts.html)
- [Google Spanner documentation: Schema and data model](https://docs.cloud.google.com/spanner/docs/schema-and-data-model)
- [Amazon DynamoDB paper (USENIX ATC 2022)](https://www.usenix.org/conference/atc22/presentation/elhemali): a hot shard splits automatically.
- [Hello Interview: Sharding](https://www.hellointerview.com/learn/system-design/core-concepts/sharding)
