# 07. Multi-step processes

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

A process has many steps across services, and each step can fail.

Example: an online order.

| Step | Compensation (undo) if a later step fails |
|---|---|
| 1. Create the order | Cancel the order |
| 2. Charge the card | Refund the card |
| 3. Reserve the inventory | Release the inventory |
| 4. Ship the item | (No undo. This is the last step.) |
| 5. Send the confirmation email | (No undo necessary.) |

If the inventory reservation fails, the compensation steps undo the completed steps in reverse sequence:

```mermaid
flowchart LR
    O[Create the order] --> P[Charge the card]
    P --> R[Reserve the inventory]
    R --> S[Ship the item]
    S --> E[Send the email]
    R -.->|fails| RF[Refund the card]
    RF -.-> CO[Cancel the order]
```

## Why?

- **Without it:** A crash between "charge the card" and "reserve the item" leaves a customer who paid but has no order. Nobody knows about it.
- **With it:** The system records each step. After a failure, it retries the step or undoes the completed steps.
- **Simple idea:** Record the progress of each step, so a crash never leaves a process half complete.

## Option 1: build it yourself

You need these 4 parts:

| Part | Function |
|---|---|
| Retry logic | Retries a failed step with [exponential backoff](../concepts/retries-and-circuit-breakers.md#how-long-to-wait-between-retries). Each step must be [idempotent](../concepts/idempotency.md). |
| Stalled-job poller | Finds jobs that show no progress for N minutes, and starts them again. |
| Work-claim lock | Makes sure that only one worker processes a job at a time. The lock has a TTL, so it is released if the worker stops. |
| Compensation handler | Undoes the completed steps when a later step fails ([saga pattern](03-contention.md#saga)). |

**Problem:** This logic spreads across many services. It is difficult to test, monitor and change.

## Option 2: a workflow engine (recommended)

A workflow engine gives "durable execution". It records the state of each workflow, so the workflow can continue after a crash. The engine replaces the 4 parts of option 1.

| Engine | How you define the workflow |
|---|---|
| Temporal | As usual code. The engine records the state after each step. After a crash, the workflow continues from the last completed step. |
| AWS Step Functions | As a state machine in JSON. AWS manages the state, the retries and the timeouts. |

**Trade-off:** You add and operate a new system. For a process with 2 simple steps, a queue can be sufficient.

**Tool deep dive:** [Temporal](../technologies/temporal.md).

## Decide these points for each step

These questions apply to option 1 and option 2, and to all workflow engines.

| Question | Generic answer | More information |
|---|---|---|
| Can the step run two times without a problem? | Make the step idempotent. Use a key that stays the same for each retry, for example `order_id`. | [Idempotency](../concepts/idempotency.md) |
| How long do you wait between retries, and when do you stop? | Exponential backoff with jitter. Stop after a maximum number of attempts or a total time. | [Retries](../concepts/retries-and-circuit-breakers.md) |
| Which errors must not get a retry? | Permanent errors, for example a declined card. Fail immediately and start compensation. | [Which errors to retry](../concepts/retries-and-circuit-breakers.md#which-errors-to-retry) |
| What if a downstream service stops for a long time? | Slow retries, or a circuit breaker. | [Circuit breaker](../concepts/retries-and-circuit-breakers.md#circuit-breaker) |
| How do you find a worker that crashed? | A timeout or a heartbeat on each step. | [Threads and workers](../concepts/threads-and-workers.md#worker-failures) |
| What if the business rules change while a process runs? | See the next section. | |

## Rule changes during a long process

A process can run for days. During that time, a business rule or the code can change. Example: the refund period changes from 30 days to 14 days.

**Business decision:** Which rule does a process that is in progress get?

- Usually, it gets the rule from its start, because the customer agreed to that rule.
- Read the rule one time at the start of the process. Keep the rule (or its version number) in the process state.
- Do not read the current rule again at each step. The result can change between steps.

**Technical requirement:** The engine must continue old processes with the logic that they started with. Each engine does this in a different way. For Temporal, see [Temporal: Old rule or new rule?](../technologies/temporal.md#old-rule-or-new-rule).

## Interview tip

First, tell the failure cases. Then tell how your design handles each one: [idempotency](../concepts/idempotency.md), retries, permanent errors, crash detection and compensation.

## Related

- [03. Deal with contention](03-contention.md): sagas.
- [05. Manage long-running tasks](05-long-running-tasks.md): queues and workers.
- [Idempotency](../concepts/idempotency.md)
- [Retries and circuit breakers](../concepts/retries-and-circuit-breakers.md)
- [Threads and workers](../concepts/threads-and-workers.md)
- Tool: [Temporal](../technologies/temporal.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- Video: [Temporal In System Design Interviews](https://www.youtube.com/watch?v=xKgx4XykUp0)

---

← Previous: [06. Real-time updates](06-real-time-updates.md) · Next: [08. Proximity search](08-proximity-search.md) →
