# Cheatsheet

[Home](README.md) · [Glossary](glossary.md)

All 8 patterns on one page. Use this page for a quick revision before an interview.

## Patterns

| # | Pattern | Signal in the problem | First solution | At larger scale | Main trade-off |
|---|---|---|---|---|---|
| 01 | [Scale reads](patterns/01-scale-reads.md) | Many more reads than writes | Indexes | Replicas, cache, CDN | Stale data |
| 02 | [Scale writes](patterns/02-scale-writes.md) | Too many writes for one server | A larger server | Shards, queue, load shedding, batches | Cross-shard queries are slow |
| 03 | [Contention](patterns/03-contention.md) | Many users change the same item | Conditional write or row lock | Same shard for contended data, saga | Speed compared with correctness |
| 04 | [Large blobs](patterns/04-large-blobs.md) | Large files | Presigned URL to object storage | Multipart upload, CDN, event notification | Events can be late or lost |
| 05 | [Long-running tasks](patterns/05-long-running-tasks.md) | A task takes longer than approximately 1 second | Synchronous, if it is fast | Queue and [worker pool](concepts/threads-and-workers.md#worker-pool-system-level) | More parts that can fail |
| 06 | [Real-time updates](patterns/06-real-time-updates.md) | Users must see changes immediately | Polling | SSE or WebSocket with pub/sub | Stateful connections |
| 07 | [Multi-step processes](patterns/07-multi-step-processes.md) | Many steps across services | Queue with retries | Workflow engine ([Temporal](technologies/temporal.md), Step Functions) | A new system to operate |
| 08 | [Proximity search](patterns/08-proximity-search.md) | "Near me" | Bounding box query | Geospatial index (PostGIS, Redis GEO, Elasticsearch) | Edge cases at cell borders |

## Rules to remember

- Start with the simplest solution. Add complexity only when a number shows that you need it.
- Calculate first: reads per second, writes per second, data size.
- Select consistency or availability for each feature, not for the full system.
- Each retry needs an [idempotent](concepts/idempotency.md) operation, with a key that stays the same for each retry.
- Retry only temporary errors. Fail immediately on permanent errors.
- With a queue, say: at-least-once delivery, an idempotent consumer, a partition key for order, and a DLQ for poison messages.
- A queue absorbs short peaks. It cannot fix a consumer that is too slow for the average load.
- Keep contended data on one shard.
- Do not put blobs in the database.
- If a task is complete in less than approximately 1 second, keep it synchronous.

## Questions to ask the interviewer

- How many users, and how many requests each second?
- What is the read/write ratio?
- Can the data be some seconds old?
- What occurs if we lose some data (for example, one location update)?
- How large are the files?
- Do users need updates immediately?

## Concepts

- [Replication](concepts/replication.md)
- [CAP and PACELC](concepts/cap-and-pacelc.md)
- [Caching patterns](concepts/caching-patterns.md)
- [Redis expiration and eviction](concepts/redis-eviction.md)
- [Idempotency](concepts/idempotency.md)
- [Retries and circuit breakers](concepts/retries-and-circuit-breakers.md)
- [Threads and workers](concepts/threads-and-workers.md)
- [Message queues](concepts/message-queues.md)

## Technologies

- [Temporal](technologies/temporal.md)
- [Kafka](technologies/kafka.md)
- [RabbitMQ](technologies/rabbitmq.md)
- [Amazon SQS](technologies/sqs.md)
