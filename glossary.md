# Glossary

[Home](README.md) · [Cheatsheet](cheatsheet.md)

The meaning of each technical name in these notes. The list is in alphabetical sequence.

| Term | Meaning |
|---|---|
| ACID | Four properties of a database transaction: atomic, consistent, isolated, durable. |
| Async (asynchronous) | The caller does not wait for the result. It gets the result later. |
| At-least-once delivery | A queue delivers each message one time or more. Duplicates can occur. |
| Availability | Each request gets a response that is not an error. |
| B-tree index | A sorted tree structure that finds a row in O(log n) time. |
| Batching | The system collects many operations and sends them as one operation. |
| Blob | A large binary object, for example a video or an image. |
| Cache | Fast storage, usually in memory, that holds a copy of data that users read frequently. |
| Cache-aside | The app reads the cache first. If the data is not there, the app reads the database and fills the cache. |
| Cache stampede | A hot key expires, and many requests go to the database at the same time. |
| CAP theorem | During a network partition, a distributed system must select consistency or availability. |
| CDN (content delivery network) | Servers in many locations that serve static content from a location near the user. |
| Compensation | A step that undoes a previous step in a saga. |
| Consistency (CAP) | Each read gets the most recent write, or an error. Also called linearizability. |
| Consistent hashing | A hash method that moves only a small part of the data when you add or remove a shard. |
| Contention | Many users try to change the same data at the same time. |
| Dead-letter queue (DLQ) | A queue that holds messages that failed too many times. |
| Denormalize | Store a copy of data in more than one place, so that reads need no joins. |
| Distributed lock | A lock that many servers share, for example a Redis key with a TTL. |
| Eventual consistency | All nodes show the same data after some time, if no new writes occur. |
| Eviction | The cache removes keys because its memory is full. |
| Expiration | The cache removes a key because its TTL is complete. |
| Fan-out | One job creates many smaller jobs. |
| Fencing token | A number that increases with each new lock. The database rejects writes with an older number. |
| Geohash | A string that encodes a latitude and a longitude. Near points usually have the same prefix. |
| Hot key | One key that gets many more requests than other keys. |
| Idempotent | Two or more runs of an operation give the same result as one run. |
| Latency | The time between a request and its response. |
| LFU (least frequently used) | An eviction method that removes the key with the fewest requests. |
| Load shedding | The system drops the least important requests when it is overloaded. |
| Long polling | The server holds a request open until new data comes or a timeout occurs. |
| LRM (least recently modified) | An eviction method that removes the key that users wrote longest ago. |
| LRU (least recently used) | An eviction method that removes the key that users read or wrote longest ago. |
| Monotonic reads | A user never sees older data after newer data. |
| Multipart upload | The client divides a large file into parts and uploads the parts in parallel. |
| Network partition | A network failure that stops some nodes from communicating with other nodes. |
| Optimistic concurrency | The system writes only if the row version did not change since the read. |
| PACELC | An extension of CAP. When the network is good, a system must select latency or consistency. |
| Pessimistic lock | A lock that blocks other transactions until the first transaction is complete. Example: a row lock. |
| Polling | The client sends a request at a fixed interval to get new data. |
| Presigned URL | A URL that gives temporary permission for one operation on one object in object storage. |
| Primary | The database node that accepts writes. |
| Pub/sub (publish/subscribe) | Senders publish messages to a channel. All subscribers of that channel get the messages. |
| Quadtree | A tree that divides a map into 4 cells, and divides each cell again where there are many points. |
| Queue | A buffer that holds messages until a worker processes them. |
| R-tree | A tree that puts near objects into bounding rectangles. |
| Read replica | A copy of the database that serves reads. |
| Read-your-writes | A user always sees their own changes immediately. |
| Replication lag | The time between a write on the primary and the same write on a replica. |
| Saga | A sequence of local transactions. Compensation steps undo the previous steps if a step fails. |
| Scatter-gather | The system sends a query to all shards and merges the results. |
| Shard | A part of the data that one server holds. |
| Shard key | The column that decides which shard holds a row. |
| SSE (server-sent events) | The server sends events to the client on one HTTP connection, in one direction. |
| Stale data | Data that is older than the latest write. |
| Synchronous | The caller waits for the result. |
| Throughput | The number of operations that a system does each second. |
| TTL (time to live) | The time after which a key or a lock expires. |
| Two-phase commit (2PC) | A protocol where a coordinator makes all participants commit, or makes all participants abort. |
| WebSocket | A persistent, two-way connection between a client and a server. |
| Workflow engine | A system that records the state of each step, and continues a process after a crash. Examples: Temporal, AWS Step Functions. |
| Write-behind | The app writes to the cache. The cache writes to the database later. |
| Write-through | The app writes to the cache. The cache writes to the database in the same operation. |
