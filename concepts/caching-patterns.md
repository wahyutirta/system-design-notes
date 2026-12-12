# Caching and caching patterns

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Caching keeps a copy of data in fast storage, so that the next read does not go to the slow source. The fast storage is the cache, and it is usually in memory. The slow source can be a database, another service or a disk.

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

| Layer | Example | What it holds |
|---|---|---|
| Client | Browser cache, mobile app memory | Images, scripts, recent API responses |
| CDN | Servers near the user | Static files, video, public pages |
| App server memory (local cache) | A map in the memory of each app process | Very hot data. Each server has its own copy. |
| Distributed cache | Redis, Memcached | Data that all app servers share: sessions, profiles, query results |
| Database | The buffer cache of the database | Disk pages that the database read recently |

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

## Patterns

- **Read patterns** decide how data goes into the cache: cache-aside, read-through and refresh-ahead.
- **Write patterns** decide what a write does to the cache: write-through, write-behind and write-around.

| Pattern | How it works | Advantage | Disadvantage | Use it when |
|---|---|---|---|---|
| Cache-aside (lazy load) | The app reads the cache. If the key is not there, the app reads the database and writes the result to the cache. | The cache holds only data that users request. If the cache fails, the app can still read the database. | The first read of each key is slow. The app code holds all the cache logic. | Most systems. This is the default pattern. |
| Read-through | The app reads only from the cache. If the key is not there, the cache loads it from the database. | The app code is simpler. | You need a cache library or service that can read the database. Redis does not do this by itself. | Your cache layer supports it. |
| Write-through | The app writes to the cache. The cache writes to the database in the same operation. | The cache always has the latest data. | Writes are slower, because each write goes to two places. The cache also fills with data that nobody reads. | Users read the data soon after a write. |
| Write-behind (write-back) | The app writes to the cache. The cache writes to the database later, in batches. | Writes are very fast. Batches decrease the database load. | If the cache fails before it writes to the database, the data is lost. | The write rate is high, and some data loss is acceptable (view counts, metrics). |
| Write-around | The app writes only to the database. The cache gets the data on the next read. | The cache does not fill with data that nobody reads. | The first read after a write is slow. | Data that the system writes once and reads rarely (logs, archives). |
| Refresh-ahead | The cache refreshes hot keys before their TTL expires. | Hot keys are always in the cache. This also prevents a cache stampede. | The cache can refresh keys that nobody needs. | Hot keys that users read at a constant rate. |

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

## Problems and fixes

| Problem | Fix |
|---|---|
| **Stale cache:** The cache holds old data. | Set a TTL on each key. Delete the key when the data changes. |
| **Cache stampede:** A hot key expires, and many requests go to the database at the same time. | Let only one request rebuild the key. Or, use refresh-ahead. |
| **Hot key:** One key gets too many requests for one cache node. | Copy the key to many cache nodes. Or, keep a small local cache in each app server. |
| **Memory full:** The cache has no more space. | Set a memory limit and an eviction policy. See [Redis eviction](redis-eviction.md). |

## Interview tip

For a usual cache, say "cache-aside, a TTL on each key, and delete the key on each write."

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [Redis eviction](redis-eviction.md)
