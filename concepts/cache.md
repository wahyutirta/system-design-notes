# Caching and caching patterns

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A cache is temporary, fast storage for data that users read recently or frequently. The next read of the same data comes from the cache, not from the slow source. The cache is usually in memory. The slow source can be a database, another service or a disk.

- **Cache hit:** The data is in the cache. The app gets it quickly.
- **Cache miss:** The data is not in the cache. The app reads the slow source, and usually puts a copy in the cache for the next read.
- **Hit ratio:** The number of hits divided by all reads. A higher hit ratio means fewer requests to the source.
- **TTL (time to live):** The time after which a cached copy expires.

![Cache hit and cache miss: a hit returns the value; a miss reads the database and sets the cache](../images/concepts/cache-hit-miss.svg)

### Where caches are

A request can pass through many cache layers. Each layer that has the data stops the request early.

![Cache layers from the client to the database; the first layer with a hit answers](../images/concepts/cache-layers.svg)

| Layer | Example | Advantage | Disadvantage | Good for |
|---|---|---|---|---|
| External (distributed) cache | Redis, Memcached | All app servers share one copy. Large capacity. | Each read is one network call. One more system to operate. | Most caching: sessions, profiles, query results |
| In-process (local) cache | A map in the memory of each app process | The fastest. No network call. | Each app server has its own copy, so the copies can be different. Memory is small. The cache is empty after a restart. | Small, very hot data that changes rarely: configuration, feature flags, top items |
| CDN | Servers near the user | Shorter network distance, so lower latency for users far from your servers | Only for public or signed content. A change takes time to reach all CDN servers. | Images, video, static files, public pages |
| Client-side | Browser cache, mobile app storage | No network call. Works offline. | You do not control it. The data can stay stale for a long time. | Media, static files, offline use |
| Database | The buffer cache of the database | Automatic | You do not control it. | Disk pages that the database read recently |

### What to cache

| Cache it | Do not cache it |
|---|---|
| Data that users read frequently and that changes rarely (profiles, product pages) | Data that must always be exact, for example a balance at payment time |
| Results that are expensive to compute (rankings, totals) | Data that users read only one time |
| Data where a short delay of updates is acceptable | Data that changes on each read |

**Example: is a cache necessary?** 10 million daily users × 20 reads = 200 million reads each day. This is approximately 2,300 reads/s on average.

1. Calculate the peak. If it is 2 times the average, it is approximately 4,600 reads/s.
2. Examine the [indexes](database-indexes.md) first. A query with a good index usually takes a few milliseconds.
3. Add a cache only if the database cannot serve the peak, or if the reads are still too slow.

## Why?

### Why we need caching

- **Without it:** Each read goes to the database, also for data that did not change.
- **With it:** Most reads come from memory very quickly, and the database gets fewer requests.
- **Simple idea:** Keep a copy of hot data in fast storage. The difficult part is to keep the copy correct.

| Benefit | How the cache gives it |
|---|---|
| Lower latency | A read from memory is much faster than a database query. A distributed cache in the same data center usually answers in less than 1 millisecond. |
| Less database load | Each cache hit is one request that the database does not get. You need fewer replicas, and the cost is lower. |
| Absorb read peaks | When many users read the same popular item at the same time, the cache serves them. |
| Protection | If the database is slow for a short time, cached data can still serve users. |

### Why we need caching patterns

A cache is a second copy of the data. When the source changes, the copy can become wrong (stale). A caching pattern is the rule that answers three questions:

1. Who puts data into the cache, and when?
2. What does a write do to the cache?
3. What occurs when the cache fails?

Different answers give different trade-offs between fast reads, fast writes, fresh data and safety against data loss. Thus, no single pattern is the best for all data.

- **Simple idea:** A caching pattern is the rule that keeps the copy and the source in agreement.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Read-heavy workload | 100 reads for each write: a news feed, a product page |
| Expensive queries | Joins, totals or rankings that take hundreds of milliseconds |
| High database CPU | The database is busy with the same reads again and again. |
| Strict latency requirement | "The page must load in less than 100 ms." |
| Hot items | Many users read the same item: a celebrity profile, a viral post |

**Do not add a cache (or tell its limits) when:**

