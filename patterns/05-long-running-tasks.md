# 05. Manage long-running tasks

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

Some tasks take from seconds to hours. An HTTP request must not wait for them.

Examples:

- Video transcoding
- Large report generation
- Email to many users. One job creates many small jobs (fan-out).

## Why?

- **Without it:** The user waits until the request times out. If a server crashes, the work is lost.
- **With it:** The API answers immediately with a job ID. Workers do the work at their own speed, and you scale them separately.
- **Simple idea:** Accept the work now, do it later, and tell the user when it is complete.

## Rule: stay synchronous when you can

If the task is complete in less than approximately 1 second, keep it synchronous. An async design adds a queue, workers, status storage and more failure modes.

## Solution: a queue and a worker pool

1. The API puts a job message in a queue.
2. The API immediately returns a job ID (HTTP `202 Accepted`).
3. A pool of workers reads jobs from the queue.
4. The workers write the result and the job status to a database.
5. The client gets the status through polling, SSE or a webhook. See [06. Real-time updates](06-real-time-updates.md).

**Job status values:** `pending` → `running` → `done` or `failed`.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant Q as Queue
    participant W as Worker
    participant D as Database
    C->>A: Start the job
    A->>D: Save the job, status pending
    A->>Q: Job message
    A-->>C: 202 Accepted, job ID
    Q->>W: Job message
    W->>D: Status running
    Note over W: Do the slow work
    W->>D: Result, status done
    C->>A: Get the status
    A-->>C: Status done, result
```

### Why this design is good

- You can scale the API and the workers separately.
- Video workers need much CPU or GPU, but API servers need little.
- Scale the workers on queue depth. If the queue becomes longer, add workers.

### Failures

| Failure | What occurs | What you must do |
|---|---|---|
| A worker stops during a job | The queue makes the message visible again after a timeout (for example, the [SQS](../technologies/sqs.md) visibility timeout). Another worker then takes it. | Make each job [idempotent](../concepts/idempotency.md). Two runs must give the same result as one run. |
| A job fails again and again | The job uses worker time and blocks other jobs. | After N failures, move the message to a [dead-letter queue](../concepts/message-queues.md#dead-letter-queue-dlq) (DLQ). Examine it later. |
| A job takes longer than the queue timeout | A second worker takes the same job. | Extend the timeout while the worker operates (a heartbeat). |

## Interview tip

First, tell why the task cannot be synchronous (it takes too long). Then draw the queue and the workers, and tell how the client gets the result.

## Related

- [04. Handle large blobs](04-large-blobs.md): the upload starts the job.
- [06. Real-time updates](06-real-time-updates.md): send the job status to the client.
- [07. Multi-step processes](07-multi-step-processes.md): jobs with many steps.
- [Idempotency](../concepts/idempotency.md)
- [Message queues](../concepts/message-queues.md): acks, delivery guarantees, ordering, backpressure and DLQs.
- [Threads and workers](../concepts/threads-and-workers.md): how many slots each worker needs.
- [Retries and circuit breakers](../concepts/retries-and-circuit-breakers.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [04. Handle large blobs](04-large-blobs.md) · Next: [06. Real-time updates](06-real-time-updates.md) →
