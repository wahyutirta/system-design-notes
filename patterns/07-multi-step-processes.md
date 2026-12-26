# 07. Multi-step processes

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 6 of 9: Video** · [Learning path](../README.md#learning-path)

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

![Saga: the order fails at the inventory step, and the card is refunded and the order is cancelled](../images/patterns/saga.svg)

## Why?

- **Without it:** A crash between "charge the card" and "reserve the item" leaves a customer who paid but has no order. Nobody knows about it.
- **With it:** The system records each step. After a failure, it retries the step or undoes the completed steps.
- **Simple idea:** Record the progress of each step, so a crash never leaves a process half complete.

## Option 1: build it yourself

You need these 4 parts:

| Part | Function |
|---|---|
| Retry logic | Retries a failed step with [exponential backoff](../concepts/retries.md#how-long-to-wait-between-retries). Each step must be [idempotent](../concepts/idempotency.md). |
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

**A step can run two times.** A worker can complete a step, and then crash before it reports the result. The engine can then run the step again. Thus, make each step [idempotent](../concepts/idempotency.md#the-crash-window).

- **Temporal:** can run an activity more than one time, so its documentation tells you to make activities idempotent.
- **AWS Step Functions:** a Standard workflow runs each step one time, unless you add a retry. An Express workflow can run more than one time.

## Option 3: event sourcing

![Event sourcing: the order, payment and inventory services do not call each other; each service writes an event to the log, and that event starts the next step](../images/patterns/event-sourcing.svg)

Each step writes an event to a log that only grows, for example "payment completed". The event starts the next step in a different service.

| Pros | Cons |
|---|---|
| The services are separate. They know the events, but not each other. | The full process is difficult to see and to debug, because no single service controls it. |
| The log is an audit trail: a full history of what occurred. | An event can arrive two times, so each step must be idempotent. |

**Use it when:** Many services must react to the same events, or you need a full history. For one process with a clear sequence of steps, option 2 is easier to follow.

**Two ideas in this option:** Event sourcing means that the log is the source of truth, and you can build the current state again from it. See [Streams: Event sourcing](../concepts/streams.md#event-sourcing). When services react to events with no central controller, this is also called **choreography**.

## Decide these points for each step

These questions apply to all the options, and to all workflow engines.

| Question | Generic answer | More information |
|---|---|---|
| Can the step run two times without a problem? | Make the step idempotent. Use a key that stays the same for each retry, for example `order_id`. | [Idempotency](../concepts/idempotency.md) |
| How long do you wait between retries, and when do you stop? | Exponential backoff with jitter. Stop after a maximum number of attempts or a total time. | [Retries](../concepts/retries.md) |
| Which errors must not get a retry? | Permanent errors, for example a declined card. Fail immediately and start compensation. | [Which errors to retry](../concepts/retries.md#which-errors-to-retry) |
| What if a downstream service stops for a long time? | Slow retries, or a circuit breaker. | [Circuit breaker](../concepts/circuit-breakers.md) |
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

1. **List the steps,** and the compensation for each step.
2. **Tell the failure cases:** a step fails for a short time, a step fails permanently, a worker crashes in the middle.
3. **Handle each case:** [idempotency](../concepts/idempotency.md) and retries with backoff for short failures. Compensation for permanent failures. A timeout or a heartbeat for crashes.
4. **Select the tool:** a workflow engine for many steps or long waits. A queue for 1 or 2 simple steps.
5. **Say the cost:** one more system to operate.

**Example answer:** "The order has 4 steps: create the order, charge the card, reserve the stock, and ship. I use Temporal. Each activity is idempotent with the `order_id` as the key. A temporary error gets a retry with backoff. If the stock reservation fails permanently, the workflow refunds the card and cancels the order."

## Check yourself

<details>
<summary>1. The card was charged, but the stock reservation failed permanently. What does a saga do?</summary>

It runs the compensation steps in reverse sequence: refund the card, then cancel the order.
</details>

<details>
<summary>2. What does a workflow engine replace in a do-it-yourself design?</summary>

The retry logic, the stalled-job poller, the work-claim lock and the compensation handler. The engine records the state of each step, so the process continues after a crash.
</details>

<details>
<summary>3. A declined card: do you retry it?</summary>

No. It is a permanent error. Fail the step immediately, and start the compensation.
</details>

<details>
<summary>4. The refund period changes from 30 to 14 days while orders are in progress. Which rule do these orders get?</summary>

Usually the rule from their start, because the customer agreed to it. Read the rule one time at the start, and keep it in the process state.
</details>

## Related

- [03. Deal with contention](03-contention.md): sagas.
- [05. Manage long-running tasks](05-long-running-tasks.md): queues and workers.
- [Idempotency](../concepts/idempotency.md)
- [Retries](../concepts/retries.md)
- [Circuit breakers](../concepts/circuit-breakers.md)
- [Threads and workers](../concepts/threads-and-workers.md)
- Tool: [Temporal](../technologies/temporal.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- [Hello Interview: Common patterns](https://www.hellointerview.com/learn/system-design/in-a-hurry/patterns)
- [Temporal documentation: Activity definition (idempotency)](https://docs.temporal.io/activity-definition)
- [AWS Step Functions documentation: Standard and Express workflows](https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html)
- [Microsoft Azure Architecture Center: Event sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)
- Video: [Temporal In System Design Interviews](https://www.youtube.com/watch?v=xKgx4XykUp0)

---

← Previous: [04. Handle large blobs](04-large-blobs.md) · Next: [06. Real-time updates](06-real-time-updates.md) →