- The workload is write-heavy, and few reads repeat.
- The data must always be exact, for example a balance or the stock at the time of purchase.
- Each read is different, so the cache rarely has a hit.

## How to introduce it?

1. **Identify the bottleneck.** Use numbers: reads per second, database CPU, latency. "The database gets 50,000 reads each second for the same posts."
2. **Decide what to cache.** Name the key and the value, for example key `post:{id}` and value "the post as JSON". Also name the data structure, for example a Redis sorted set for the most popular events. Estimate the memory: number of items × size of each item. Set the TTL from how old the data can be.
3. **Choose the cache architecture.** Say where (Redis, a local cache or a CDN) and which pattern. Cache-aside is the default. Start with the external cache. Mention the in-process cache only after it, for very hot data.
4. **Set the eviction policy.** See [Eviction policies](#eviction-policies). LRU is the default. Use LFU when a small set of items is always popular.
5. **Address the downsides.** Tell only the 1 or 2 problems that are important for this design, and how you handle them. Examples: stale data, a cache stampede, hot keys or a cache failure. See [Problems and fixes](#problems-and-fixes).

**At staff level:** Skip the basic problems. Discuss the ones that are not easy to see, for example the [dual-write problem](#the-dual-write-problem).

**Example answer:** "Reads are 100 times more than writes, so I add Redis with cache-aside. The key is `post:{id}`, with a TTL of 5 minutes. On each update, I delete the key. The eviction policy is LRU. For hot posts, I use request coalescing."

## Patterns

These are the cache architectures. In each picture, compare who talks to the database (the app or the cache), and when the app gets its answer.

- **Read patterns** decide how data goes into the cache: cache-aside, read-through and refresh-ahead.
- **Write patterns** decide what a write does to the cache: write-through, write-behind and write-around.

Arrow colors: blue is a read, orange is a write, purple is background work, and grey is a response.

### Which patterns need an extra component?

| Pattern | Who talks to the database | Extra component |
|---|---|---|
| Cache-aside, write-around | The app | No |
| Read-through, write-through | The cache layer | Yes: a library or a service |
| Write-behind, refresh-ahead | The cache layer or a background worker | Yes: a library, a service or your own worker |

**Why?** A cache store, for example Redis, does not read or write your database by itself. Some other code must do it.

- **A library:** Redisson runs in the app and keeps the data in Redis. It supports read-through, write-through and write-behind. You write the code that reads and writes your database.
- **A service:** DynamoDB Accelerator (DAX) is a cache in front of DynamoDB. It supports read-through and write-through.

### Cache-aside (lazy load)

![Cache-aside (lazy load): the app reads the cache, then the database on a miss, then fills the cache](../images/caching/cache-aside.svg)

The app reads the cache first. If the key is not there, the app reads the database and writes the result to the cache.

| Pros | Cons |
|---|---|
| The cache holds only data that users request. | A cache miss adds latency: one call to the cache, and then one to the database. |
| If the cache fails, the app can still read the database. | The app code holds all the cache logic. |

**Use it when:** Most systems. This is the default pattern.

### Read-through

![Read-through: the app reads only the cache, and the cache loads from the database on a miss](../images/caching/read-through.svg)

The app reads only from the cache. If the key is not there, the cache loads it from the database and stores it.

A [CDN](../patterns/01-scale-reads.md#step-5-add-a-cdn) operates in this way: on a miss, it gets the file from your server and keeps a copy.

| Pros | Cons |
|---|---|
| Like cache-aside, but the cache does the loading. | You need a cache library or service that can read the database. Redis does not do this by itself. |
| The app code is simpler. |  |

**Use it when:** Your cache layer supports it.

### Refresh-ahead

![Refresh-ahead: the cache reloads a hot key in the background before its TTL ends](../images/caching/refresh-ahead.svg)

The cache refreshes hot keys before their TTL expires.

| Pros | Cons |
|---|---|
| Hot keys are always in the cache. | The cache can refresh keys that nobody needs. |
| This also prevents a cache stampede. | You need a library, a service or your own worker that reads the database. |

**Use it when:** Hot keys that users read at a constant rate.

### Write-through

![Write-through: the app writes to the cache, and the cache writes to the database before the app gets OK](../images/caching/write-through.svg)

The app writes to the cache. The cache writes to the database in the same operation. The write is complete only when both are written.

| Pros | Cons |
|---|---|
| The cache has the latest data, if all writes go through it and both writes succeed. | Writes are slower. |
|  | The cache fills with data that nobody reads. |
|  | The dual-write problem (see below). |
|  | You need a library or a service that can write to the database. |

**Use it when:** Reads need fresh data, and writes can be a little slower. Less common, and its edge cases are difficult.

### Write-behind (write-back)

![Write-behind (write-back): the app gets OK from the cache, and a background worker writes to the database later](../images/caching/write-behind.svg)

The app writes to the cache. A background worker writes to the database later, in batches.

| Pros | Cons |
|---|---|
| Writes are very fast. | If the cache fails before the worker writes to the database, the data is lost. |
| Batches decrease the database load. | You need a library, a service or your own worker that writes to the database. |

**Use it when:** The write rate is high, and some data loss is acceptable (view counts, metrics).

### Write-around

![Write-around: the app writes only to the database and deletes the key, and the next read fills the cache](../images/caching/write-around.svg)

The app writes only to the database. The cache gets the data on the next read.

| Pros | Cons |
|---|---|
| The cache does not fill with data that nobody reads. | The first read after a write is slow. |

**Use it when:** Data that the system writes once and reads rarely (logs, archives).

### The dual-write problem

When an app writes the same data to two systems (the cache and the database) without one transaction, one of the writes can fail. Then the copies are different.

- Write-through has this problem too. Thus, it does not always give strong consistency.
- In a distributed system, you cannot easily make the two writes atomic. Perfect consistency between the cache and the database is very difficult.
- **Usual fix:** Write to the database first, then delete the cache key. If the delete fails, the TTL limits how long the stale value stays.
- **Stronger fix:** Read the change log of the database (change data capture, for example with Debezium), and delete the cache keys from it. Then each committed change also invalidates the cache.

## Combine the patterns

You can combine a read pattern with a write pattern.

The most usual combination is cache-aside for reads and write-around for writes:

1. Write the change to the database.
2. Delete the cache key.
3. The next read loads the new value into the cache.

## Why delete the key, and not update it?

- When two writes occur at the same time, their two cache updates can arrive in the wrong sequence. The cache then keeps the old value.
- A delete is safer, because the next read loads the latest value from the database.
- A small risk remains. Thus, always set a TTL as a safety limit.

![Two updates to the cache arrive in the wrong order, and the cache keeps the old price](../images/caching/update-race.svg)

## Eviction policies

When the cache is full, it must remove items. The eviction policy decides which items.

| Policy | What it removes | Good for |
|---|---|---|
| LRU (least recently used) | The item that nobody used for the longest time | Most caches. Items that users read recently are usually read again. |
| LFU (least frequently used) | The item with the fewest uses | Very skewed access: a small set of items is always popular. |
| FIFO (first in, first out) | The oldest item, used or not | Rarely the right choice. It can remove a popular item. |
| Random | A random item | Access that is approximately equal for all items |

**TTL (time to live)** is different: each item expires after a fixed time, also when the cache is not full. Use it for data that becomes stale, for example API responses. Most caches use a TTL and LRU together.

For the Redis policies and settings, see [Redis expiration and eviction](redis-eviction.md).

## Problems and fixes

### Cache stampede

Another name is **thundering herd**.

**Problem:** A hot key expires. Many requests get a cache miss at the same time, and all of them go to the database. The database can become overloaded.

**Fixes:**

- **Request coalescing** (another name is **single flight**): Only one request rebuilds the key. The other requests wait for that result.
  - Inside one app server: requests for the same key share one load from the database.
  - Across many app servers: the first request gets a short lock in the cache, for example `SET lock:post:42 1 NX PX 5000`. The other requests wait a short time and read the cache again, or they get the old value.
- **Cache warming:** Refresh hot keys before they expire (refresh-ahead). Load the hot keys into the cache before a deployment or a big event.
- **Probabilistic early expiration:** Before the TTL ends, a few random requests refresh the key. The chance increases when the end of the TTL is near. Thus, not all requests get a miss at the same time.
- **Serve stale while you refresh:** Return the old value, and let one request refresh it in the background.
- **TTL jitter:** Add a random part to each TTL. Then many keys do not expire at the same time.

![Request coalescing: only the request with the lock reads the database; the other request waits and then gets a hit](../images/concepts/cache-stampede-lock.svg)

### Stale data (cache consistency)

**Problem:** The database changes, but the cache still holds the old value.

**Fixes:**

- **Delete on write:** Delete the cache key after the database write.
- **TTL:** The TTL is the maximum time that a stale value can stay. This gives eventual consistency.
- **TTL for each type of data:** A short TTL for data that changes frequently, and a long TTL for data that changes rarely.
- **Versioned keys:** Put a version in the key, for example `user:42:v7`. A write increases the version, so nobody reads the old key again.
- **Change data capture:** Delete keys from the change log of the database. See [The dual-write problem](#the-dual-write-problem).
- **Skip the cache** for data that must always be exact. Read it from the primary database.

### Hot keys

**Problem:** One key is extremely popular. All its requests go to one cache node, and that node uses too much CPU and network.

**Important:** [Sharding](sharding.md) the cache does not fix one hot key, because one key is always on one shard.

**Fixes:**

- **Copies of the key:** Store the value in N copies (`post:42#1` to `post:42#10`) on different nodes. Each read selects a random copy. Each update deletes all copies.
- **Local cache:** Keep the hottest keys in the memory of each app server, with a short TTL.
- **CDN:** For public content, let the CDN serve it.
- **Rate limit:** If the traffic on one key is abuse, [limit the requests](api-design.md#rate-limiting) of each user or IP address.

### Cache failure

**Problem:** The cache stops. All reads go to the database at the same time, and the database can become overloaded.

**Fixes:**

- Run cache replicas, so a replica takes over.
- Limit the requests to the database (rate limit or [circuit breaker](circuit-breakers.md)).
- Keep a small fallback cache in the memory of each app server, for the hottest keys.
- Use graceful degradation: show old data, or hide a part of the page. See [Circuit breakers: Fallbacks](circuit-breakers.md#fallbacks).
- Warm the cache before you send traffic to it.

### Memory full

The cache has no more space. Set a memory limit and an eviction policy. See [Eviction policies](#eviction-policies).

If the hit ratio also falls, the cache is too small (cache churn). See [Numbers to know: Cache](numbers-to-know.md#cache).

## Check yourself

<details>
<summary>1. Reads are 100 times more than writes. Which caching pattern is the default, and what does a write do?</summary>

Cache-aside for reads. A write updates the database first, and then deletes the cache key. The next read loads the new value.
</details>

<details>
<summary>2. Why delete the key on a write, and not update it?</summary>

Two concurrent writes can update the cache in the wrong sequence, and the cache then keeps the old value. A delete is safer, because the next read loads the latest value from the database.
</details>

<details>
<summary>3. Write-behind makes writes very fast. What is the risk?</summary>

The app gets OK before the database has the data. If the cache fails before the worker writes the batch, the data is lost. Use it only where some loss is acceptable.
</details>

<details>
<summary>4. One celebrity post gets 1 million reads each second. Why does sharding the cache not help, and what does?</summary>

One key is always on one shard, so one node gets all the reads. Keep copies of the key on many nodes, add a small local cache in each app server, or serve it from a CDN.
</details>

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [Redis expiration and eviction](redis-eviction.md)
- [Load balancing](load-balancing.md)
- [Consistent hashing](consistent-hashing.md): spread the keys across cache nodes.

## Sources

- Video: [Caching in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=1NngTUYPdpI)
- [Redisson documentation: Collections (read-through, write-through, write-behind)](https://redisson.pro/docs/data-and-services/collections/)
- [Amazon DynamoDB Accelerator (DAX): How it works](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.concepts.html)
- [Redis documentation: Sorted sets](https://redis.io/docs/latest/develop/data-types/sorted-sets/)
- [Cloudflare: Sometimes I cache (probabilistic early refresh)](https://blog.cloudflare.com/sometimes-i-cache/)
