# Caching and caching patterns

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A cache is temporary, fast storage for data that users read recently or frequently. The next read of the same data comes from the cache, not from the slow source. The cache is usually in memory. The slow source can be a database, another service or a disk.

- **Cache hit:** The data is in the cache. The app gets it quickly.
- **Cache miss:** The data is not in the cache. The app reads the slow source, and usually puts a copy in the cache for the next read.
- **Hit ratio:** The number of hits divided by all reads. A higher hit ratio means fewer requests to the source.
- **TTL (time to live):** The time after which a cached copy expires.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant D as Database
    A->>C: Get user 42
    alt Cache hit
        C-->>A: Value
    else Cache miss
        C-->>A: Not found
        A->>D: Read user 42
        D-->>A: Value
        A->>C: Set user 42 with a TTL
    end
```

### Where caches are

A request can pass through many cache layers. Each layer that has the data stops the request early.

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
2. **Decide what to cache.** Name the key and the value, for example key `post:{id}` and value "the post as JSON". Estimate the memory: number of items × size of each item. Set the TTL from how old the data can be.
3. **Choose the cache architecture.** Say where (Redis, a local cache or a CDN) and which pattern. Cache-aside is the default.
4. **Set the eviction policy.** See [Eviction policies](#eviction-policies). LRU is the default. Use LFU when a small set of items is always popular.
5. **Address the downsides.** Tell how you handle stale data, a cache stampede, hot keys and a cache failure. See [Problems and fixes](#problems-and-fixes).

**Example answer:** "Reads are 100 times more than writes, so I add Redis with cache-aside. The key is `post:{id}`, with a TTL of 5 minutes. On each update, I delete the key. The eviction policy is LRU. For hot posts, I use request coalescing."

## Patterns

These are the cache architectures.

- **Read patterns** decide how data goes into the cache: cache-aside, read-through and refresh-ahead.
- **Write patterns** decide what a write does to the cache: write-through, write-behind and write-around.

| Pattern | How it works | Advantage | Disadvantage | Use it when |
|---|---|---|---|---|
| Cache-aside (lazy load) | The app reads the cache first. If the key is not there, the app reads the database and writes the result to the cache. | The cache holds only data that users request. If the cache fails, the app can still read the database. | A cache miss adds latency: one call to the cache, and then one to the database. The app code holds all the cache logic. | Most systems. This is the default pattern. |
| Read-through | The app reads only from the cache. If the key is not there, the cache loads it from the database and stores it. | Like cache-aside, but the cache does the loading. The app code is simpler. | You need a cache library or service that can read the database. Redis does not do this by itself. | Your cache layer supports it. |
| Write-through | The app writes to the cache. The cache writes to the database in the same operation. The write is complete only when both are written. | The cache always has the latest data. | Writes are slower. The cache fills with data that nobody reads. The dual-write problem (see below). | Reads must always get fresh data, and writes can be a little slower. Less common, and its edge cases are difficult. |
| Write-behind (write-back) | The app writes to the cache. A background worker writes to the database later, in batches. | Writes are very fast. Batches decrease the database load. | If the cache fails before the worker writes to the database, the data is lost. | The write rate is high, and some data loss is acceptable (view counts, metrics). |
| Write-around | The app writes only to the database. The cache gets the data on the next read. | The cache does not fill with data that nobody reads. | The first read after a write is slow. | Data that the system writes once and reads rarely (logs, archives). |
| Refresh-ahead | The cache refreshes hot keys before their TTL expires. | Hot keys are always in the cache. This also prevents a cache stampede. | The cache can refresh keys that nobody needs. | Hot keys that users read at a constant rate. |

### Each pattern as a diagram

Compare who talks to the database: the app or the cache.

#### Cache-aside

The app does all the work. The cache never talks to the database.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant D as Database
    A->>C: Get key
    C-->>A: Miss
    A->>D: Read
    D-->>A: Value
    A->>C: Set key with a TTL
```

#### Read-through

The app talks only to the cache. On a miss, the cache loads the value itself.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant D as Database
    A->>C: Get key
    Note over C: Miss
    C->>D: Read
    D-->>C: Value
    Note over C: Store the value
    C-->>A: Value
