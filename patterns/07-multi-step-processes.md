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

## Option 1: build it yourself

You need these 4 parts:

| Part | Function |
|---|---|
| Retry logic | Retries a failed step with exponential backoff. Each step must be [idempotent](../concepts/idempotency.md). |
| Stalled-job poller | Finds jobs that show no progress for N minutes, and starts them again. |
| Work-claim lock | Makes sure that only one worker processes a job at a time. The lock has a TTL, so it is released if the worker stops. |
| Compensation handler | Undoes the completed steps when a later step fails (saga pattern). |

**Problem:** This logic spreads across many services. It is difficult to test, monitor and change.

## Option 2: a workflow engine (recommended)

A workflow engine gives "durable execution". It records the state of each workflow, so the workflow can continue after a crash.

- **Temporal:** You write the workflow as usual code. Temporal records the state after each step. After a crash, the workflow continues from the last completed step.
- **AWS Step Functions:** You define the workflow as a state machine in JSON. AWS manages the state, the retries and the timeouts.

**Trade-off:** You add and operate a new system. For a process with 2 simple steps, a queue can be sufficient.

## Interview tip

First, tell the failure cases. Then tell how the workflow engine handles each one.

## Related

- [03. Deal with contention](03-contention.md): sagas.
- [05. Manage long-running tasks](05-long-running-tasks.md): queues and workers.
- [Idempotency](../concepts/idempotency.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [06. Real-time updates](06-real-time-updates.md) · Next: [08. Proximity search](08-proximity-search.md) →
