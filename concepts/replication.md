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

| Mode | How it works | Trade-off |
|---|---|---|
| Synchronous | The primary waits until the replica confirms each write. | The replica has no stale data, but writes are slower. If the replica stops, writes stop. |
| Asynchronous | The primary confirms the write immediately, and sends it to the replicas after that. | Writes are fast, but replication lag occurs. If the primary fails, the latest writes can be lost. |
| Semi-synchronous | The primary waits for one replica only, not all replicas. | A balance between the two modes above. |

Most read replica setups use asynchronous replication.

## Replication topologies

| Topology | How it works | Example |
|---|---|---|
| Single leader | One primary gets all writes. Replicas serve reads. | PostgreSQL, MySQL |
| Multi-leader | Many nodes accept writes. They send their writes to each other. | Systems in many regions. Conflicts can occur, and you must resolve them. See [Real-time collaboration](real-time-collaboration.md) for merge methods. |
| Leaderless | The client writes to many nodes and reads from many nodes. | Cassandra, DynamoDB |

**Leaderless quorum:** With N copies, a write goes to W nodes and a read goes to R nodes. If `W + R > N`, each read includes at least one node with the latest write.

## Problems from replication lag

With asynchronous replication, a read can go to a replica before the write gets there:

```mermaid
sequenceDiagram
    participant U as User
    participant P as Primary
    participant R as Replica
    U->>P: Write, name = Ann
    P-->>U: OK
    U->>R: Read the name
    R-->>U: The old name, stale
    P->>R: Send the write
    Note over R: Now the replica has name = Ann
```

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
