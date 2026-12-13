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

| Method | How it works | Use it when |
|---|---|---|
| Conditional write | `UPDATE seats SET available = available - 1 WHERE id = 42 AND available > 0;` If 0 rows change, the request failed. | The check and the change are in one row. |
| Row lock (pessimistic) | `SELECT ... FOR UPDATE` in a transaction. Other transactions wait until the lock is released. | Contention is high, or the logic has many steps. |
| Optimistic concurrency | Add a `version` column. `UPDATE ... SET version = 6 WHERE id = 42 AND version = 5;` If 0 rows change, read the row again and retry. | Contention is low, and conflicts are rare. |

Two users try to buy the last seat with a conditional write. The database runs the check and the change as one step, so only one user is successful:

```mermaid
sequenceDiagram
    participant A as User A
    participant B as User B
    participant D as Database
    Note over D: Seat 42, available = 1
    A->>D: UPDATE ... WHERE id = 42 AND available > 0
    D-->>A: 1 row changed, success
    B->>D: UPDATE ... WHERE id = 42 AND available > 0
    D-->>B: 0 rows changed, sold out
    Note over D: Seat 42, available = 0
```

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
