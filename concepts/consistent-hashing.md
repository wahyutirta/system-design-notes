# Consistent hashing

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Consistent hashing is a way to decide which server holds a key, so that few keys move when you add or remove a server.

- Put all hash values on a circle (the **hash ring**).
- Put each server on the ring at `hash(server)`.
- Put each key on the ring at `hash(key)`. The key belongs to the next server clockwise.

When a server joins or leaves, only the keys next to it on the ring move. All other keys stay on their server.

## Why?

### The simple start: hash mod N

For each event, the system must know which database stores it. The simple answer is `database = hash(event_id) mod N`, where N is the number of databases. It is fast, it needs no lookup table, and it spreads the keys equally. It is a good start.

**The problem:** N changes.

- You add a database, so N becomes N + 1.
- A database breaks, and you remove it, so N becomes N - 1.

With a new N, almost every key gets a different result. From 3 to 4 databases, 9 of 12 keys move:

![hash mod N: with 3 servers and then 4 servers, 9 of 12 keys move to a different server](../images/concepts/ch-mod-n.svg)

- For a cache, almost all reads become misses at the same time, and the database behind the cache gets all the load.
- For a database, almost all the data must move to a different server.

### With consistent hashing

- **Without it:** One new or one failed server moves almost all the keys.
- **With it:** One new or one failed server moves only approximately 1/N of the keys.
- **Simple idea:** Put the servers and the keys on a circle. Each key goes to the next server clockwise, so a change moves only the keys near that server.

## When to bring it up?

Bring it up when you design one component that scales across many nodes, and the interviewer asks for a deep dive.

| Signal in the interview | Example |
|---|---|
| A distributed cache | "Cache the sessions on 20 Redis nodes." What occurs when a node fails? |
| A distributed database or shards | "Shard the posts by `user_id`." How do you add shards later? See [Sharding](sharding.md). |
| A CDN or a group of cache servers | Each URL must go to the same cache server, so that the cache hit ratio stays high. |
| Sticky routing in a [load balancer](load-balancing.md) | All requests for one key must go to the server that has its local data. |
| The question "what if you add a node?" | The number of nodes changes over time. |

You do not need a deep explanation for a simple design with one database. Mention it only when the number of nodes can change.

**How much detail?**

- **In most interviews:** Only say that the database does it: it spreads the keys, and moves them when a node joins or leaves. Example: "Cassandra uses consistent hashing, so a new node moves only a small part of the data."
- **If you must design a distributed database, cache or [message broker](message-queues.md) from scratch:** Explain the details: the ring, a new node, a failed node and virtual nodes.

## How to introduce it?

