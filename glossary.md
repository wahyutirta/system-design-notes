# Glossary

[Home](README.md) · [Cheatsheet](cheatsheet.md)

The meaning of each technical name in these notes. The list is in alphabetical sequence.

| Term | Meaning |
|---|---|
| ACID | Four properties of a database transaction: atomic, consistent, isolated, durable. |
| Activity (Temporal) | Code in a Temporal workflow that does the real work, for example an API call. Temporal retries it. |
| Async (asynchronous) | The caller does not wait for the result. It gets the result later. |
| At-least-once delivery | A queue delivers each message one time or more. Duplicates can occur. |
| Availability | Each request gets a response that is not an error. |
| B-tree index | A sorted tree structure that finds a row in O(log n) time. |
| Backpressure | A system slows down or rejects new work when it is full, so that it does not overload. |
| Batching | The system collects many operations and sends them as one operation. |
| Blob | A large binary object, for example a video or an image. |
| Bulkhead | A separate pool of threads or connections for each downstream service, so that one slow service cannot use all resources. |
| Cache | Fast storage, usually in memory, that holds a copy of data that users read frequently. |
| Cache stampede | A hot key expires, and many requests go to the database at the same time. |
| Cache-aside | The app reads the cache first. If the data is not there, the app reads the database and fills the cache. |
| CAP theorem | During a network partition, a distributed system must select consistency or availability. |
| CDN (content delivery network) | Servers in many locations that serve static content from a location near the user. |
| Circuit breaker | A component that stops all requests to a service that fails again and again, and tests it again after a wait time. |
| Compensation | A step that undoes a previous step in a saga. |
| Consistency (CAP) | Each read gets the most recent write, or an error. Also called linearizability. |
| Consistent hashing | A hash method that moves only a small part of the data when you add or remove a shard. |
| Contention | Many users try to change the same data at the same time. |
| Context switch | The CPU stops one thread and starts a different thread. Too many context switches make a system slow. |
| Coroutine | A very light task that the language runtime schedules, not the operating system. Examples: goroutine, async task. |
| CPU-bound | Work that uses the CPU most of the time, for example video transcoding. |
| Dead-letter queue (DLQ) | A queue that holds messages that failed too many times. |
| Deadlock | Two threads wait for locks that the other thread holds. Neither thread can continue. |
| Denormalize | Store a copy of data in more than one place, so that reads need no joins. |
| Deterministic | The code gives the same result and the same commands each time for the same input. |
| Distributed lock | A lock that many servers share, for example a Redis key with a TTL. |
| Durable execution | A process continues from its last completed step after a crash, because each step is recorded. |
| Event history | The record of all events of one Temporal workflow execution. |
| Event loop | One thread that runs many coroutines. When one coroutine waits for I/O, the loop runs a different one. |
| Eventual consistency | All nodes show the same data after some time, if no new writes occur. |
| Eviction | The cache removes keys because its memory is full. |
| Expiration | The cache removes a key because its TTL is complete. |
| Exponential backoff | Each wait before a retry is longer than the previous wait, for example 1 s, 2 s, 4 s. |
| Fan-out | One job creates many smaller jobs. |
| Fencing token | A number that increases with each new lock. The database rejects writes with an older number. |
| Geohash | A string that encodes a latitude and a longitude. Near points usually have the same prefix. |
| Heartbeat | A message that a long activity or job sends regularly to show that it continues to operate. |
| Hot key | One key that gets many more requests than other keys. |
| I/O-bound | Work that waits for the network or the disk most of the time, for example API calls. |
| Idempotent | Two or more runs of an operation give the same result as one run. |
| Jitter | A random part that you add to each retry wait, so that many clients do not retry at the same time. |
| Latency | The time between a request and its response. |
| LFU (least frequently used) | An eviction method that removes the key with the fewest requests. |
| Load shedding | The system drops the least important requests when it is overloaded. |
| Long polling | The server holds a request open until new data comes or a timeout occurs. |
| LRM (least recently modified) | An eviction method that removes the key that users wrote longest ago. |
| LRU (least recently used) | An eviction method that removes the key that users read or wrote longest ago. |
| Monotonic reads | A user never sees older data after newer data. |
| Multipart upload | The client divides a large file into parts and uploads the parts in parallel. |
| Network partition | A network failure that stops some nodes from communicating with other nodes. |
| Non-retryable error | An error that a retry cannot fix, for example a validation error. The system fails immediately. |
| Optimistic concurrency | The system writes only if the row version did not change since the read. |
| PACELC | An extension of CAP. When the network is good, a system must select latency or consistency. |
| Patching (Temporal) | A code branch that lets running workflows keep the old code path while new workflows take the new code path. |
| Pessimistic lock | A lock that blocks other transactions until the first transaction is complete. Example: a row lock. |
| Poller | A connection that asks a queue for new tasks. In Temporal, pollers use long polling. |
| Polling | The client sends a request at a fixed interval to get new data. |
| Presigned URL | A URL that gives temporary permission for one operation on one object in object storage. |
| Primary | The database node that accepts writes. |
| Process | A running program with its own memory. |
| Pub/sub (publish/subscribe) | Senders publish messages to a channel. All subscribers of that channel get the messages. |
| Quadtree | A tree that divides a map into 4 cells, and divides each cell again where there are many points. |
| Queue | A buffer that holds messages until a worker processes them. |
| R-tree | A tree that puts near objects into bounding rectangles. |
| Race condition | Two threads change the same data at the same time, and the result depends on which thread is first. |
| Read replica | A copy of the database that serves reads. |
| Read-your-writes | A user always sees their own changes immediately. |
| Replay | Temporal runs the workflow code again from the event history to get back to the latest state. |
| Replication lag | The time between a write on the primary and the same write on a replica. |
| Retry policy | The rules for retries: the wait time, the backoff, the maximum attempts and the errors not to retry. |
| Saga | A sequence of local transactions. Compensation steps undo the previous steps if a step fails. |
| Scatter-gather | The system sends a query to all shards and merges the results. |
| Shard | A part of the data that one server holds. |
| Shard key | The column that decides which shard holds a row. |
| Slot | The capacity of a worker to run one task at a time. |
| SSE (server-sent events) | The server sends events to the client on one HTTP connection, in one direction. |
| Stale data | Data that is older than the latest write. |
| Sticky execution | Temporal sends the next tasks of a workflow to the same worker, which has the workflow state in its cache. |
| Synchronous | The caller waits for the result. |
| Task queue | A queue in the Temporal Service. Workers poll it for workflow tasks and activity tasks. |
| Thread | A unit of execution inside a process. Threads of one process share its memory. |
| Thread pool | A fixed set of threads that a program uses again and again for many jobs. |
| Throughput | The number of operations that a system does each second. |
| TTL (time to live) | The time after which a key or a lock expires. |
| Two-phase commit (2PC) | A protocol where a coordinator makes all participants commit, or makes all participants abort. |
| WebSocket | A persistent, two-way connection between a client and a server. |
| Worker | A process that takes jobs or tasks from a queue and runs them. |
| Worker Versioning (Temporal) | Each workflow stays on the worker version that started it. Old workers run old code, and new workers run new code. |
| Workflow (Temporal) | Code that decides the sequence of steps in a Temporal process. It must be deterministic. |
| Workflow engine | A system that records the state of each step, and continues a process after a crash. Examples: Temporal, AWS Step Functions. |
| Write-behind | The app writes to the cache. The cache writes to the database later. |
| Write-through | The app writes to the cache. The cache writes to the database in the same operation. |
