# Threads and workers

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A worker is a process that takes jobs from a queue and runs them. Inside a worker, threads or coroutines run the jobs at the same time. To design and tune workers, you must know how processes, threads and coroutines operate.

## Why?

- **Without it:** You guess the number of workers and threads. Too few wastes capacity. Too many overloads the CPU, the memory or the database.
- **With it:** You size the workers for the type of work, and you know what occurs when a worker crashes.
- **Simple idea:** Work that waits (I/O) needs many threads. Work that computes (CPU) needs approximately one thread for each core.

## Process, thread and coroutine

| Unit | Memory | Cost | If it crashes |
|---|---|---|---|
| Process | Has its own memory | High. Each process uses much memory. | Other processes continue. |
| Thread | Shares the memory of its process | Medium. The operating system schedules it. | The full process can stop. |
| Coroutine (goroutine, async task) | Shares the memory of its process | Low. The language runtime schedules it. You can have thousands. | The full process can stop. |

**Event loop:** One thread runs many coroutines. When a coroutine waits for I/O, the loop runs a different coroutine. Examples: Node.js, Python `asyncio`.

## CPU-bound and I/O-bound work

| Work type | Example | Number of threads |
|---|---|---|
| CPU-bound | Video transcoding, image processing, compression | Approximately the number of CPU cores. More threads only add context switches. |
| I/O-bound | API calls, database queries, file downloads | More than the number of cores, because most threads wait. |

**Formula for I/O-bound work:** threads ≈ cores × (1 + wait time / compute time).
Example: 4 cores, 90 ms wait and 10 ms compute for each request: 4 × (1 + 9) = 40 threads.

**Python note:** In the default CPython build, the GIL lets only one thread run Python code at a time. For CPU-bound work in Python, use processes, not threads.

## Thread pool

- A thread pool makes a fixed number of threads one time, and uses them again for each job.
- New jobs wait in a bounded queue.
- When the queue is full, the pool rejects the job or blocks the caller. This is [backpressure](message-queues.md#backpressure-producers-faster-than-consumers). It prevents an overload.

## Worker pool (system level)

- Each worker process has N slots (threads or coroutines).
- Total capacity = number of workers × slots for each worker.
- **Pull, not push:** A worker takes a new job only when it has a free slot. This gives [backpressure](message-queues.md#backpressure-producers-faster-than-consumers) automatically.
- Scale on queue depth, or on the time that jobs wait in the queue.
- Use different queues and worker pools for different work types. Example: CPU-heavy jobs on large servers, and email jobs on small servers.

## Concurrency problems

| Problem | Cause | Fix |
|---|---|---|
| Race condition | Two threads change the same data at the same time. | A lock, an atomic operation, or one owner for each piece of data |
| Deadlock | Two threads wait for locks that the other thread holds. | Always get locks in the same sequence. Use a lock timeout. |
| Starvation | Some jobs never get a thread, because other jobs use all threads. | Separate pools for different job types. Fair queues. |
| Thread pool exhaustion | All threads wait for a slow downstream service. | Timeouts on each call. A [circuit breaker](retries-and-circuit-breakers.md#circuit-breaker). A separate pool for each downstream service (bulkhead). |

## Worker failures

- **Worker crash during a job:** The queue gives the job to a different worker after a timeout (a lease or a visibility timeout). Thus, each job must be [idempotent](idempotency.md).
- **Graceful shutdown:** Stop taking new jobs. Complete the current jobs. Then stop the process. Use this for deployments.

## Workers that read from a message queue

These topics are in [Message queues](message-queues.md):

- When the worker sends the ack: [Acknowledgement](message-queues.md#acknowledgement)
- Order when many workers read one queue: [Partitions and ordering](message-queues.md#partitions-and-ordering)
- Messages that always fail: [Dead-letter queue](message-queues.md#dead-letter-queue-dlq)
- When to add workers, and when to slow down producers: [Backpressure](message-queues.md#backpressure-producers-faster-than-consumers)

## How tools name these ideas

| Generic idea | [Message queue](message-queues.md) (for example, [Amazon SQS](../technologies/sqs.md)) | Temporal |
|---|---|---|
| Worker takes a job | The consumer receives a message. | A poller gets a task. |
| Capacity of one worker | The number of consumer threads or processes that you run | Slots |
| Lease on a job | Visibility timeout | `StartToClose` and `Heartbeat` timeouts |
| Job that fails too many times | Moves to a DLQ | The retry policy stops. The workflow gets the error. |

For Temporal details, see [Temporal: Workers and threads](../technologies/temporal.md#workers-and-threads).

## Interview tip

When you add workers, tell the interviewer:

1. Is the work CPU-bound or I/O-bound? This decides the slots for each worker.
2. How do you scale the workers? (Queue depth.)
3. What occurs if a worker crashes during a job? (Timeout, retry, [idempotency](idempotency.md).)

## Related

- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [Retries and circuit breakers](retries-and-circuit-breakers.md)
- Tool: [Temporal](../technologies/temporal.md#workers-and-threads)
