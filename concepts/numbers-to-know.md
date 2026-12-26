# Numbers to know

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Numbers to know are the approximate speed and the approximate limits of modern components: a cache, a database, an app server and a message queue. You compare the load of your design with these limits.

## Why?

- **Without it:** You use old numbers, for example from 2010. Then you add [shards](sharding.md) and [caches](cache.md) too early.
- **With it:** You know when one server is sufficient, and when it is not.
- **Simple idea:** One modern server can do much more than you think. Add a component only when a number is near its limit.

## When to bring it up?

Do not start the interview with math. Use a number when it helps you to decide. See [Capacity estimation](capacity-estimation.md).

| Signal in the interview | Example |
|---|---|
| Shards or one database | "Do we need [shards](sharding.md) for 500 GB?" |
| The size of the cache | "Is one Redis server sufficient?" |
| The number of app servers | "How many servers do we need for 50,000 requests/s?" |
| A latency requirement | "The page must load in less than 200 ms, also in Europe." |

## How to introduce it?

1. **Ask the design question first.** "Can one database accept these writes?"
2. **Say each step aloud:** the load, the limit of one component, and the result. The interviewer wants to see how you think, not numbers from memory.
3. **Add spare capacity.** See [Example: how many servers?](#example-how-many-servers)
4. **End with a decision.** If the number is near a limit, examine the problem first. Try [indexes](database-indexes.md), a cache or a larger server before shards.

**The downside:** These are rough limits for good hardware and simple operations. Large messages and complex queries decrease them. Say "approximately", and say that you will measure.

## Latency

![Latency from memory to a different region: memory 100 ns, SSD 100 µs, network in one data center 0.5 to 2 ms, a database call 1 to 10 ms, between regions 50 to 150 ms](../images/concepts/latency-numbers.svg)

| Operation | Approximate time |
|---|---|
| Read from memory | 100 ns |
| Read from an SSD | 100 µs. Fast SSDs need less. |
| Network in one data center or region | 0.5 to 2 ms |
| A full call to a service or a database | 1 to 10 ms |
| Network between regions or continents | 50 to 150 ms, or more |

- **Memory is approximately 1,000 times faster than an SSD.** But a call to an external [cache](cache.md) also uses the network, so the user does not see the full difference.
- **Distance is the largest delay.** See [Users far from your servers](../patterns/01-scale-reads.md#users-far-from-your-servers).

Use these differences to decide if a cache or a second region is worth the complexity.

## What one component can do

These are approximate limits for one server.

| Component | What it can do |
|---|---|
| Cache, for example Redis | More than 100,000 operations/s. Latency of approximately 1 ms or less. Up to 1 TB of memory. |
| Database, for example PostgreSQL | Up to 50,000 transactions/s (TPS). Reads in less than 5 ms from its memory. 64 TiB of storage or more. |
| App server | More than 100,000 open connections. 8 to 64 CPU cores at 2 to 4 GHz. 64 to 512 GB of memory, up to 2 TB. |
| [Message queue](message-queues.md), for example Kafka | Up to 1 million small messages/s for each broker. Latency of less than 5 ms. Up to 50 TB of storage. |

**TPS (transactions per second):** One transaction can hold many reads and writes. Thus, TPS and writes/s are the same only when each transaction does one write.

## Warning signs and solutions

A warning sign tells you to examine the problem. It does not always mean shards. Try the solutions in sequence.

### Cache

| Warning sign | Solution |
|---|---|
| The memory is more than 80% full. | Add memory or cache servers. |
| The hit ratio is less than 80%. | Add memory, use a longer TTL, or [cache different data](cache.md#what-to-cache). A longer TTL also means older data. |
| Cache churn (thrashing): the cache removes items that users need again soon. | Add memory, or cache fewer items. |
| The latency stays above 1 ms. | Look for a [hot key](cache.md#hot-keys) or very large values first. Then add cache servers. More servers do not fix one hot key. |

### Database

| Warning sign | Solution |
|---|---|
| Reads from disk take more than 5 ms. | Add an [index](database-indexes.md), then a [cache](cache.md), then [read replicas](replication.md). If the reads are for many different items, a cache has few hits, so use replicas first. |
| Writes are more than 10,000 TPS. | Use a larger server, then write in [batches](../patterns/02-scale-writes.md#step-4-batch-the-writes), then use [shards](sharding.md). |
| Users are in many regions. | Put read replicas in each region, or keep the data of each user in their region. With replicas, the writes still go to the primary. |

### App server

| Warning sign | Solution |
|---|---|
| The CPU is more than 70% busy, the memory is more than 80% full, or the connections are near 100,000. | Add servers behind the [load balancer](load-balancing.md). |
| Responses are slower than the SLA. | Find the slow part first. It is frequently the database. |

**SLA (service level agreement):** The level of service that you promise, for example "99% of requests are complete in less than 200 ms".

### Message queue

| Warning sign | Solution |
|---|---|
| A broker is near 800,000 messages/s. | Add brokers, and divide the topic partitions between them. |
| The cluster is near 200,000 topic partitions. | Use fewer partitions, or a second cluster. This number is an older guideline: new versions of Kafka can have more. See [Kafka: Partition limits](../technologies/kafka.md#partition-limits). |
| The [consumer lag](message-queues.md#backpressure-producers-faster-than-consumers) increases: consumers are slower than producers. | Add consumers. If each partition already has a consumer, add partitions. New partitions can [break the order](message-queues.md#partitions-and-ordering) of some keys during the change. |

## Storage and sharding

| Data on disk | Decision |
|---|---|
| 500 GB | Too early for shards |
| A few TB | One PostgreSQL server is sufficient. |
| Tens or hundreds of TB | Consider [shards](sharding.md). |

**Writes:** These two numbers agree with the table in [Sharding: When to bring it up?](sharding.md#when-to-bring-it-up)

- **More than 10,000 writes/s:** Start to examine the problem. One good server is usually still sufficient.
- **Near 50,000 writes/s:** One primary is probably not sufficient.

**Memory is different from disk.** 1 TB is small on disk. In memory, 1 TB leaves no spare capacity on one server, so consider shards.

## Example: how many servers?

**Question:** The app gets 50,000 requests/s. One server can handle a maximum of 5,000 requests/s. How many servers do you need?

1. Divide the load by the maximum of one server: 50,000 / 5,000 = 10 servers. All 10 are 100% busy, so a small peak overloads them.
2. Add **spare capacity** (headroom). Use each server at a maximum of 70% CPU: 10 / 0.7 = 14.3.
3. Round up: 15 servers.

**Formula:** servers = requests/s ÷ maximum of one server ÷ 0.7

## Check yourself

<details>
<summary>1. The database has 500 GB and 2,000 writes/s. Do you shard?</summary>

No. Both numbers are far below the limits of one server.
</details>

<details>
<summary>2. You expect 30,000 requests/s. One server handles a maximum of 3,000. How many servers do you need at a maximum of 70% CPU?</summary>

30,000 / 3,000 = 10, and 10 / 0.7 = 14.3. Round up to 15 servers.
</details>

<details>
<summary>3. The cache hit ratio falls from 95% to 60%, and the memory is 98% full. What occurs, and what do you do?</summary>

This is cache churn: the cache removes items that users need again. Add memory or cache nodes, or cache fewer items.
</details>

## Related

- [Capacity estimation](capacity-estimation.md): how to calculate the load.
- [Sharding](sharding.md), [Caching and caching patterns](cache.md), [Message queues](message-queues.md)
- [Load balancing](load-balancing.md): divide the requests across the app servers.
- [Requirements](requirements.md): latency goals that you can measure.

## Sources

- [Hello Interview: Numbers to know](https://www.hellointerview.com/learn/system-design/core-concepts/numbers-to-know)
- [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832) (Jeff Dean and Peter Norvig): memory, SSD and network
- [Redis documentation: Benchmarks](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/benchmarks/): more than 100,000 operations/s
- [EDB: pgbench benchmark of PostgreSQL 12](https://www.enterprisedb.com/blog/pgbench-performance-benchmark-postgresql-12-and-edb-advanced-server-12): approximately 70,000 TPS on one large, tuned server
- [Amazon RDS documentation: Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html): 64 TiB for PostgreSQL
- [LinkedIn: Kafka benchmark](https://engineering.linkedin.com/kafka/benchmarking-apache-kafka-2-million-writes-second-three-cheap-machines): approximately 800,000 small messages/s from one producer, and a latency of 2 to 3 ms
