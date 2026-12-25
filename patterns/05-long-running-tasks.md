# 05. Manage long-running tasks

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 5 of 9: Background work** · [Learning path](../README.md#learning-path)

## Problem

Some tasks take from seconds to hours. An [HTTP](../concepts/http.md) request must not wait for them.

Examples:

- Video transcoding
- Large report generation
- Email to many users. One job creates many small jobs ([fan-out](../concepts/fan-out.md)).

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

![The API saves the job and answers immediately; a worker does the slow work later](../images/patterns/async-job.svg)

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

1. **Tell why the task cannot be synchronous:** it takes too long, or it needs special servers (GPU).
2. **Draw the API, the queue, the workers and the job status table.** The API returns `202 Accepted` and a job ID.
3. **Tell how the client gets the result:** polling, SSE or a webhook.
4. **Size and scale the workers.** Use a separate pool for each work type, and scale on queue depth.
5. **Handle the failures:** an idempotent job, a heartbeat for long jobs, and a DLQ after N attempts.

**Example answer:** "A transcode takes minutes. Thus, the API only saves a job with `status = pending`. Then it puts a message in SQS and returns the job ID. GPU workers take the jobs. Each job is idempotent, because SQS can deliver a message two times. After 5 failed attempts, the message goes to a DLQ. The client polls the status every 5 seconds."

## Check yourself

<details>
<summary>1. A task takes 300 ms. Do you add a queue?</summary>

Usually not. A task of less than approximately 1 second can stay synchronous. A queue adds workers, status storage and more failure modes.
</details>

<details>
<summary>2. A worker crashes in the middle of a job. What occurs to the job?</summary>

The worker sent no ack, so the queue makes the message visible again after a timeout. Another worker runs the job. Thus, the job must be idempotent.
</details>

<details>
<summary>3. A job takes 20 minutes, but the queue timeout is 5 minutes. What goes wrong, and what is the fix?</summary>

After 5 minutes, a second worker takes the same job, so it runs two times. The worker must extend the timeout while it works (a heartbeat).
</details>

<details>
<summary>4. When do you add more workers?</summary>

When the queue depth, or the time that jobs wait in the queue, increases. Also check that the database behind the workers can accept the extra load.
</details>

## Related

- [04. Handle large blobs](04-large-blobs.md): the upload starts the job.
- [06. Real-time updates](06-real-time-updates.md): send the job status to the client.
- [07. Multi-step processes](07-multi-step-processes.md): jobs with many steps.
- [Idempotency](../concepts/idempotency.md)
- [Message queues](../concepts/message-queues.md): acks, delivery guarantees, ordering, backpressure and DLQs.
- [Threads and workers](../concepts/threads-and-workers.md): how many slots each worker needs.
- [Retries](../concepts/retries.md)
- [Circuit breakers](../concepts/circuit-breakers.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [02. Scale writes](02-scale-writes.md) · Next: [04. Handle large blobs](04-large-blobs.md) →
