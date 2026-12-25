# 03. Deal with contention

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 8 of 9: Other problems** · [Learning path](../README.md#learning-path)

## Problem

Many users change the same data at the same time. Without control, two users can buy the same item.

Examples:

- The last ticket for a concert
- An auction bid
- A seat on a flight
- The stock count of a product

## Why?

- **Without it:** Two users buy the last ticket, and the system sells it two times. Or, the stock count becomes negative.
- **With it:** Only one of the two changes is successful. The other user gets a clear "sold out" message.
- **Simple idea:** When many users change the same item, make the check and the change one atomic step.

## Solution in one database

Start here. Use a distributed solution only when the data must be on different nodes.

### Conditional write

![Conditional write: two users update the last seat, and only the first update changes a row](../images/patterns/conditional-write.svg)

`UPDATE seats SET available = available - 1 WHERE id = 42 AND available > 0;` If 0 rows change, the request failed.

| Pros | Cons |
|---|---|
| One statement. No lock stays open. | It works only when the check and the change are in one row. |
| Very fast. |  |

**Use it when:** The check and the change are in one row.

### Row lock (pessimistic)

![Row lock: user B waits until user A commits](../images/patterns/row-lock.svg)

`SELECT ... FOR UPDATE` in a transaction. Other transactions wait until the lock is released.

| Pros | Cons |
|---|---|
| Works for logic with many steps. | Other users wait, so throughput is lower. |
| No retries: each user waits for their turn. | Two transactions can wait for each other (deadlock). |

**Use it when:** Contention is high, or the logic has many steps.

### Optimistic concurrency

![Optimistic concurrency: both users read version 5, and only the first update with version 5 succeeds](../images/patterns/optimistic-concurrency.svg)

Add a `version` column. `UPDATE ... SET version = 6 WHERE id = 42 AND version = 5;` If 0 rows change, read the row again and retry.

| Pros | Cons |
|---|---|
| No locks, and nobody waits. | With many conflicts, users retry again and again. |
| Fast when conflicts are rare. |  |

**Use it when:** Contention is low, and conflicts are rare.

### Reservation with a TTL

This is not a different lock. It is a way to keep a lock short when the user needs time.

- Hold the item for a short time while the user completes the purchase. Example: hold a ticket for 10 minutes while the user pays.
- If the user does not pay, the hold expires and the ticket becomes available again.
- This prevents a long lock, and it gives the user a good experience.

## Solution across many databases or services

### Distributed lock

A lock that many servers share, in a separate lock service.

- Example: Redis `SET lock:seat42 owner1 NX PX 30000`.
- `NX` sets the key only if it does not exist. `PX 30000` gives the lock a TTL of 30 seconds.
- The TTL releases the lock if its holder fails.

**Problem:** A slow holder can lose the lock and still write. Example: client 1 gets the lock, and then stops for 40 seconds (a long garbage-collection pause). The TTL expires, and client 2 gets the lock. Then client 1 continues, and writes. Now two clients write at the same time.

**Fix: a fencing token.**

![Fencing token: client 1 pauses and its lock expires; client 2 writes with token 34; the late write of client 1 with token 33 is rejected](../images/patterns/fencing-token.svg)

1. Each time a client gets the lock, the lock service gives it a token. The token is larger than all previous tokens.
2. The client sends the token with each write.
3. The storage remembers the highest token that it saw. It rejects a write with a smaller token.

Two conditions:

- **The token must come from a counter that only increases.** A Redis `SET NX` lock does not give one. Its value is a string that the client selects, usually a random string. Use a lock service with a counter, for example the ZooKeeper `zxid` or the etcd revision.
- **The storage must check the token.** The lock alone cannot stop the late write.

### Two-phase commit (2PC)

1. A coordinator tells all participants to prepare.
2. Each participant locks its data and answers "ready".
3. The coordinator tells all participants to commit. All participants commit, or all abort.

![2PC: both participants answer ready and lock their data; the coordinator crashes before commit, and the participants wait with their locks](../images/patterns/two-phase-commit.svg)

**Problem:** 2PC is slow, because each transaction needs two round trips and holds locks between them. If the coordinator fails after "ready", the participants cannot decide alone. They stay blocked and hold their locks until the coordinator recovers.

### Saga

- A saga is a sequence of local transactions.
- If one step fails, compensation steps undo the previous steps.
- Example: reserve the seat, then charge the card. If the charge fails, release the seat.

**Trade-off:** The result is eventually consistent, not atomic. Other users can see the middle state for a short time.

## Plan to prevent the split write

The best fix is a design where each contended write stays on one [shard](../concepts/sharding.md).

- Example: shard by `event_id`. Then all seats for one event are on the same shard.
- A local transaction on that shard is then sufficient. You do not need 2PC or a saga.

## Decision sequence

![How to deal with contention: four yes/no questions; the first yes decides, and the default is a saga](../images/patterns/contention-choose.svg)

1. Can you do the check and the change in one row? Use a conditional write.
2. Is all the data in one database? Use a row lock or optimistic concurrency.
3. Can you change the design so that the data is on one shard? Do that.
4. Must the data stay on different nodes? Use a saga. Use 2PC only if you must have atomic results.

## Interview tip

1. **Name the contended item,** for example "the last seat of an event", and say the bad result: a double sale.
2. **Start in one database.** A conditional write if the check is in one row. Else a row lock or optimistic concurrency.
3. **Select between pessimistic and optimistic** from the contention level: many users on the same item, or few.
4. **Add a reservation with a TTL** if the user needs time, for example to pay.
5. **Keep contended data on one shard.** Use a saga or 2PC only if the data must stay on different nodes.

**Example answer:** "Many users try to book the last seats of a concert. I shard by `event_id`, so all seats of one event are in one database. A conditional update books the seat only if it is still available. Then I hold the seat for 10 minutes while the user pays. If the payment fails, the hold expires."

## Check yourself

<details>
<summary>1. Two users read stock = 1, and both write stock = 0. What went wrong, and what is the simplest fix?</summary>

The check and the change were two separate steps (read, then write). Use one conditional write: `UPDATE ... SET stock = stock - 1 WHERE id = 7 AND stock > 0`. If 0 rows change, the item is sold out.
</details>

<details>
<summary>2. When do you select a row lock, and when optimistic concurrency?</summary>

A row lock when contention is high: users wait in turn, and nobody retries. Optimistic concurrency when conflicts are rare: nobody waits, and a rare conflict costs one retry.
</details>

<details>
<summary>3. A client holds a Redis lock, pauses for 40 seconds, and then writes. Why is this dangerous, and what fixes it?</summary>

The lock expired during the pause, so a second client can hold it and write too. A fencing token from a counter that only increases fixes it. The storage rejects the write with the older token.
</details>

<details>
<summary>4. Why is 2PC rarely the first choice?</summary>

It is slow, and it holds locks during two round trips. If the coordinator fails, the participants stay blocked with their locks. Prefer one shard, or a saga.
</details>

## Related

- [02. Scale writes](02-scale-writes.md): shard keys.
- [07. Multi-step processes](07-multi-step-processes.md): sagas and compensation.
- [CAP and PACELC](../concepts/cap-and-pacelc.md): contended data usually needs consistency.
- [Replication](../concepts/replication.md#prevent-split-brain): fencing tokens during failover.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- [Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html)

---

← Previous: [06. Real-time updates](06-real-time-updates.md) · Next: [08. Proximity search](08-proximity-search.md) →
