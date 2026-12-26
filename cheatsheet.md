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

## Why each pattern exists

| Pattern | Simple idea |
|---|---|
| [01. Scale reads](patterns/01-scale-reads.md) | Most data is read many more times than it is written. Thus, keep copies of the data near the reader. |
| [02. Scale writes](patterns/02-scale-writes.md) | If one server cannot do all the writes, divide them, delay them or combine them. |
| [03. Contention](patterns/03-contention.md) | When many users change the same item, make the check and the change one atomic step. |
| [04. Large blobs](patterns/04-large-blobs.md) | Keep file data away from your servers. Your servers give permission, and the storage moves the data. |
| [05. Long-running tasks](patterns/05-long-running-tasks.md) | Accept the work now, do it later, and tell the user when it is complete. |
| [06. Real-time updates](patterns/06-real-time-updates.md) | Let the server tell the client about a change, so the client does not need to ask again and again. |
| [07. Multi-step processes](patterns/07-multi-step-processes.md) | Record the progress of each step, so a crash never leaves a process half complete. |
| [08. Proximity search](patterns/08-proximity-search.md) | Divide the map into cells, and search only the cells near the user. |

## How patterns work together

One system usually needs many patterns. Example: a video platform.

| Part of the system | Pattern |
|---|---|
| Upload the video | [04. Large blobs](patterns/04-large-blobs.md) |
| Transcode the video | [05. Long-running tasks](patterns/05-long-running-tasks.md) |
| Show the progress to the user | [06. Real-time updates](patterns/06-real-time-updates.md) |
| Control the full workflow | [07. Multi-step processes](patterns/07-multi-step-processes.md) |

Start with the simple option for each part. Add complexity only for a clear requirement. For the full design, see [YouTube](problems/youtube.md).

## Rules to remember