1. **Start with `hash(key) mod N`,** and say its problem: a change of N moves almost all keys.
2. **Draw the ring.** Servers and keys on the ring. Each key goes to the next server clockwise.
3. **Show a change:** a new server takes keys from one neighbor only. A failed server gives its keys to the next server.
4. **Add virtual nodes,** so the keys spread equally, and a failed server's load spreads across many servers.
5. **Say the limit:** consistent hashing does not fix one hot key. See [Sharding: Hot spots](sharding.md#hot-spots).

## How it works

![The hash ring: DB1, DB2 and DB3 on the ring; event 42 goes clockwise to DB2, and event 7 goes clockwise past 0 to DB1](../images/concepts/ch-ring.svg)

1. **Make the ring.** The hash function gives a number from 0 to a maximum value. Bend that range into a circle: after the maximum value comes 0 again.
2. **Place the servers.** Hash the name or the address of each server, and put it at that position.
3. **Place the keys.** Hash each key, for example the event ID, and put it at that position.
4. **Find the owner.** Go clockwise from the key. The first server that you meet owns the key.

**In code:** Keep the server positions in a sorted list. To find the owner of a key, search the list for the first position after `hash(key)` (a binary search, O(log n)). If there is none, take the first server in the list.

## Add a server

![Add a database: DB4 joins between DB1 and DB2, and only the keys between DB1 and DB4 move to DB4](../images/concepts/ch-add-node.svg)

The new server takes only the keys between it and the previous server on the ring. Before, those keys belonged to the next server. All other keys stay.

## Remove a server

![Remove a database: DB2 fails, and all its keys move to DB3, the next database clockwise](../images/concepts/ch-remove-node.svg)

The keys of the removed server go to the next server clockwise. All other keys stay.

**Problem:** All the keys of the removed server go to one neighbor. That neighbor suddenly has 2 times more load. Also, with few servers, the arcs of the ring have different sizes, so some servers own many more keys than others.

## Virtual nodes

![Virtual nodes: each database is on the ring 3 times; when DB2 fails, its keys go to DB3 and to DB1](../images/concepts/ch-virtual-nodes.svg)

Put each server on the ring many times, for example 100 positions for each server. Hash `DB1-0`, `DB1-1` and so on, to get the positions. The positions of the servers alternate around the ring.

| Advantage | How virtual nodes give it |
|---|---|
| Equal spread | Many small arcs average out. Each server owns approximately the same share of the keys. |
| Shared load after a failure | The keys of a failed server go to many different neighbors, not to one. |
| Servers with different sizes | Give a bigger server more positions, so it gets more keys. |

**Cost:** More positions use more memory in the ring table, and a lookup searches a larger list. This is usually small.

## Replication on the ring

To keep copies, store each key on the next R different servers clockwise, not only on the first one. Example: with R = 3, the key goes to its owner and to the next 2 different servers. If the owner fails, the next server already has the key. With virtual nodes, skip positions of a server that already has a copy.

## Limits

Virtual nodes make the data approximately equal on each server, but not the traffic.

| Limit | What to do |
|---|---|
| One hot key still goes to one server. | Copies of the key, a key suffix or a dedicated server. See [Sharding: Hot spots](sharding.md#hot-spots). |
| The keys still move. Approximately 1/N is less, but the data must still be copied. | Copy the data in the background before the new server takes traffic. See [Sharding: Add shards](sharding.md#add-shards-rebalancing). |
| All clients must have the same ring. | Keep the ring in one place that all clients read, for example a configuration service. |

## Other methods with the same goal

| Method | How it works | Example |
|---|---|---|
| Hash slots | A fixed number of slots: `slot = hash(key) mod 16384`. A table maps each slot to a server. To add a server, move some slots to it. | Redis Cluster |
| Key ranges with a routing table | Split the key range into partitions. Split a partition when it becomes too big or too busy. A metadata service knows where each partition is. | Amazon DynamoDB |
| Rendezvous hashing | For each key, calculate a score for each server. The server with the highest score owns the key. | Some load balancers and caches |

These methods also move only a small part of the keys. Hash slots and routing tables need a table, but they give more control over which keys move.

## How tools do this

| Tool | What it uses |
|---|---|
| Apache Cassandra | Consistent hashing on a token ring, with virtual nodes (vnodes) |
| Amazon Dynamo (the 2007 paper) | Consistent hashing with virtual nodes. The DynamoDB service is different: see the table above. |
| CDNs and web caches | Consistent hashing was first designed to spread web content across cache servers (Karger and others, 1997). |
| Envoy (load balancer) | Ring hash and Maglev, two forms of consistent hashing. See [Load balancing: How tools do this](load-balancing.md#how-tools-do-this). |
| NGINX (load balancer) | `hash` with the `consistent` option |
| Redis Cluster | Not consistent hashing. It uses 16,384 hash slots. |

## Check yourself

<details>
<summary>1. You have 3 cache servers with <code>hash(key) mod 3</code>, and you add a fourth. What occurs?</summary>

Most keys get a different server: in the example, 9 of 12 keys move. Almost all reads become cache misses at the same time, and the database gets all the load.
</details>

<details>
<summary>2. On the ring, how do you find the server that owns a key?</summary>

Hash the key, and go clockwise from that position. The first server that you meet owns the key. In code, use a binary search on the sorted list of server positions.
</details>

<details>
<summary>3. A server fails. Which keys move, and where?</summary>

Only the keys of the failed server move. Without virtual nodes, they all go to the next server clockwise, so that server gets 2 times more load.
</details>

<details>
<summary>4. What do virtual nodes fix?</summary>

The keys spread more equally, and the keys of a failed server go to many servers, not to one. A bigger server can also get more positions.
</details>

<details>
<summary>5. Does consistent hashing fix a celebrity key that gets 1 million reads each second?</summary>

No. One key always goes to one server. Use copies of the key, a key suffix, a dedicated server or a cache.
</details>

## Related

- [Sharding](sharding.md)
- [Load balancing](load-balancing.md)
- [Caching and caching patterns](cache.md)
- [Replication](replication.md)
- [02. Scale writes](../patterns/02-scale-writes.md)

## Sources

- Video: [Consistent Hashing: Easy Explanation for System Design Interviews](https://www.youtube.com/watch?v=vccwdhfqIrI)
- Karger, Lehman, Leighton, Panigrahy, Levine and Lewin: "Consistent hashing and random trees: distributed caching protocols for relieving hot spots on the World Wide Web", ACM STOC 1997. The Dynamo paper cites it as reference [10].
- [Amazon Dynamo paper (SOSP 2007)](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf)
- [Apache Cassandra documentation: Dynamo (consistent hashing and virtual nodes)](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html)
- [Redis Cluster specification: hash slots](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/)
- [Hello Interview: Consistent hashing](https://www.hellointerview.com/learn/system-design/core-concepts/consistent-hashing)
- [Amazon DynamoDB paper (USENIX ATC 2022)](https://www.usenix.org/conference/atc22/presentation/elhemali)
