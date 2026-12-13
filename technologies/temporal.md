# Temporal

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Temporal is a workflow engine for durable execution. It records each step of a workflow in an event history. If a worker crashes, a different worker replays the history and continues from the last completed step.

Use it for [07. Multi-step processes](../patterns/07-multi-step-processes.md): processes with many steps that must continue after a crash.

> **Scope:** This file explains how Temporal operates. The general ideas ([idempotency](../concepts/idempotency.md), retries, workers) are in the generic notes. Read the generic note first, and then the Temporal section.

## Why?

- **Without it:** You build retries, a stalled-job poller, a work-claim lock and compensation yourself. This logic spreads across many services.
- **With it:** You write the full process as one piece of code. Temporal records each step and continues after a crash.
- **Simple idea:** Write the workflow as usual code, and let the engine remember where it stopped.

## When to bring it up?

**Use it when:**

- The process has many steps across services.
- The process must continue after a crash.
- Some steps need compensation ([saga](../patterns/03-contention.md#saga)).
- The process waits for a long time (hours or days), for example for a user action.

**Do not use it when:** The job has one step. A queue and workers are sufficient.

**Alternatives:** Other workflow engines, for example AWS Step Functions. See [07. Multi-step processes](../patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended).

## How to introduce it?

1. **Say why you need a [workflow engine](../patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended):** many steps, crashes, compensation.
2. **Workflows decide, and activities do the work.**
3. **Each activity is [idempotent](../concepts/idempotency.md),** and has a retry policy and timeouts.
4. **Permanent errors are non-retryable,** and they start compensation.
5. **Workflow code is deterministic.** Code changes use versioning.
6. **Task queues let you scale the workers separately.**

## Generic concepts and how Temporal implements them

| Generic concept | Generic note | In Temporal |
|---|---|---|
| Workflow engine (durable execution) | [07. Multi-step processes](../patterns/07-multi-step-processes.md) | Event history and replay |
| Queue and worker pool | [Threads and workers](../concepts/threads-and-workers.md) | Task queues, pollers and slots |
| Crash detection | [Threads and workers](../concepts/threads-and-workers.md#worker-failures) | `StartToClose` and `Heartbeat` timeouts |
| Retry with backoff | [Retries](../concepts/retries.md) | Retry policy on each activity |
| Non-retryable errors | [Retries](../concepts/retries.md#which-errors-to-retry) | Non-retryable application errors, `NonRetryableErrorTypes` |
| Circuit breaker | [Circuit breakers](../concepts/circuit-breakers.md) | Not built in |
| Idempotency key | [Idempotency](../concepts/idempotency.md) | Activities must be idempotent. The key comes from a business ID or the workflow ID. |
| Saga and compensation | [03. Contention](../patterns/03-contention.md#saga) | Workflow code catches the error and runs compensation activities. |
| Rule changes during a process | [07. Multi-step processes](../patterns/07-multi-step-processes.md#rule-changes-during-a-long-process) | Determinism, patching and Worker Versioning |
| (No generic equivalent) | | Sticky execution and the workflow cache |

## Main parts

| Part | What it does |
|---|---|
| Temporal Service | Stores the event history, the timers and the task queues. It does not run your code. |
| Workflow | Your code that decides the sequence of steps. It must be deterministic. |
| Activity | Your code that does the real work: API calls, database writes, payments. It can fail, and Temporal retries it. |
| Worker | A process that you run. It polls task queues, and runs your workflow code and activity code. |
| Task queue | A queue in the Temporal Service. Workers poll it for tasks. |
| Event history | The record of all events of one workflow execution. |

## How a workflow runs

1. A client starts a workflow. The service writes the first event to the history, and puts a workflow task in the task queue.
2. A worker polls the task queue and gets the workflow task.
3. The worker runs the workflow code until the code must wait, for example for an activity or a timer.
4. The worker sends commands to the service, for example "schedule activity ChargeCard".
5. The service records the commands as events, and puts an activity task in the task queue.
6. A worker runs the activity and reports the result. The service records the result and schedules a new workflow task.
7. Steps 2 to 6 repeat until the workflow is complete.

![Temporal: the client starts a workflow, the worker polls for workflow and activity tasks, and the service records each event](../images/technologies/temporal-workflow.svg)

## Task queues

- Workers pull tasks from the queue. The service does not push tasks to workers.
- To get more capacity, add more workers to the same task queue.
- Use different task queues for different resources. Example: a `payments` queue on small servers, and a `video-transcode` queue on GPU servers.
- You can limit the activity rate on a task queue. This protects a slow downstream service.

## Sticky execution and the workflow cache

**Problem:** A worker without state must replay the full history before it can continue a workflow. For a long history, this is slow.

**Solution:**

- Each worker keeps the state of its recent workflows in a cache.
- The service sends the next workflow tasks of that workflow to a queue for that worker only (a sticky queue).
- The worker continues from its cached state. It does not replay the history.
- If the worker does not start the task in 5 seconds (the default), the service stops the sticky behavior for that workflow. A different worker then gets the task from the usual queue, and replays the full history.

**Trade-off:** The cache uses memory. If the cache is full, the worker removes workflows from it, and the next task for those workflows needs a full replay.

| SDK | Default workflow cache size |
|---|---|
| Go | 10,000 |
| Java | 600 |
| Python | 1,000 |
| TypeScript | Dynamic (for example, 2,000 for 4 GiB of memory) |

## Determinism

**Why:** During a replay, the workflow code must make the same commands in the same sequence. If it does not, the replay fails with a nondeterminism error.

| Do not use in workflow code | Use this |
|---|---|
| System time (`time.Now()`, `datetime.now()`) | `workflow.Now()`. On a replay, it gives the time from the history. |
| Random numbers and UUIDs | The random and UUID functions of the SDK |
| Native threads and goroutines | `workflow.Go()`, `workflow.Channel`, `workflow.Selector` (Go SDK) |
| `sleep` | `workflow.Sleep()`. This makes a durable timer in the service. |
| API calls, database queries, configuration reads | An activity. Temporal records its result in the history. |

### Old rule or new rule?

**Question:** A workflow depends on a time condition or a business rule. The rule changes while the workflow runs. Which rule does a new worker use when it replays the workflow?

**Generic part:** Which rule an order in progress must get is a business decision. See [07. Rule changes during a long process](../patterns/07-multi-step-processes.md#rule-changes-during-a-long-process).

**Temporal part:** For the steps that already ran, the worker must make the same decisions as the first run. Thus:

1. **Time:** Use `workflow.Now()`. On a replay, it gives the time from the history, not the current time.
2. **Rules from configuration:** Read the rule in an activity. Temporal records the result, and a replay uses the recorded value.
3. **Rules in code:** Use versioning when you change the code.
   - **Patching** (`GetVersion` in Go, `patched()` in TypeScript and Python): running workflows keep the old code path, and new workflows take the new code path.
   - **Worker Versioning:** Each workflow stays on the worker version that started it. Old workers run old code, and new workers run new code.

## Retries

- Activities have a retry policy by default. Workflows do not.
- Without a custom policy, a failed activity retries until the `ScheduleToClose` timeout, or until the workflow is complete.

**Default retry policy:**

| Field | Default | What it does |
|---|---|---|
| `InitialInterval` | 1 second | The time before the first retry |
| `BackoffCoefficient` | 2.0 | Each wait is 2 times the previous wait. |
| `MaximumInterval` | 100 × `InitialInterval` | The longest wait between two retries |
| `MaximumAttempts` | 0 (no limit) | The maximum number of attempts, including the first one |
| `NonRetryableErrorTypes` | Empty | Error types that Temporal does not retry |

**Activity timeouts:**

| Timeout | What it limits |
|---|---|
| `StartToClose` | The time for one attempt. Temporal uses it to find a worker that crashed. |
| `ScheduleToClose` | The total time for all attempts |
| `ScheduleToStart` | The time that a task can wait in the queue |
| `Heartbeat` | The maximum time between two heartbeats of a long activity. A worker that stops is found quickly. |

You must set `StartToClose` or `ScheduleToClose` on each activity.

### Permanent errors

The generic rule is in [Retries](../concepts/retries.md#which-errors-to-retry). In Temporal:

- Throw a non-retryable application error from the activity. Or, add the error type to `NonRetryableErrorTypes` in the retry policy.
- The workflow code then gets the error. It can run compensation activities ([saga](../patterns/03-contention.md#saga)), or tell the user.

### Long outages

The generic options are in [Circuit breakers](../concepts/circuit-breakers.md). In Temporal:

- **Fast/slow retries:** First, run the activity with a short interval and a small `MaximumAttempts`. If it still fails, the workflow runs it again with a long interval (for example, 5 minutes) and no attempt limit.
- **No built-in circuit breaker:** Use a task queue rate limit or fast/slow retries. Or, keep the breaker state in a shared store that each activity examines.

## The payment window in Temporal

The generic problem and the generic fix are in [Idempotency: The crash window](../concepts/idempotency.md#the-crash-window). In Temporal:

- **What causes the retry:** The activity completes the charge, but the worker crashes before it reports the result. The `StartToClose` timeout (or the `Heartbeat` timeout) expires, and the service retries the activity on a different worker.
- **The key:** Use a business ID (for example, `order_id`), or the workflow ID and the activity ID together. These values are the same for each retry.
- **Do not** make a random key inside the activity. Each retry then makes a new key.
- **If the workflow code makes the key,** use the UUID function of the SDK. Then the key is in the history, and a replay gives the same key.
- **Key lifetime:** Set `ScheduleToClose` shorter than the time that the provider keeps a key. Then no retry occurs after the provider removes the key.

## Workers and threads

The general concepts (processes, threads, CPU-bound and I/O-bound work, worker pools) are in [Threads and workers](../concepts/threads-and-workers.md). This section shows only how a Temporal worker uses them.

**Parts of a worker:**

- **Pollers:** Long-poll connections to the service. A poller gets a task and gives it to a free slot.
- **Slots:** One slot is the capacity to run one task at a time. Workflow tasks, activity tasks and local activities have separate slots.
- **Workflow cache:** Memory for the state of recent workflows (sticky execution).

**Default values:**

| Setting | Go | Java | Python | TypeScript |
|---|---|---|---|---|
| Workflow task slots | 1,000 | 200 | 100 | 40 |
| Activity slots | 1,000 | 200 | 100 | 100 |
| Workflow pollers | 2 | 5 | 5 | 10 |
| Activity pollers | 2 | 5 | 5 | 10 |

**How each SDK runs workflow code:**

- **Go:** Workflow code runs in goroutines that the SDK controls. Only one goroutine of a workflow runs at a time, in a fixed sequence. Do not use the `go` keyword in workflow code.
- **Java:** Workflow code runs on threads from a shared pool (`MaxWorkflowThreadCount`, default 600). Cached workflows also use threads from this pool.
- **Python:** Workflow code runs in an `asyncio` event loop in a sandbox. Synchronous activities need a thread pool executor.

**Rules:**

- Workflow tasks must be short. Do not block a workflow thread. Put slow work in an activity.
- Set the activity slots from the type of work (CPU-bound or I/O-bound). The generic sizing rules are in [Threads and workers](../concepts/threads-and-workers.md#cpu-bound-and-io-bound-work).
- Temporal says that a fixed-size tuner with good values gives better and more predictable performance than a resource-based tuner. Tune the values for your workload. Do not trust the defaults.
- If a worker crashes, its tasks time out. The service then gives them to a different worker.

**Metrics to monitor:**

| Metric | If it is high |
|---|---|
| `temporal_workflow_task_schedule_to_start_latency` | Workflow tasks wait in the queue. Add workers, slots or pollers. |
| `temporal_activity_schedule_to_start_latency` | Activity tasks wait in the queue. Add activity workers or slots. |
| `temporal_worker_task_slots_available` near 0 | All slots are in use. Add slots or workers. |
| `temporal_sticky_cache_total_forced_eviction` | The cache is too small. Workflows replay too frequently. |

## Check yourself

<details>
<summary>1. What is the difference between a workflow and an activity?</summary>

The workflow decides the sequence of steps, and it must be deterministic. The activity does the real work, for example an API call, and Temporal retries it.
</details>

<details>
<summary>2. Why must workflow code not call <code>time.Now()</code> or make a random UUID?</summary>

After a crash, a worker replays the workflow code from the history. The replay must make the same decisions. Use the SDK functions, which give the recorded values.
</details>

<details>
<summary>3. The activity charged the card, but the worker crashed before it reported the result. What occurs, and what protects the customer?</summary>

The `StartToClose` timeout expires, and Temporal retries the activity on a different worker. An idempotency key that stays the same for each retry, for example the `order_id`, prevents a second charge.
</details>

<details>
<summary>4. A declined card must not get a retry. How do you tell Temporal?</summary>

Throw a non-retryable application error, or add the error type to `NonRetryableErrorTypes`. The workflow then gets the error and can run compensation.
</details>

## Related

- [07. Multi-step processes](../patterns/07-multi-step-processes.md)
- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [Idempotency](../concepts/idempotency.md)
- [Retries](../concepts/retries.md)
- [Circuit breakers](../concepts/circuit-breakers.md)
- [Threads and workers](../concepts/threads-and-workers.md)

## Sources

- Video: [Temporal In System Design Interviews](https://www.youtube.com/watch?v=xKgx4XykUp0)
- [Temporal: Retry policies](https://docs.temporal.io/encyclopedia/retry-policies)
- [Temporal: Error handling and retry patterns](https://docs.temporal.io/design-patterns/error-handling-patterns)
- [Temporal: Fast/slow retries](https://docs.temporal.io/design-patterns/fast-slow-retries)
- [Temporal: Sticky execution](https://docs.temporal.io/sticky-execution)
- [Temporal: Worker performance](https://docs.temporal.io/develop/worker-performance)
- [Temporal: Worker tuning quick reference](https://docs.temporal.io/develop/worker-tuning-reference)
- [Temporal: Worker runtime performance tuning](https://docs.temporal.io/develop/worker-performance/runtime-tuning)
- [Temporal: Versioning (Go SDK)](https://docs.temporal.io/develop/go/workflows/versioning)
- [Temporal: Multithreading (Go SDK)](https://docs.temporal.io/develop/go/best-practices/multithreading)
- [Stripe: Idempotent requests](https://docs.stripe.com/api/idempotent_requests)
