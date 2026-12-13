# Replication

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Replication keeps a copy of the same data on more than one node. It gives more read capacity, and it keeps the data available when one node fails.

## Why?

- **Without it:** One server holds all the data. If it fails, the data is not available or is lost, and all reads go to that one server.
- **With it:** Copies on other servers serve reads, and one of them takes over when the primary fails.
- **Simple idea:** Never keep only one copy of important data. The cost is that a copy can be behind the primary.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Read-heavy load | Reads are more than one database server can serve. |
| High availability | "The system must continue if one database server fails." |
| Users in many regions | Users in Asia and in Europe need fast reads. |
| Durability | The data must not be lost if one server or disk fails. |

## How to introduce it?

1. **Say the topology.** For most systems: one primary and N read replicas (single leader).
2. **Say the replication mode.** Asynchronous for most data. Synchronous or semi-synchronous for data that you must not lose.
3. **Say how reads go to the replicas,** and how you handle replication lag (read-your-writes, monotonic reads).
4. **Say what occurs when the primary fails.** A replica becomes the primary. With asynchronous replication, the latest writes can be lost.

## Replication modes

### Synchronous

![Synchronous replication: the client waits until both replicas confirm the write](../images/concepts/replication-sync.svg)

The primary waits until the replica confirms each write.

| Pros | Cons |
|---|---|
| The replica has no stale data. | Writes are slower. |
| No write is lost if the primary fails. | If the replica stops, writes stop. |

**Use it when:** Stale data or a lost write is not acceptable, and the replica is near the primary.

### Asynchronous

![Asynchronous replication: the primary answers immediately; replica 2 still has the old value](../images/concepts/replication-async.svg)

The primary confirms the write immediately, and sends it to the replicas after that.

| Pros | Cons |
|---|---|
| Writes are fast. | Replication lag occurs, so reads from a replica can be stale. |
| A slow or stopped replica does not stop the writes. | If the primary fails, the latest writes can be lost. |

**Use it when:** Read replicas for scaling reads.

### Semi-synchronous

![Semi-synchronous replication: the primary answers after one replica confirms](../images/concepts/replication-semi-sync.svg)

The primary waits for one replica only, not all replicas.

| Pros | Cons |
|---|---|
| A balance between the two modes above. | Writes are slower than asynchronous. |
| Each write is on at least two servers before the client gets OK. | The other replicas can still be stale. |

**Use it when:** You want no lost writes after a failover, but not the latency of fully synchronous replication.

Most read replica setups use asynchronous replication.

## Replication topologies

### Single leader

![Single leader: the clients write to the primary, which copies to three replicas that serve reads](../images/concepts/single-leader.svg)

One primary gets all writes. Replicas serve reads.

| Pros | Cons |
|---|---|
| Simple. No write conflicts. | All writes go to one node, so the primary limits the write throughput. |
|  | Failover is necessary when the primary fails. |

**Use it when:** Most systems. Start here. Example: PostgreSQL, MySQL.

### Multi-leader

![Multi-leader: a leader in Europe and a leader in Asia accept writes and send them to each other](../images/concepts/multi-leader.svg)

Many nodes accept writes. They send their writes to each other.

| Pros | Cons |
|---|---|
| Fast writes in each region. | Conflicts can occur, and you must resolve them. See [Real-time collaboration](real-time-collaboration.md) for merge methods. |
| A region can continue alone when the network between regions fails. |  |

**Use it when:** Systems in many regions.

### Leaderless

![Leaderless quorum: the client writes to 2 of 3 nodes and reads from 2 of 3 nodes](../images/concepts/leaderless.svg)

The client writes to many nodes and reads from many nodes.

| Pros | Cons |
|---|---|
| No failover: any node can take a write. | Reads and writes go to many nodes. |
| High availability for writes. | Conflicts are possible, and you must resolve them. |

**Use it when:** High write availability matters more than simple consistency. Example: Cassandra, DynamoDB.

**Leaderless quorum:** With N copies, a write goes to W nodes and a read goes to R nodes. If `W + R > N`, each read includes at least one node with the latest write.

## Problems from replication lag

With asynchronous replication, a read can go to a replica before the write gets there.

![Replication lag: the user reads a replica before the write arrives, and sees the old name](../images/concepts/replication-lag.svg)

| Problem | Cause | Fix |
|---|---|---|
| A user does not see a change that they just made | The read goes to a replica that does not have the write yet. | **Read-your-writes:** After a user writes, send the reads from that user to the primary for a short time. |
| A user sees new data, and then old data | Two reads go to two replicas with different lag. | **Monotonic reads:** Send all reads from one user to the same replica. |

## Failover

When the primary fails, the system promotes a replica to primary.

- With asynchronous replication, the new primary can lack the latest writes. These writes are lost.
- **Split brain:** Two nodes think that they are the primary, and both accept writes. Fix: use a fencing token, or let a consensus system (for example, etcd or ZooKeeper) select the primary.

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [CAP and PACELC](cap-and-pacelc.md)
