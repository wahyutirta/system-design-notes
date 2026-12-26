# Glossary

[Home](README.md) · [Cheatsheet](cheatsheet.md)

The meaning of each technical name in these notes. The list is in alphabetical sequence. A linked term has its own note with more detail.

| Term | Meaning |
|---|---|
| ACID | Four properties of a database transaction: atomic, consistent, isolated, durable. |
| [Acknowledgement (ack)](concepts/message-queues.md#acknowledgement) | The consumer tells the broker that it completed the work on a message. Then the broker removes or skips the message. |
| [Activity (Temporal)](technologies/temporal.md) | Code in a Temporal workflow that does the real work, for example an API call. Temporal retries it. |
| [API](concepts/api-design.md) | The contract between a system and its users: the requests that a client can send, and the responses. |
| [API gateway](concepts/api-gateway.md) | One entry point that checks each request, and routes it to the correct service. |
| [API key](concepts/api-design.md#session-or-jwt) | A secret value that identifies a program or a service that calls an API. |
| Async (asynchronous) | The caller does not wait for the result. It gets the result later. |
| [At-least-once delivery](concepts/message-queues.md#delivery-guarantees) | A queue delivers each message one time or more. Duplicates can occur. |
| [At-most-once delivery](concepts/message-queues.md#delivery-guarantees) | A message arrives one time or not at all. It can be lost, but it never arrives two times. |
| [Audit trail](concepts/streams.md#event-sourcing) | A full history of what occurred, and when. |
| [Authentication](concepts/requirements.md#security-and-compliance) | The system checks who the user is, for example with a login. |
| [Authorization](concepts/requirements.md#security-and-compliance) | The system checks what the user can do. |
| Availability | Each request gets a response that is not an error. |
| [B-tree index](concepts/database-indexes.md#b-tree-index) | A sorted tree of pages that finds a row in O(log n) time. It also serves ranges and sorting. |
| [Backpressure](concepts/message-queues.md#backpressure-producers-faster-than-consumers) | A system slows down or rejects new work when it is full, so that it does not overload. |
| Batching | The system collects many operations and sends them as one operation. |
| [Bitmap index](concepts/database-indexes.md#other-index-types) | An index with one list of bits for each value. It is good for analytics on columns with few different values. |
| Blob | A large binary object, for example a video or an image. |
| [Block range index (BRIN)](concepts/database-indexes.md#other-index-types) | An index that stores the minimum and maximum of each group of pages. It is good for very large tables in time order. |
| [Bloom filter](concepts/database-indexes.md#lsm-tree) | A small structure in memory that tells that a key is definitely not in a file, or that it is probably there. |
| Broker | The server that holds message queues or topics. |
| [Bulkhead](concepts/threads-and-workers.md#concurrency-problems) | A separate pool of threads or connections for each downstream service, so that one slow service cannot use all resources. |
| Cache | Fast storage, usually in memory, that holds a copy of data that users read frequently. |
| [Cache churn (thrashing)](concepts/numbers-to-know.md#cache) | The cache is too small, so it removes items that users need again soon. The hit ratio falls. |
| [Cache hit](concepts/cache.md#what-it-is) | The data is in the cache, so the app does not read the slow source. |
| [Cache miss](concepts/cache.md#what-it-is) | The data is not in the cache. The app reads the slow source, and usually puts a copy in the cache. |
| [Cache stampede](concepts/cache.md#cache-stampede) | A hot key expires, and many requests go to the database at the same time. |
| [Cache warming](concepts/cache.md#cache-stampede) | Load or refresh hot keys before users request them, so that they do not expire at a busy time. |
| [Cache-aside](concepts/cache.md) | The app reads the cache first. If the data is not there, the app reads the database and fills the cache. |
| [CAP theorem](concepts/cap-and-pacelc.md) | During a network partition, a distributed system must select consistency or availability. |
| [Capacity estimation](concepts/capacity-estimation.md) | Quick, approximate math about the load and the size of the data, to make a design decision. |
| [Cardinality](concepts/sharding.md#choose-a-shard-key) | The number of distinct values in a column. A good shard key has a high cardinality. |
| [Cascading failure](concepts/circuit-breakers.md#why) | A failure in one service makes its callers fail too, and the failure spreads up the call chain. |
| [Causal consistency](concepts/cap-and-pacelc.md#consistency-levels) | Related events have the correct order for all users. Example: a reply never shows before its post. |
| CDN (content delivery network) | Servers in many locations that serve static content from a location near the user. |
| [Certificate (TLS)](concepts/https.md#what-it-is) | A file that holds a domain name and a public key, signed by a certificate authority. The server shows it to prove its identity. |
| [Change data capture (CDC)](concepts/cache.md#the-dual-write-problem) | Read the change log of a database to react to each committed change, for example to delete cache keys. |
| [Choreography](patterns/07-multi-step-processes.md#option-3-event-sourcing) | Services react to the events of other services, with no central controller. |
| [Circuit breaker](concepts/circuit-breakers.md) | A component that stops all requests to a service that fails again and again, and tests it again after a wait time. |
| [Clustered index](concepts/database-indexes.md#heap-or-clustered-storage) | An index that keeps the table itself in the order of the key. Each table can have only one. |
| [Column-family database](concepts/data-modeling.md#the-4-nosql-types) | A NoSQL database that stores rows in partitions, for very many writes. Also called wide-column. Example: Cassandra. |
| [Compaction (LSM tree)](concepts/database-indexes.md#lsm-tree) | Background work that merges sorted files into larger files, and removes the old versions. |
| Compensation | A step that undoes a previous step in a saga. |
| [Competing consumers](concepts/message-queues.md#multiple-consumers) | Many consumers read from one queue, and each message goes to one of them. |
| [Compliance](concepts/requirements.md#security-and-compliance) | The system obeys the laws and standards that apply to its data, for example GDPR. |
| [Composite index](concepts/database-indexes.md#composite-index) | One index on several columns. It works only for its leftmost columns. |
| [Compound shard key](concepts/sharding.md#choose-a-shard-key) | A shard key made from two or more columns, for example `user_id` and `month`. |
| [Connection draining](concepts/load-balancing.md#health-checks) | Stop new requests to a server, let the current requests complete, and then stop the server. |
| Consistency (CAP) | Each read gets the most recent write, or an error. Also called linearizability. |
| [Consistent hashing](concepts/consistent-hashing.md) | A hash method that moves only a small part of the data when you add or remove a shard. |
| Consumer | A process that reads messages from a queue or a topic and processes them. |
| [Consumer group (Kafka)](technologies/kafka.md#how-consumers-read) | A set of consumers that share the partitions of a topic. Each partition goes to one consumer in the group. |
| [Consumer lag](concepts/message-queues.md#backpressure-producers-faster-than-consumers) | The number of messages that are in the queue but not processed yet. Also called queue depth. |
| Contention | Many users try to change the same data at the same time. |
| Context switch | The CPU stops one thread and starts a different thread. Too many context switches make a system slow. |
| [Convergence](concepts/real-time-collaboration.md#solution-2-crdt-conflict-free-replicated-data-type) | All copies of the data become the same after they receive the same changes. |
| [Core entity](concepts/core-entities.md) | A main thing in the system, for example User or Tweet. The API exchanges it, and the database stores it. |
| [Coroutine](concepts/threads-and-workers.md#process-thread-and-coroutine) | A very light task that the language runtime schedules, not the operating system. Examples: goroutine, async task. |
| [Covering index](concepts/database-indexes.md#other-rules) | An index that holds all the columns that a query reads, so the query does not read the table. |
| [CPU-bound](concepts/threads-and-workers.md#cpu-bound-and-io-bound-work) | Work that uses the CPU most of the time, for example video transcoding. |
| [CRDT (conflict-free replicated data type)](concepts/real-time-collaboration.md#solution-2-crdt-conflict-free-replicated-data-type) | A data structure where each copy can apply changes in any order, and all copies still become the same. |
| [Cross-shard operation](concepts/sharding.md#cross-shard-operations) | A query or a transaction that needs data from more than one shard. |
| [Cursor pagination](concepts/rest.md#pagination) | The client asks for the items after the last item that it got (`?after=981`). Each page is fast, and new items do not move it. |
| [Data modeling](concepts/data-modeling.md) | The decision how the database stores the entities: tables, fields and keys. |
| [DAU (daily active users)](concepts/capacity-estimation.md) | The number of different users who use the system in one day. |
| [Dead letter exchange (RabbitMQ)](technologies/rabbitmq.md#poison-messages-and-dead-lettering) | An exchange that gets messages that failed, expired or were rejected. |
| [Dead-letter queue (DLQ)](concepts/message-queues.md#dead-letter-queue-dlq) | A queue that holds messages that failed too many times. |
| [Deadline](concepts/retries.md#timeouts) | The total time that a caller waits for a request and all its retries. |
| [Deadline (gRPC)](technologies/grpc.md#important-settings-and-default-values) | The time that a client waits for an RPC call. After it, the call fails with `DEADLINE_EXCEEDED`. |
| [Deadlock](concepts/threads-and-workers.md#concurrency-problems) | Two threads wait for locks that the other thread holds. Neither thread can continue. |
| [Decoupling](concepts/message-queues.md#what-it-is) | Two services communicate without a direct dependency, so they can scale and fail separately. |
| [Deep dive](concepts/high-level-design.md#deep-dives) | The last step of the interview: make the simple design better, until it meets the non-functional requirements. |
| [Delivery framework](concepts/delivery-framework.md) | The sequence of steps in a system design interview, from the requirements to the deep dives. |
| [Denormalize](concepts/data-modeling.md#denormalization) | Store a copy of data in more than one place, so that reads need no joins. |
| [Deterministic](technologies/temporal.md#determinism) | The code gives the same result and the same commands each time for the same input. |
| [Differential synchronization](concepts/real-time-collaboration.md#solution-3-differential-synchronization) | A loop of diff and patch between a client and a server, with a shadow copy on each side. |
| [Directory-based sharding](concepts/sharding.md#directory-based-sharding) | A lookup table stores the shard for each key. Each request asks the table first. |
| [Distributed cache](concepts/cache.md#where-caches-are) | A cache on separate servers that all app servers share, for example Redis or Memcached. |
| Distributed lock | A lock that many servers share, for example a Redis key with a TTL. |
| [Document database](concepts/data-modeling.md#the-4-nosql-types) | A NoSQL database that stores JSON documents with a flexible structure. Example: MongoDB. |
| [Dual-write problem](concepts/cache.md#the-dual-write-problem) | An app writes the same data to two systems without one transaction. If one write fails, the copies are different. |
| [Durability](concepts/requirements.md#durability) | Saved data survives a crash or a disk failure. |
| [Durable execution](patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended) | A process continues from its last completed step after a crash, because each step is recorded. |
| [Edit distance](concepts/search.md#how-it-finds-words) | The number of letters that you must change, add or remove to make one word into a different word. |
| [Erasure coding](patterns/04-large-blobs.md#why-object-storage) | Divide an object into pieces and add extra pieces. If some pieces are lost, the storage builds the object again. |
| [Event history](technologies/temporal.md) | The record of all events of one Temporal workflow execution. |
| [Event loop](concepts/threads-and-workers.md#process-thread-and-coroutine) | One thread that runs many coroutines. When one coroutine waits for I/O, the loop runs a different one. |
| [Event sourcing](concepts/streams.md#event-sourcing) | Store each change as an event in a log that only grows. The log is the source of truth, and you can build the current state again from it. |
| [Eventual consistency](concepts/cap-and-pacelc.md#consistency-levels) | All nodes show the same data after some time, if no new writes occur. |
| [Eviction](concepts/cache.md#eviction-policies) | The cache removes keys because its memory is full. |
| [Exactly-once processing](concepts/message-queues.md#delivery-guarantees) | Each message has its effect one time only. In practice: at-least-once delivery and an idempotent consumer. |
| [Exchange (RabbitMQ)](technologies/rabbitmq.md#main-parts) | A component that gets messages from producers and routes them to queues. |
| Expiration | The cache removes a key because its TTL is complete. |
| [Exponential backoff](concepts/retries.md#how-long-to-wait-between-retries) | Each wait before a retry is longer than the previous wait, for example 1 s, 2 s, 4 s. |
| [Expression index](concepts/database-indexes.md#other-index-types) | An index on the result of a function, for example `lower(email)`. |
| [Failover](concepts/replication.md#failover) | A replica becomes the new primary when the primary fails. |
| [Fallback](concepts/circuit-breakers.md#fallbacks) | What the caller does when a call fails or the circuit breaker is open, for example it shows cached data. |
| [Fan-out](concepts/fan-out.md) | One action or job causes many smaller operations or jobs. |
| [Fan-out on read](concepts/fan-out.md#fan-out-on-read) | The system builds a feed when the user opens it. |
| [Fan-out on write](concepts/fan-out.md#fan-out-on-write) | When a user posts, the system adds the ID of the post to the feed list of each follower. |
| [Fault tolerance](concepts/requirements.md#fault-tolerance) | The system continues to operate when one of its parts fails. |
| [Fencing token](patterns/03-contention.md#distributed-lock) | A number from a counter that only increases, given with each new lock or each new leader. The storage rejects writes with an older number. |
| [FIFO (first in, first out)](concepts/capacity-estimation.md#the-order-selects-the-data-structure) | The oldest item comes out first. A queue uses this order. In a cache, it is an [eviction policy](concepts/cache.md#eviction-policies) that removes the oldest item, used or not. |
| [Full table scan](concepts/database-indexes.md#what-it-is) | The database reads every page of a table to find the matching rows. |
| [Functional requirement](concepts/requirements.md) | What a user can do with the system. |
| [Fuzzy search](concepts/search.md#how-it-finds-words) | A search that accepts typos. It finds words with a small edit distance. |
| [Geohash](patterns/08-proximity-search.md#geospatial-index-types) | A string that encodes a latitude and a longitude. Near points usually have the same prefix. |
| [Graceful degradation](concepts/cache.md#cache-failure) | When a part fails, the system still works with less: it shows old data, or hides a part of the page. |
| [Graph database](concepts/data-modeling.md#the-4-nosql-types) | A database that stores nodes and the relations between them. Example: Neo4j. |
| [GraphQL](concepts/rpc.md#rpc-or-rest) | An API style where the client sends one query that names the exact fields it needs. |
| [gRPC](technologies/grpc.md) | An RPC framework that sends Protocol Buffers on HTTP/2, and generates typed clients in many languages. |
| [Hash index](concepts/database-indexes.md#hash-index) | An index that maps hash(key) to the row. Equality only: no ranges and no sorting. |
| [Hash ring](concepts/consistent-hashing.md#how-it-works) | All hash values arranged in a circle. Consistent hashing puts servers and keys on it. |
| [Hash slot](concepts/consistent-hashing.md#other-methods-with-the-same-goal) | One of a fixed number of slots, for example `hash(key) mod 16384`. A table maps each slot to a server. |
| [Hash-based sharding](concepts/sharding.md#hash-based-sharding) | A hash of the shard key selects the shard, for example `hash(key) mod N`. |
| [Head-of-line blocking](concepts/message-queues.md#dead-letter-queue-dlq) | One message that cannot be processed stops all the messages behind it. |
| [Headroom](concepts/numbers-to-know.md#example-how-many-servers) | Another name for spare capacity. |
| [Health check](concepts/load-balancing.md#health-checks) | A test that a load balancer uses to find servers that cannot serve requests. |
| [Heap (table storage)](concepts/database-indexes.md#heap-or-clustered-storage) | Table storage where the rows have no order. Each index points to the place of the row. |
| Heartbeat | A message that a long activity or job sends regularly to show that it continues to operate. |
| [High availability](concepts/requirements.md#consistency-or-availability) | The system operates almost all the time, for example 99.9% of the time. |
| [High-level design](concepts/high-level-design.md) | A simple drawing of the components and the data flow that makes each API endpoint work. |
| [Hit ratio](concepts/cache.md#what-it-is) | The number of cache hits divided by all reads. A higher hit ratio means fewer requests to the source. |
| [Horizontal partitioning](concepts/sharding.md#partitioning-or-sharding) | Split the rows of a table into parts, inside one database server. |
| Horizontal scaling | Add more servers, not a larger server. |
| [Hot key](concepts/cache.md#hot-keys) | One key that gets many more requests than other keys. |
| [Hot partition](concepts/message-queues.md#partitions-and-ordering) | One topic partition that gets much more traffic than the others, usually because of one popular key. |
| [Hot shard](concepts/sharding.md#hot-spots) | One shard that gets much more traffic than the others, usually because of a hot key or an increasing key. |
| [HTTP](concepts/http.md) | The protocol of the web. The client sends a request, and the server sends one response. |
| [HTTP method](concepts/http.md#methods) | The action of an HTTP request: `GET`, `POST`, `PUT`, `PATCH` or `DELETE`. |
| [HTTP status code](concepts/http.md#status-codes) | A 3-digit number in each HTTP response. The first digit gives the class: 2xx success, 4xx client error, 5xx server error. |
| [HTTP/2](concepts/http.md#http-versions) | An HTTP version that sends many requests at the same time on one connection (multiplexing). |
| [HTTP/3](concepts/http.md#http-versions) | An HTTP version that runs on QUIC (on UDP), not on TCP. |
| [HTTPS](concepts/https.md) | HTTP inside an encrypted TLS connection. |
| [I/O-bound](concepts/threads-and-workers.md#cpu-bound-and-io-bound-work) | Work that waits for the network or the disk most of the time, for example API calls. |
| [Idempotent](concepts/idempotency.md) | Two or more runs of an operation give the same result as one run. |
| [In-sync replicas (Kafka)](technologies/kafka.md#producer-durability) | The replicas of a partition that have all the latest messages. |
| [Index](concepts/database-indexes.md) | A separate data structure that tells the database where the rows with a given value are. |
| [Inverted index](concepts/database-indexes.md#inverted-index) | An index that maps each word to the documents that contain it. Used for full-text search. |
| [Jitter](concepts/retries.md#how-long-to-wait-between-retries) | A random part that you add to each retry wait, so that many clients do not retry at the same time. |
| [Join](concepts/data-modeling.md#normalization) | A query that combines rows from two or more tables. |
| [JWT (JSON Web Token)](concepts/api-design.md#session-or-jwt) | A signed token with the user ID and an expiry time. The server checks the signature, and does not need a lookup. |
| [Keep-alive](concepts/http.md#http-versions) | The connection stays open after a response, so the next request does not need a new handshake. |
| [Key salting](concepts/sharding.md#hot-spots) | Add a suffix to a hot key, so that its data spreads across many shards. Also called a key suffix. |
| [Key-value database](concepts/data-modeling.md#the-4-nosql-types) | A NoSQL database that stores one value for each key. Examples: DynamoDB, Redis. |
| [L4 load balancer](concepts/load-balancing.md#l4-and-l7-load-balancers) | A load balancer that routes by IP address and port. It does not read the request content. |
| [L7 load balancer](concepts/load-balancing.md#l4-and-l7-load-balancers) | A load balancer that reads the HTTP request, and can route by path, header or cookie. |
| [Last write wins (LWW)](concepts/real-time-collaboration.md#last-write-wins) | When two writes conflict, the system keeps the last one and drops the other. |
| Latency | The time between a request and its response. |
| [Leader lease](concepts/replication.md#prevent-split-brain) | The primary holds a lease for a short time and renews it again and again. If it cannot renew it, it stops accepting writes. |
| [Least connections](concepts/load-balancing.md#balancing-algorithms) | A balancing algorithm that sends the new request to the server with the fewest active connections. |
| [LFU (least frequently used)](concepts/cache.md#eviction-policies) | An eviction method that removes the key with the fewest requests. |
| [LIFO (last in, first out)](concepts/capacity-estimation.md#the-order-selects-the-data-structure) | The newest item comes out first. A stack uses this order. |
| [Load balancer](concepts/load-balancing.md) | A component that divides incoming requests across many identical servers, and sends traffic only to healthy servers. |
| [Load shedding](patterns/02-scale-writes.md#step-3-use-load-shedding) | The system drops the least important requests when it is overloaded. |
| [Local cache](concepts/cache.md#where-caches-are) | A cache in the memory of each app process. Each server has its own copy. |
| [Lock granularity](patterns/03-contention.md#distributed-lock) | How much one lock protects: one item, or a group of items. |
| [Long polling](patterns/06-real-time-updates.md#long-polling) | The server holds a request open until new data comes or a timeout occurs. |
| [LRM (least recently modified)](concepts/redis-eviction.md) | An eviction method that removes the key that users wrote longest ago. |
| [LRU (least recently used)](concepts/cache.md#eviction-policies) | An eviction method that removes the key that users read or wrote longest ago. |
| [LSM tree (log-structured merge tree)](concepts/database-indexes.md#lsm-tree) | A storage structure that writes to memory and a log first, and later writes sorted files to disk. Fast writes. |
| [Message group (SQS FIFO)](technologies/sqs.md#standard-and-fifo-queues) | Messages with the same MessageGroupId. SQS keeps them in sequence. |
| [Message queue](concepts/message-queues.md) | A component that holds messages between producers and consumers. |
| [Min-heap](concepts/capacity-estimation.md#the-order-selects-the-data-structure) | A data structure that always gives the smallest item first. Use it to keep the top N items. |
| [Monotonic reads](concepts/replication.md#problems-from-replication-lag) | A user never sees older data after newer data. |
| [mTLS (mutual TLS)](concepts/https.md#where-tls-ends) | TLS where the client also shows a certificate. Services use it to know which service calls them. |
| [Multi-tenant](concepts/sharding.md#range-based-sharding) | Many customers (tenants), for example companies, use the same system. Each one sees only its own data. |
| [Multipart upload](patterns/04-large-blobs.md#large-files-multipart-upload) | The client divides a large file into parts and uploads the parts in parallel. |
| [Multiplexing (HTTP/2)](concepts/http.md#http-versions) | Many requests and responses share one connection at the same time. |
| Network partition | A network failure that stops some nodes from communicating with other nodes. |
| [Non-functional requirement](concepts/requirements.md) | How well the system does its work, for example its speed or scale. |
| [Non-retryable error](concepts/retries.md#which-errors-to-retry) | An error that a retry cannot fix, for example a validation error. The system fails immediately. |
| [Normalize](concepts/data-modeling.md#normalization) | Store each fact one time. Other tables point to it with an ID. |
| [NoSQL](concepts/data-modeling.md#relational-or-nosql) | A group of databases that do not use the relational model, for example DynamoDB and Cassandra. |
| [Offset (Kafka)](technologies/kafka.md#how-consumers-read) | The position of a message in a partition. A consumer commits its offset as the ack. |
| [Offset pagination](concepts/rest.md#pagination) | The client asks for the items after N skipped items (`?offset=40`). Deep pages are slow. |
| [Operational transformation (OT)](concepts/real-time-collaboration.md#solution-1-operational-transformation-ot) | A central server orders concurrent operations and adjusts their positions, so that all copies become the same. |
| [Optimistic concurrency](patterns/03-contention.md#solution-in-one-database) | The system writes only if the row version did not change since the read. |
| [Origin](patterns/01-scale-reads.md#step-5-add-a-cdn) | The server that holds the original files. A CDN gets a file from the origin on a miss. |
| [OSI model](concepts/load-balancing.md#what-l4-and-l7-mean) | A model that describes network communication in 7 layers. L4 is the transport layer and L7 is the application layer. |
| [Over-fetching](concepts/api-design.md#select-a-protocol) | A response has more data than the client needs. |
| [p99 (99th percentile)](concepts/requirements.md#write-a-requirement-that-you-can-measure) | The limit that 99% of requests are faster than. It shows slow requests that an average hides. |
| [PACELC](concepts/cap-and-pacelc.md#pacelc-a-better-model-for-replication-lag) | An extension of CAP. When the network is good, a system must select latency or consistency. |
| [Page](concepts/database-indexes.md#what-it-is) | A fixed-size block of a database file, for example 8 KB. The database reads and writes whole pages. |
| [Page split](concepts/database-indexes.md#the-cost-slower-writes) | A B-tree divides a full page into 2 pages when a new entry does not fit. This adds writes. |
| [Partial index](concepts/database-indexes.md#other-index-types) | An index on only some rows, for example only the orders with the status "pending". |
| [Partition key](concepts/message-queues.md#partitions-and-ordering) | The value that selects the topic partition for a message. Messages with the same key stay in sequence. |
| [Partition key (database)](concepts/data-modeling.md#nosql-know-your-queries-first) | The part of a NoSQL key that selects where an item is stored. It does the same job as a shard key. |
| [Patching (Temporal)](technologies/temporal.md#old-rule-or-new-rule) | A code branch that lets running workflows keep the old code path while new workflows take the new code path. |
| [Pessimistic lock](patterns/03-contention.md#solution-in-one-database) | A lock that blocks other transactions until the first transaction is complete. Example: a row lock. |
| [Poison message](concepts/message-queues.md#dead-letter-queue-dlq) | A message that always fails, for example because of a bad format. |
| Poller | A connection that asks a queue for new tasks. In Temporal, pollers use long polling. |
| [Polling](patterns/06-real-time-updates.md#polling) | The client sends a request at a fixed interval to get new data. |
| [Power of two choices](concepts/load-balancing.md#balancing-algorithms) | A balancing algorithm that selects 2 servers at random and uses the one with fewer active requests. |
| [Prefetch (RabbitMQ)](technologies/rabbitmq.md#prefetch-backpressure) | The maximum number of unacked messages that a consumer can hold. |
| [Presence](concepts/real-time-collaboration.md#in-an-interview-design-google-docs) | Live information about other users, for example their cursors. Usually not stored. |
| [Presigned URL](patterns/04-large-blobs.md) | A URL that gives permission for one type of operation on one object in object storage, until it expires. Anyone who has it can use it. |
| Primary | The database node that accepts writes. |
| [Probabilistic early expiration](concepts/cache.md#cache-stampede) | A few random requests refresh a key before its TTL ends, so that not all requests get a miss at the same time. |
| [Process](concepts/threads-and-workers.md#process-thread-and-coroutine) | A running program with its own memory. |
| Producer | A process that sends messages to a queue or a topic. |
| [Protocol Buffers (protobuf)](technologies/grpc.md) | A binary message format with a schema. gRPC uses it by default. Each field has a number that must never change. |
| [Pub/sub (publish/subscribe)](concepts/message-queues.md#multiple-consumers) | Senders publish messages to a channel. All subscribers of that channel get the messages. |
| [QPS (queries per second)](concepts/capacity-estimation.md) | The number of requests that a system gets each second. Also called RPS (requests per second). |
| [Quadtree](patterns/08-proximity-search.md#quadtree) | A tree that divides a map into 4 cells, and divides a cell again when it has more than k points. |
| Queue | A buffer that holds messages until a worker processes them. |
| [Queue-based serialization](patterns/03-contention.md#queue-based-serialization) | Put all requests for one item in one queue, and process them one at a time. |
| [QUIC](concepts/http.md#http-versions) | A transport protocol on UDP. HTTP/3 uses it. |
| [Quorum](concepts/replication.md#leaderless) | The number of nodes that must answer before a read or a write is successful, usually a majority. |
| [Quorum queue (RabbitMQ)](technologies/rabbitmq.md#queue-types) | A replicated, durable queue type that uses the Raft consensus algorithm. |
| [R-tree](patterns/08-proximity-search.md#r-tree) | A tree that puts near objects into bounding rectangles. |
| [Race condition](concepts/threads-and-workers.md#concurrency-problems) | Two threads change the same data at the same time, and the result depends on which thread is first. |
| [Range-based sharding](concepts/sharding.md#range-based-sharding) | Each shard holds a continuous range of shard keys. |
| [Rate limiting](concepts/api-design.md#rate-limiting) | A limit on the requests of each user or IP address in a period of time. Above the limit, the server returns `429`. |
| [RBAC (role-based access control)](concepts/requirements.md#security-and-compliance) | A user gets permissions from a role, for example "admin". |
| [Read replica](concepts/replication.md) | A copy of the database that serves reads. |
| [Read-through](concepts/cache.md#patterns) | The app reads only from the cache. If the key is not there, the cache loads it from the database. |
| [Read-your-writes](concepts/replication.md#problems-from-replication-lag) | A user always sees their own changes immediately. |
| [Rebalancing](concepts/sharding.md#add-shards-rebalancing) | Moving data between shards, for example after you add a shard. |
| [Redlock](patterns/03-contention.md#distributed-lock) | A lock algorithm that uses many Redis servers. Experts do not agree about its safety. |
| [Redrive](concepts/message-queues.md#dead-letter-queue-dlq) | Move messages from a dead-letter queue back to the main queue after a fix. |
| [Redundancy](concepts/requirements.md#fault-tolerance) | An extra copy of a component that does the work when the first one fails. |
| [Refresh token](concepts/api-design.md#session-or-jwt) | A token with a long life that the client uses to get a new JWT. The server can cancel it. |
| [Refresh-ahead](concepts/cache.md#patterns) | The cache refreshes hot keys before their TTL expires. |
| [Regional deployment](patterns/01-scale-reads.md#users-far-from-your-servers) | Servers and data in many regions, so that each user is near one of them. |
| [Relational database (SQL)](concepts/data-modeling.md#relational-or-nosql) | A database with tables, relations, joins and transactions, for example PostgreSQL. |
| [Rendezvous hashing](concepts/consistent-hashing.md#other-methods-with-the-same-goal) | Each server gets a score for each key. The server with the highest score owns the key. |
| [Replay](technologies/temporal.md#determinism) | Temporal runs the workflow code again from the event history to get back to the latest state. |
| [Replication lag](concepts/replication.md) | The time between a write on the primary and the same write on a replica. |
| [Request coalescing](concepts/cache.md#cache-stampede) | Only one request loads a missing key from the database. The other requests wait for that result. |
| [Reservation with a TTL](patterns/03-contention.md#reservation-with-a-ttl) | Hold an item for a short time while the user completes the purchase. The hold expires if the user does not complete it. |
| [Resource (REST)](concepts/rest.md) | A thing with its own URL, for example `/orders/981`. |
| [REST](concepts/rest.md) | An API style on HTTP: each resource has a URL, and the HTTP method tells the action. |
| [Retention](concepts/message-queues.md#durability-replication-and-retention) | The time that a broker keeps messages. |
| [Retry amplification](concepts/retries.md#retry-storm) | Each layer of a call chain retries, so one request becomes many calls at the bottom layer. |
| [Retry budget](concepts/retries.md#retry-storm) | A limit on retries as a part of all requests, for example 10%. Above it, the caller fails fast. |
| [Retry policy](technologies/temporal.md#retries) | The rules for retries: the wait time, the backoff, the maximum attempts and the errors not to retry. |
| [Retry storm](concepts/retries.md#retry-storm) | Many clients retry at the same time, and the extra load stops a slow service from recovering. |
| [Round robin](concepts/load-balancing.md#balancing-algorithms) | A balancing algorithm that sends each new request to the next server in a fixed sequence. |
| [Round trip (RTT)](patterns/01-scale-reads.md#users-far-from-your-servers) | The time for a message to go to the server and for the answer to come back. |
| [RPC (remote procedure call)](concepts/rpc.md) | Call a function on a different server as if it was local. |
| [Saga](patterns/03-contention.md#saga) | A sequence of local transactions. Compensation steps undo the previous steps if a step fails. |
| [Scatter-gather](concepts/sharding.md#cross-shard-operations) | The system sends a query to all shards and merges the results. |
| [Search engine](concepts/search.md) | A separate system for full-text search with ranking, for example Elasticsearch. It holds a second copy of the data. |
| [Session](concepts/api-design.md#session-or-jwt) | Data about a login that the server stores. The client sends only the session ID. |
| [Shard](concepts/sharding.md) | A part of the data that one server holds. |
| [Shard key](concepts/sharding.md#choose-a-shard-key) | The column that decides which shard holds a row. |
| [Shard splitting](concepts/sharding.md#hot-spots) | Split one hot or large shard into two shards. Some databases do this automatically. |
| [Sharding](concepts/sharding.md) | Splitting one database into many smaller databases (shards), each on its own server. |
| [Share group (Kafka)](technologies/kafka.md#share-groups-queues-for-kafka) | A group type where many consumers can read from the same partition. It does not keep order. |
| [Single flight](concepts/cache.md#cache-stampede) | Another name for request coalescing. |
| [Single point of failure](concepts/load-balancing.md#the-load-balancer-must-not-be-a-single-point-of-failure) | One component that stops the full system when it fails. |
| [SLA (service level agreement)](concepts/numbers-to-know.md#app-server) | The level of service that you promise, for example a maximum response time. |
| [Slot](technologies/temporal.md#workers-and-threads) | The capacity of a worker to run one task at a time. |
| [Sort key](concepts/data-modeling.md#nosql-know-your-queries-first) | The part of a NoSQL key that sorts the items with the same partition key. |
| [Spare capacity](concepts/numbers-to-know.md#example-how-many-servers) | The part of a server that you do not use in normal operation, so that it can absorb a peak. |
| [Split brain](concepts/replication.md#prevent-split-brain) | Two nodes think that they are the primary, and both accept writes. |
| [SSE (server-sent events)](patterns/06-real-time-updates.md#sse-server-sent-events) | The server sends events to the client on one HTTP connection, in one direction. |
| [Stack](concepts/capacity-estimation.md#the-order-selects-the-data-structure) | A data structure that gives the newest item first (LIFO). Example: "undo" in an editor. |
| Stale data | Data that is older than the latest write. |
| [Stateless server](concepts/load-balancing.md#sticky-sessions) | A server that keeps no user data in its memory between requests, so any server can serve any request. |
| [Stemming](concepts/search.md#how-it-finds-words) | Change a word to its base form, for example "running" to "run". |
| [Sticky execution](technologies/temporal.md#sticky-execution-and-the-workflow-cache) | Temporal sends the next tasks of a workflow to the same worker, which has the workflow state in its cache. |
| [Sticky session](concepts/load-balancing.md#sticky-sessions) | The load balancer sends all requests from one user to the same server. Also called session affinity. |
| [Stream](concepts/streams.md) | A log of events that only grows. Many consumers can read the events, and read them again. |
| [Stub (RPC)](concepts/rpc.md#what-it-is) | Generated code that turns a function call into a network message, and back. |
| Synchronous | The caller waits for the result. |
| [Task queue](technologies/temporal.md#task-queues) | A queue in the Temporal Service. Workers poll it for workflow tasks and activity tasks. |
| [TCP](concepts/load-balancing.md#what-l4-and-l7-mean) | A transport protocol that is reliable and keeps the order of the data. |
| [Thread](concepts/threads-and-workers.md#process-thread-and-coroutine) | A unit of execution inside a process. Threads of one process share its memory. |
| [Thread pool](concepts/threads-and-workers.md#thread-pool) | A fixed set of threads that a program uses again and again for many jobs. |
| Throughput | The number of operations that a system does each second. |
| [Thundering herd](concepts/cache.md#cache-stampede) | Another name for a cache stampede. |
| [TLS (Transport Layer Security)](concepts/https.md) | The protocol that encrypts a connection and proves the server identity. HTTPS uses it. |
| [TLS passthrough](concepts/https.md#where-tls-ends) | A load balancer sends the encrypted traffic to the server without decrypting it. |
| [TLS termination](concepts/https.md#where-tls-ends) | A load balancer decrypts the TLS traffic, so that it can read the requests. |
| [Tokenization](concepts/search.md#how-it-finds-words) | Split a text into words (tokens). |
| [Tombstone](concepts/real-time-collaboration.md#solution-2-crdt-conflict-free-replicated-data-type) | A marker that shows that an item is deleted. The item stays in the structure, because other copies can still refer to it. |
| Topic | A named stream of messages that producers write to and consumers read from. |
| [Topic partition](concepts/message-queues.md#partitions-and-ordering) | A part of a topic. Each partition is an ordered log. Not the same as a shard or a network partition. |
| [TPS (transactions per second)](concepts/numbers-to-know.md#what-one-component-can-do) | The number of database transactions that are complete each second. One transaction can hold many reads and writes. |
| [Trigram](concepts/database-indexes.md#trigram-index) | A piece of 3 characters of a text. A trigram index finds any part of a text, and similar spellings. |
| TTL (time to live) | The time after which a key or a lock expires. |
| [Two-phase commit (2PC)](patterns/03-contention.md#two-phase-commit-2pc) | A protocol where a coordinator makes all participants commit, or makes all participants abort. |
| [UDP](concepts/load-balancing.md#what-l4-and-l7-mean) | A transport protocol with less delay than TCP, but data can be lost. |
| [Under-fetching](concepts/api-design.md#select-a-protocol) | A response has too little data, so the client must send more requests. |
| [Unique index](concepts/database-indexes.md#other-index-types) | An index that prevents duplicate values. |
| [Vector index](concepts/database-indexes.md#other-index-types) | An index that finds the most similar items. The result is approximate. |
| [Versioned key](concepts/cache.md#stale-data-cache-consistency) | A cache key that includes a version number. A write increases the version, so nobody reads the old key again. |
| [Versioned URL](patterns/01-scale-reads.md#step-5-add-a-cdn) | A file URL that includes a version or a hash, for example `app.3f9a1c.js`. A new version gets a new URL. |
| [Vertical partitioning](concepts/sharding.md#partitioning-or-sharding) | Split the columns of a table, or different types of data, into separate tables or databases. Not the same as vertical scaling. |
| Vertical scaling | Use a larger server, not more servers. |
| [Virtual node](concepts/consistent-hashing.md#virtual-nodes) | One of many positions of a server on a consistent hashing ring. It spreads the keys more equally. |
| [Visibility timeout (SQS)](technologies/sqs.md#visibility-timeout-the-ack) | The time that SQS hides a received message from other consumers. |
| [WebSocket](patterns/06-real-time-updates.md#websocket) | A persistent, two-way connection between a client and a server. |
| [Windowing](concepts/streams.md#windowing) | Group the events of a stream by time, and calculate one result for each group. |
| [Worker](concepts/threads-and-workers.md) | A process that takes jobs or tasks from a queue and runs them. |
| [Worker Versioning (Temporal)](technologies/temporal.md#old-rule-or-new-rule) | Each workflow stays on the worker version that started it. Old workers run old code, and new workers run new code. |
| [Workflow (Temporal)](technologies/temporal.md) | Code that decides the sequence of steps in a Temporal process. It must be deterministic. |
| [Workflow engine](patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended) | A system that records the state of each step, and continues a process after a crash. Examples: Temporal, AWS Step Functions. |
| [Write-around](concepts/cache.md#patterns) | The app writes only to the database. The cache gets the data on the next read. |
| [Write-behind](concepts/cache.md) | The app writes to the cache. The cache writes to the database later. |
| [Write-through](concepts/cache.md) | The app writes to the cache. The cache writes to the database in the same operation. |