- Start with the simplest solution. Add complexity only when a number shows that you need it.
- [Calculate](concepts/capacity-estimation.md) when the result can change the design: reads per second, writes per second, data size.
- Get the current user from the auth token, not from the request body. See [API design](concepts/api-design.md#security-who-is-the-current-user).
- A [session](concepts/api-design.md#session-or-jwt) is easy to cancel, but the server must store it. A JWT needs no lookup, but use a short expiry time and a refresh token.
- [Distance adds delay](patterns/01-scale-reads.md#users-far-from-your-servers): New York to London is 60 to 80 ms for each round trip. Use a CDN or a region near the users.
- Select consistency or availability for each feature, not for the full system. A safe answer is eventual consistency. Select strong consistency for money, inventory and limited bookings.
- A strong read alone does not prevent a double booking. [Check and change](patterns/03-contention.md#conditional-write) the seat in one step.
- Each retry needs an [idempotent](concepts/idempotency.md) operation, with a key that stays the same for each retry.
- Retry only temporary errors. Fail immediately on permanent errors.
- With a queue, say: at-least-once delivery, an idempotent consumer, a partition key for order, and a [DLQ](concepts/message-queues.md#dead-letter-queue-dlq) for poison messages.
- A queue absorbs short peaks. It cannot fix a consumer that is too slow for the average load.
- Keep contended data on one shard.
- Shard only when a number shows it: storage, or writes more than one primary can take. Select a [shard key](concepts/sharding.md#choose-a-shard-key) with many values, an equal spread, and the main query in it. Use consistent hashing by default.
- [Consistent hashing](concepts/consistent-hashing.md) makes the data equal, not the traffic. A [hot key](concepts/sharding.md#hot-spots) needs salting, copies or a dedicated shard.
- A [load balancer](concepts/load-balancing.md) scales the app tier, not the database. For the database, use replicas, a cache or shards.
- Use an L7 load balancer for HTTP APIs (routing by path, balance for each request). Use L4 for non-HTTP traffic, TLS passthrough or extreme throughput.
- [REST](concepts/rest.md) for the public API, [gRPC](technologies/grpc.md) between internal services. Paginate lists with a cursor. Set a deadline on each RPC call.
- For collaborative editing: [last write wins](concepts/real-time-collaboration.md) for separate fields, OT for online text with a central server, CRDT for offline or peer-to-peer.
- Do not put blobs in the database.
- Start with a relational database and a [normalized model](concepts/data-modeling.md). Denormalize only the slow, frequent reads.
- Copy data only when the total update work is small: how often it changes × how many copies. See [How to decide on a copy](concepts/data-modeling.md#how-to-decide-on-a-copy).
- Know one tool in each [category](concepts/key-technologies.md). Give one reason from this problem, not a general comparison.
- An [API gateway](concepts/api-gateway.md) selects the service. A load balancer selects one server of that service.
- If the response must be faster than 500 ms, do not put a [queue](concepts/message-queues.md) in the request path.
- Use a [stream](concepts/streams.md) for many consumers or replay. Use a queue for a list of jobs. A stream keeps the order only inside one partition.
- Release a [distributed lock](patterns/03-contention.md#distributed-lock) only if you still own it. For a ticket hold, a row with an expiry time is usually simpler.
- Add an [index](concepts/database-indexes.md) first. Add a [cache](concepts/cache.md) only when a number shows that it is necessary.
- Cache-aside and write-around need no extra component. The other [caching patterns](concepts/cache.md#which-patterns-need-an-extra-component) need a library, a service or a worker.
- A B-tree is the default. For very many writes, select a database with an [LSM tree](concepts/database-indexes.md#lsm-tree), for example Cassandra. The cost: a read can look in many files.
- For full-text search with ranking, use a [search engine](concepts/database-indexes.md#external-search-engine). It is a second copy, so it can be stale.
- If a task is complete in less than approximately 1 second, keep it synchronous.

## Numbers to know

These are rough limits for one good server. A number near a limit is a sign to examine the problem, not an order to shard. See [Numbers to know](concepts/numbers-to-know.md).

| What | Approximate number |
|---|---|
| Read from memory, and from an SSD | 100 ns, and 100 µs (1,000 times slower) |
| Network in one data center, and between regions | 0.5 to 2 ms, and 50 to 150 ms |
| Cache | 100,000 operations/s |
| Database | 50,000 TPS, and 64 TiB. Examine it at 10,000 writes/s. |
| App server | 100,000 connections. Examine it at 70% CPU. |
| Message queue | 1 million small messages/s for each broker |
| Number of servers | requests/s ÷ maximum of one server ÷ 0.7 |

## Questions to ask the interviewer

- How many users, and how many requests each second?
- What is the read/write ratio?
- Can the data be some seconds old?
- What occurs if we lose some data (for example, one location update)?
- How large are the files?
- Do users need updates immediately?

## Concepts

- [Delivery framework](concepts/delivery-framework.md): Agree on the problem, make a simple design that works, and then make it better.
- [Requirements](concepts/requirements.md): First agree on what the system does and how well it must do it. Then design only that.
- [Capacity estimation](concepts/capacity-estimation.md): Calculate only when the result can change the design.
- [Numbers to know](concepts/numbers-to-know.md): One modern server can do much more than you think. Add a component only when a number is near its limit.
- [Core entities](concepts/core-entities.md): Name the main things of the system first. Then build the API and the database around them.
- [API design](concepts/api-design.md): Write one endpoint for each thing that a user can do. Then design the system behind it.
- [Data modeling](concepts/data-modeling.md): Store each fact one time. Make a copy only when a frequent read is too slow.
- [High-level design](concepts/high-level-design.md): First make a simple design that works. Then make it better in the deep dives.
- [Key technologies](concepts/key-technologies.md): Know one tool in each category. Learn all the categories first, and then learn the details.
- [API gateway](concepts/api-gateway.md): Put one reception desk in front of all your services. It checks each visitor, and sends them to the correct room.
- [Fan-out](concepts/fan-out.md): Do the work when people read, or do it when people write. Select the side that has less work.
- [Replication](concepts/replication.md): Never keep only one copy of important data. The cost is that a copy can be behind the primary.
- [CAP and PACELC](concepts/cap-and-pacelc.md): When copies cannot agree, you must select correct data or a fast answer. You cannot always get both.
- [Caching and caching patterns](concepts/cache.md): Keep a copy of hot data in fast storage. The difficult part is to keep the copy correct.
- [Redis expiration and eviction](concepts/redis-eviction.md): Memory is limited. Decide in advance what to remove when it is full.
- [Idempotency](concepts/idempotency.md): Two runs must give the same result as one run. This is what makes retries safe.
- [Retries](concepts/retries.md): Retry only temporary errors, wait longer after each attempt, and stop at a limit.
- [Circuit breakers](concepts/circuit-breakers.md): When a service fails again and again, stop calling it for a while, and give it time to recover.
- [Threads and workers](concepts/threads-and-workers.md): Work that waits (I/O) needs many threads. Work that computes (CPU) needs approximately one thread for each core.
- [Load balancing](concepts/load-balancing.md): Put one front door in front of many identical servers, and send each request to a server that can handle it.
- [Message queues](concepts/message-queues.md): Put a buffer between the service that makes the work and the service that does the work.
- [Sharding](concepts/sharding.md): Split the data by a key, so each server holds and serves only its part.
- [Database indexes](concepts/database-indexes.md): An index is a map from a value to the place of its row, so the database does not read the whole table. The cost: each index makes writes slower.
- [Search](concepts/search.md): Prepare a list of words in advance. Each word points to the documents that contain it.
- [Streams](concepts/streams.md): Keep the events after you read them, so that others can read them too, or you can read them again.
- [Consistent hashing](concepts/consistent-hashing.md): Put the servers and the keys on a circle. Each key goes to the next server clockwise, so a change moves only the keys near that server.
- [Real-time collaboration](concepts/real-time-collaboration.md): Send small changes, not the full document. Then use a rule that makes all copies end in the same state.
- [HTTP](concepts/http.md): The client asks, and the server answers. Each request carries all the data that the server needs.
- [HTTPS](concepts/https.md): Lock each HTTP message in a box that only the real server can open.
- [REST](concepts/rest.md): Give each thing an address, and use the standard HTTP verbs to act on it.
- [RPC](concepts/rpc.md): Call a function on a different server as if it was in your code, but remember that the network can fail.

## Technologies

- [Temporal](technologies/temporal.md): Write the workflow as usual code, and let the engine remember where it stopped.
- [Kafka](technologies/kafka.md): A durable, ordered log that many readers can read, and read again.
- [RabbitMQ](technologies/rabbitmq.md): A post office for messages: it routes each message to the correct queues and tracks its delivery.
- [gRPC](technologies/grpc.md): Write the interface one time, and get fast, typed clients in each language.
- [Amazon SQS](technologies/sqs.md): A job queue with no servers to operate.
