# 03. Deal with contention

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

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

**Reservation with a TTL:**

- Hold the item for a short time while the user completes the purchase. Example: hold a ticket for 10 minutes while the user pays.
- If the user does not pay, the hold expires and the ticket becomes available again.
- This prevents a long lock, and it gives the user a good experience.

## Solution across many databases or services

### Distributed lock

- Example: Redis `SET lock:seat42 owner1 NX PX 30000`.
- `NX` sets the key only if it does not exist. `PX 30000` gives the lock a TTL of 30 seconds.
- The TTL releases the lock if its holder fails.

**Problem:** A slow holder can lose the lock (the TTL expires) and still write.
**Fix:** Use a fencing token. Each new lock gets a number that is larger than the previous one. The database rejects a write that has an older number.

### Two-phase commit (2PC)

1. A coordinator tells all participants to prepare.
2. Each participant locks its data and answers "ready".
3. The coordinator tells all participants to commit. All participants commit, or all abort.

**Problem:** 2PC is slow. If the coordinator fails, the participants stay blocked and hold their locks.

### Saga

- A saga is a sequence of local transactions.
- If one step fails, compensation steps undo the previous steps.
- Example: reserve the seat, then charge the card. If the charge fails, release the seat.

**Trade-off:** The result is eventually consistent, not atomic. Other users can see the middle state for a short time.

## Plan to prevent the split write

The best fix is a design where each contended write stays on one shard.

- Example: shard by `event_id`. Then all seats for one event are on the same shard.
- A local transaction on that shard is then sufficient. You do not need 2PC or a saga.

## Decision sequence

1. Can you do the check and the change in one row? Use a conditional write.
2. Is all the data in one database? Use a row lock or optimistic concurrency.
3. Can you change the design so that the data is on one shard? Do that.
4. Must the data stay on different nodes? Use a saga. Use 2PC only if you must have atomic results.

## Interview tip

Start with the one-database solution. Then tell the interviewer when it is not sufficient.

## Related

- [02. Scale writes](02-scale-writes.md): shard keys.
- [07. Multi-step processes](07-multi-step-processes.md): sagas and compensation.
- [CAP and PACELC](../concepts/cap-and-pacelc.md): contended data usually needs consistency.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [02. Scale writes](02-scale-writes.md) · Next: [04. Handle large blobs](04-large-blobs.md) →
