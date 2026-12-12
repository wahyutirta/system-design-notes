# Caching patterns

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Patterns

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