```

#### Write-through

A write goes to the cache and the database before the app gets an answer.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant D as Database
    A->>C: Write key
    C->>D: Write, same operation
    D-->>C: OK
    C-->>A: OK, both written
```

#### Write-behind (write-back)

The app gets an answer immediately. The database gets the writes later, in a batch.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant W as Background worker
    participant D as Database
    A->>C: Write key
    C-->>A: OK, fast
    Note over C: Not yet in the database, lost if the cache fails now
    W->>C: Collect the changed keys
    W->>D: Batch write, later
```

#### Write-around

A write skips the cache. The next read fills it.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant D as Database
    A->>D: Write
    A->>C: Delete key
    Note over A,D: Later, the first read
    A->>C: Get key
    C-->>A: Miss, slow first read
    A->>D: Read
    A->>C: Set key with a TTL
```

#### Refresh-ahead

The cache reloads a hot key before it expires, so users never get a miss for it.

```mermaid
sequenceDiagram
    participant A as App
    participant C as Cache
    participant D as Database
    A->>C: Get hot key
    C-->>A: Value, the TTL is almost over
    C->>D: Reload in the background
    D-->>C: New value
    Note over C: The TTL starts again, no miss
```

### The dual-write problem

When an app writes the same data to two systems (the cache and the database) without one transaction, one of the writes can fail. Then the copies are different.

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

```mermaid
sequenceDiagram
    participant A as App server A
    participant B as App server B
    participant D as Database
    participant C as Cache
    A->>D: Write price = 10
    B->>D: Write price = 12
    Note over D: Price = 12, the latest
    B->>C: Set price = 12
    A->>C: Set price = 10, arrives late
    Note over C: Price = 10, wrong until the TTL ends
```

With a delete, both servers only delete the key. The next read loads price = 12 from the database.
- A delete is safer, because the next read loads the latest value from the database.
- A small risk remains. Thus, always set a TTL as a safety limit.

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

**Problem:** A hot key expires. Many requests get a cache miss at the same time, and all of them go to the database. The database can become overloaded.

**Fixes:**

- **Request coalescing:** Only one request rebuilds the key. The other requests wait for that result.
  - Inside one app server: requests for the same key share one load from the database.
  - Across many app servers: the first request gets a short lock in the cache, for example `SET lock:post:42 1 NX PX 5000`. The other requests wait a short time and read the cache again, or they get the old value.
- **Cache warming:** Refresh hot keys before they expire (refresh-ahead). Load the hot keys into the cache before a deployment or a big event.
- **Serve stale while you refresh:** Return the old value, and let one request refresh it in the background.
- **TTL jitter:** Add a random part to each TTL. Then many keys do not expire at the same time.

```mermaid
sequenceDiagram
    participant R1 as Request 1
    participant R2 as Request 2
    participant C as Cache
    participant D as Database
    R1->>C: Get post 42: miss
    R1->>C: Get the lock: success
    R2->>C: Get post 42: miss
    R2->>C: Get the lock: failed
    Note over R2: Wait a short time
    R1->>D: Read post 42
    R1->>C: Set post 42, release the lock
    R2->>C: Get post 42: hit
```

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

**Important:** Sharding the cache does not fix one hot key, because one key is always on one shard.

**Fixes:**

- **Copies of the key:** Store the value in N copies (`post:42#1` to `post:42#10`) on different nodes. Each read selects a random copy. Each update deletes all copies.
- **Local cache:** Keep the hottest keys in the memory of each app server, with a short TTL.
- **CDN:** For public content, let the CDN serve it.

### Cache failure

**Problem:** The cache stops. All reads go to the database at the same time, and the database can become overloaded.

**Fixes:**

- Run cache replicas, so a replica takes over.
- Limit the requests to the database (rate limit or [circuit breaker](retries-and-circuit-breakers.md#circuit-breaker)).
- Warm the cache before you send traffic to it.

### Memory full

The cache has no more space. Set a memory limit and an eviction policy. See [Eviction policies](#eviction-policies).

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [Redis expiration and eviction](redis-eviction.md)
- [Load balancing](load-balancing.md): consistent hashing for cache nodes.

## Sources

- Video: [Caching in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=1NngTUYPdpI)
