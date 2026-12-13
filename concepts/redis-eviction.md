# Redis expiration and eviction

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A Redis cache has a memory limit. Redis removes keys in two ways:

- **Expiration** removes a key when its TTL is complete.
- **Eviction** removes keys when the memory is full. The eviction policy decides which keys.

This note explains both, and how to select a policy. For the general idea of caching, see [Caching and caching patterns](cache.md).

## Why?

- **Without it:** When the cache memory is full, Redis rejects writes, or it removes keys that you still need. The hit ratio decreases.
- **With it:** Redis removes the keys that you need least, and keeps the hot keys.
- **Simple idea:** Memory is limited. Decide in advance what to remove when it is full.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| You add a Redis cache | "We cache the posts in Redis." |
| The memory estimate | The data is larger than the memory of the cache. |
| The interviewer asks about a full cache | "What occurs when the cache is full?" |
| Mixed data in one instance | One Redis instance holds cache keys and sessions that you must not lose. |

## How to introduce it?

1. **Estimate the memory:** number of keys × size of each key. Set `maxmemory` below the memory of the server.
2. **Select the policy.** `allkeys-lru` for a usual cache. `allkeys-lfu` if scans or one-time reads can push out popular keys. `noeviction` for data that you must not lose.
3. **Set a TTL on each cache key.**
4. **Monitor** the hit ratio and `evicted_keys`.

## Two different mechanisms

- **Expiration:** Redis removes a key when its TTL is complete. Redis finds expired keys when a client reads them, and also with a periodic random sample.
- **Eviction:** Redis removes keys because memory is full. Each command that adds data makes Redis compare its memory use with `maxmemory`. Above that limit, the selected policy (`maxmemory-policy`) decides which keys Redis removes.

## Eviction policies

Each policy name has two parts:

1. Which keys Redis can remove: `allkeys` (all keys) or `volatile` (only keys with a TTL).
2. How Redis selects them: LRU, LFU, LRM, random or TTL.

| Policy | What Redis removes | Use it when |
|---|---|---|
| `noeviction` | Nothing. Commands that add data get an error. Reads continue to operate. | Redis holds data that you must not lose, not cache data. |
| `allkeys-lru` | The key that users read or wrote longest ago (least recently used) | A small part of the keys gets most of the requests. The Redis documentation recommends this policy when you have no reason to select a different one. |
| `allkeys-lfu` | The key with the fewest requests (least frequently used) | The popular keys stay the same for a long time. |
| `allkeys-lrm` | The key that users wrote longest ago (least recently modified) | You want to keep data that users read frequently, but remove data that nobody updates. |
| `allkeys-random` | A random key | All keys get approximately the same number of requests. |
| `volatile-lru`, `volatile-lfu`, `volatile-lrm`, `volatile-random` | The same as the `allkeys` version, but only keys with a TTL | One Redis instance holds cache keys and permanent keys together. Redis recommends two separate instances for this case. |
| `volatile-ttl` | The key with the shortest remaining TTL | Your app gives short TTLs to the keys that it can lose. |

## Important facts

- Without keys that have a TTL, Redis has nothing to remove under a `volatile` policy. It then rejects writes, the same as `noeviction`.
- On a 64-bit system, open-source Redis has no memory limit until you set `maxmemory`. Its default policy is `noeviction`. Thus, when you use open-source Redis as a cache, set `maxmemory` and a policy yourself.
- Managed services, for example Amazon ElastiCache and Google Memorystore, start with `volatile-lru`.
- Redis 8.6 added the two LRM policies. LRM counts only writes, but LRU counts reads and writes.

## How LRU and LFU operate in Redis

- **LRU is approximate.** Each eviction check looks at a small random sample of keys, and removes the key with the oldest access. You can set `maxmemory-samples` to 10 for a result that is almost true LRU. This uses more CPU.
- **LFU uses a counter in each key.** LFU keeps a small probabilistic counter (a Morris counter) for each key. The counter decreases over time, so LFU adapts when different keys become popular.

**LRU compared with LFU:** A batch job reads one million keys one time.

- With LRU, these new keys push out your popular keys.
- With LFU, the popular keys stay, because their counts are higher.

## Monitor

- Monitor the cache hit ratio.
- Monitor the `evicted_keys` count in `INFO stats`.
- If `evicted_keys` increases quickly, the cache is too small, or the policy is wrong.

## Check yourself

<details>
<summary>1. What is the difference between expiration and eviction?</summary>

Expiration removes a key when its TTL ends, also when memory is not full. Eviction removes keys because memory is full, and the policy decides which keys.
</details>

<details>
<summary>2. You use open-source Redis as a cache and set nothing. What occurs when the memory is full?</summary>

On a 64-bit system, there is no memory limit, so Redis grows until the server runs out of memory. Set `maxmemory`, and also a policy, for example `allkeys-lru`. With `maxmemory` and the default policy `noeviction`, writes get an error when the memory is full.
</details>

<details>
<summary>3. A nightly batch job reads millions of keys one time, and the hit ratio falls. Which policy helps?</summary>

`allkeys-lfu`. LRU keeps the keys that the batch job read last. LFU keeps the keys with the most requests, so the popular keys stay.
</details>

<details>
<summary>4. You use `volatile-lru`, but no key has a TTL. What occurs when the memory is full?</summary>

Redis has no key that it can remove. It rejects writes, the same as `noeviction`.
</details>

## Related

- [Caching and caching patterns](cache.md)
- [01. Scale reads](../patterns/01-scale-reads.md)

## Sources

- [Redis documentation: Key eviction](https://redis.io/docs/latest/develop/reference/eviction/)
- [AWS: Database caching strategies using Redis, Evictions](https://docs.aws.amazon.com/whitepapers/latest/database-caching-strategies-using-redis/evictions.html)
- [Google Cloud: Memorystore for Redis Cluster, supported instance configurations](https://docs.cloud.google.com/memorystore/docs/cluster/supported-instance-configurations)
