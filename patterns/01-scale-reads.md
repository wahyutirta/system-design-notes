# 01. Scale reads

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

Most systems get many more reads than writes, frequently 10 reads or more for each write. One database server cannot serve all these reads quickly.

## Why?

- **Without it:** All reads go to one database server. When traffic increases, reads become slow, and the server cannot do its writes on time.
- **With it:** A [load balancer](../concepts/load-balancing.md) spreads requests across app servers. Indexes, replicas, caches and CDNs serve most reads. The database does less work, and users get fast responses.
- **Simple idea:** Most data is read many more times than it is written. Thus, keep copies of the data near the reader.

## Before the database: the app tier

Each read first goes to an app server, and then to the database. Scale the app servers first, because it is easy.

- Run many identical app servers behind a [load balancer](../concepts/load-balancing.md).
- Make the app servers stateless (no sessions in their memory). Then any server can serve any request.
- A load balancer or a database proxy can also spread reads across read replicas (step 3), because each replica holds the same data.

**Important:** The load balancer scales the app tier, not the database. If the database is the bottleneck, more app servers make it worse. The steps below decrease the load on the database.

## Solution

Do these steps in this sequence. Go to the next step only when the previous step is not sufficient.

The read path after all the steps:

```mermaid
flowchart LR
    U[User] -->|static files| CDN[CDN]
    U -->|API request| LB[Load balancer]
    LB --> A1[App server]
    LB --> A2[App server]
    A1 --> C[(Cache)]
    A2 --> C
    A1 -.->|cache miss| R1[(Read replica)]
    A2 -.->|cache miss| R2[(Read replica)]
    A1 -->|writes| P[(Primary)]
    A2 -->|writes| P
    P -->|replication| R1
    P -->|replication| R2
```

### Step 1. Index the columns that your queries use

- Without an index, the database scans all rows.
- A B-tree index finds a row in O(log n) time.
- Add an index to each column that your queries filter, join or sort on.
- Do this step before you add infrastructure.

**Trade-off:** Each index makes writes slower and uses more storage.

### Step 2. Denormalize hot data

- Store the data in the shape that the read needs.
- Example: store `comment_count` in the `posts` table. Then a read does not count all the comments each time.

**Trade-off:** Reads need no joins, but each write must update more than one place.

### Step 3. Add read replicas

- One primary gets all writes.
- The replicas copy the data from the primary and serve reads.
- The usual setup is 1 primary and N replicas. N depends on the read load.
- To spread the reads across the replicas, use a load balancer or a database proxy, for example with least connections. See [Load balancing: Reads, writes and the database](../concepts/load-balancing.md#reads-writes-and-the-database).

| Problem | Cause | Fix |
|---|---|---|
| Replication lag | A replica can be milliseconds to seconds behind the primary. | **Read-your-writes:** After a user writes, send the reads from that user to the primary for a short time. |
| A user sees new data, and then old data | Two reads go to two replicas with different lag. | **Monotonic reads:** Send all reads from one user to the same replica. |

Replicas cause a trade-off between consistency and speed:

- **CAP:** During a network partition, a replica must give an error (consistency) or stale data (availability).
- **PACELC:** When the network is good, asynchronous replicas give fast responses, but the data can be stale (latency). Synchronous replicas give the latest data, but writes are slower (consistency).

More information:

- [Replication](../concepts/replication.md): replication modes, lag and failover.
- [CAP and PACELC](../concepts/cap-and-pacelc.md): how to select consistency or availability for each feature.

### Step 4. Add a cache

- Put a cache, for example Redis, in front of the database.
- The usual setup is cache-aside for reads, a TTL on each key, and a delete of the key when the data changes.

| Problem | Fix |
|---|---|
| **Stale cache:** The cache holds old data. | Set a TTL on each key. Delete the key when the data changes. |
| **Cache stampede:** A hot key expires, and many requests go to the database at the same time. | Let only one request rebuild the key. Or, refresh hot keys before they expire. |
| **Hot key:** One key gets too many requests for one cache node. | Copy the key to many cache nodes. Or, keep a small local cache in each app server. |
| **Memory full:** The cache has no more space. | Set `maxmemory` and an eviction policy. |

More information:

- [Caching and caching patterns](../concepts/caching-patterns.md): cache-aside, read-through, write-through, write-behind, write-around and refresh-ahead.
- [Redis eviction](../concepts/redis-eviction.md): eviction policies, and how to select one.

### Step 5. Add a CDN

- Use a CDN for static and public content, for example images, video and public pages.
- The CDN serves the content from a server near the user.

## Interview tip

Give the read/write ratio first. Then tell which step you need, and why.

## Related

- [Load balancing](../concepts/load-balancing.md): the app tier, and reads across replicas.
- [02. Scale writes](02-scale-writes.md)
- [04. Handle large blobs](04-large-blobs.md): a CDN for large files.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

Next: [02. Scale writes](02-scale-writes.md) →
