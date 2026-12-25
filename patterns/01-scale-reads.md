# 01. Scale reads

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 3 of 9: Fast feed** · [Learning path](../README.md#learning-path)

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

![The read path: CDN, load balancer, app servers, cache, read replicas and the primary](../images/patterns/scale-reads.svg)

### Step 1. Index the columns that your queries use

- Without an [index](../concepts/database-indexes.md), the database scans all rows.
- A [B-tree index](../concepts/database-indexes.md#b-tree-index) finds a row in O(log n) time.
- Add an index to each column that your queries filter, join or sort on.
- Do this step before you add infrastructure.

**Trade-off:** Each index makes writes slower and uses more storage. See [Database indexes: The cost](../concepts/database-indexes.md#the-cost-slower-writes).

### Step 2. Denormalize hot data

- Store the data in the shape that the read needs.
- Example: store `comment_count` in the `posts` table. Then a read does not count all the comments each time.

**Trade-off:** Reads need no joins, but each write must update more than one place. See [Data modeling](../concepts/data-modeling.md#normalize-or-denormalize).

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

- [Caching and caching patterns](../concepts/cache.md): cache-aside, read-through, write-through, write-behind, write-around and refresh-ahead.
- [Redis eviction](../concepts/redis-eviction.md): eviction policies, and how to select one.

### Step 5. Add a CDN

- Use a CDN for static and public content, for example images, video and public pages.
- The CDN serves the content from a server near the user. Your servers (the origin) get only the CDN misses.

| Question | Options |
|---|---|
| How does content get into the CDN? | **Pull:** On a miss, the CDN gets the file from the origin and keeps it. Simple, and the usual choice. **Push:** You upload the files to the CDN before users ask for them. Use it for large files that you know will be popular, for example a new video. |
| How long does the CDN keep a file? | The origin sends a cache header with a TTL. Static files with a version in the name can have a very long TTL. |
| How do you change a file? | **Versioned URL:** Put a version or a hash in the file name, for example `app.3f9a1c.js`. A new version is a new URL, so no user gets the old file. **Purge:** Tell the CDN to delete a file. It is slower, because the CDN must delete the file in many locations. |

### Users far from your servers

A faster server cannot remove the delay from distance. Light in fiber moves at approximately 200,000 km/s.

**Example, New York to London:** 5,600 km / 200,000 km/s = 28 ms one way. Thus, one round trip takes 56 ms or more. Real networks usually need 60 to 80 ms.

| Solution | Use it for | Cost |
|---|---|---|
| CDN | Static content | See step 5 |
| Regional deployment: servers and data near the users | Requests that need your servers and your database | More systems to operate, and data in many regions |

For the data in each region, there are two options:

- **Copy the data to each region.** Reads are near all users, but a copy can be stale for a short time. See [Replication](../concepts/replication.md).
- **Keep the data of each user in their region.** There is one place for each user, but a read of a user in a different region is slow.

## Interview tip

1. **Give the numbers:** reads per second, writes per second, and the read/write ratio.
2. **Start with indexes,** and tell which queries they help.
3. **Add replicas** when one server cannot serve the reads. Tell how you handle replication lag (read-your-writes).
4. **Add a cache** for hot data. Name the key, the TTL and what a write does to the key.
5. **Add a CDN** for static and public files.
6. **Tell the cost of each step:** stale data, more systems to operate.

**Example answer:** "We have 100 reads for each write, and 20,000 reads each second at the peak. I index the queries first. Then I add Redis with cache-aside and a 5-minute TTL, and 2 read replicas behind it. A user reads their own profile from the primary for 10 seconds after an edit. Images go through a CDN."

## Check yourself

<details>
<summary>1. Why does a load balancer in front of more app servers not fix a slow database?</summary>

All app servers still read the same database. More app servers can send even more queries to it. To decrease the database load, use indexes, replicas, a cache or a CDN.
</details>

<details>
<summary>2. A user edits a post and sees the old version after a reload. Which step caused this, and what is the fix?</summary>

A read replica (replication lag) or a cache that still has the old value. For the replica: read-your-writes. For the cache: delete the key after the database write.
</details>

<details>
<summary>3. A hot key expires, and the database CPU goes to 100%. What is this, and how do you prevent it?</summary>

A cache stampede. Let only one request rebuild the key (request coalescing), refresh hot keys before they expire, and add jitter to the TTLs.
</details>

<details>
<summary>4. You change the logo, but users still see the old logo from the CDN. How do you prevent this?</summary>

Use a versioned URL, for example `logo.v2.png`. The new logo has a new URL, so the CDN has no old copy of it.
</details>

## Related

- [Fan-out](../concepts/fan-out.md): build a feed when users read, or when users write.
- [Load balancing](../concepts/load-balancing.md): the app tier, and reads across replicas.
- [02. Scale writes](02-scale-writes.md)
- [04. Handle large blobs](04-large-blobs.md): a CDN for large files.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- [High Performance Browser Networking: Primer on latency and bandwidth](https://hpbn.co/primer-on-latency-and-bandwidth/)
- [Hats Network: New York to London round trip, measured](https://hatsnet.io/docs/network/latency/pairs/nyc-lon-rtt)

---

← Previous: [High-level design](../concepts/high-level-design.md) · Next: [Fan-out](../concepts/fan-out.md) →
