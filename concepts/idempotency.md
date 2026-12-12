# Idempotency

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

An operation is idempotent when two or more runs give the same result as one run.

- `SET balance = 100` is idempotent. Each run gives the same result.
- `balance = balance + 10` is not idempotent. Each run adds 10 again.

## Why you need it

Retries are necessary in distributed systems, and retries cause duplicate operations:

- A client sends a request again after a timeout, but the first request was successful.
- A queue delivers a message again after a worker stops. Most queues give "at-least-once" delivery.
- A workflow engine runs a step again after a crash.

Without idempotency, a retry can charge a card two times or send two emails.

## How to make an operation idempotent

| Method | How it works | Example |
|---|---|---|
| Idempotency key | The client sends a unique key with each request. The server stores the key and the result. If the same key comes again, the server returns the stored result. | Payment APIs |
| Unique constraint | The database rejects a second row with the same key. | `UNIQUE (order_id)` in a `payments` table |
| Conditional write | The write occurs only if the data is in the expected state. | `UPDATE orders SET status = 'paid' WHERE id = 7 AND status = 'pending'` |
| Absolute values | Write the final value, not a change to the value. | `SET count = 42`, not `count = count + 1` |

## Interview tip

When you add a retry, a queue or a workflow, tell the interviewer how each step stays idempotent.

## Related

- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [07. Multi-step processes](../patterns/07-multi-step-processes.md)
- [03. Deal with contention](../patterns/03-contention.md): conditional writes.
