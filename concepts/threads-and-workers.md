# Threads and workers

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A worker is a process that takes jobs from a queue and runs them. Inside a worker, threads or coroutines run the jobs at the same time. To design and tune workers, you must know how processes, threads and coroutines operate.

## Why?

- **Without it:** You guess the number of workers and threads. Too few wastes capacity. Too many overloads the CPU, the memory or the database.
- **With it:** You size the workers for the type of work, and you know what occurs when a worker crashes.
- **Simple idea:** Work that waits (I/O) needs many threads. Work that computes (CPU) needs approximately one thread for each core.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| You add a worker pool or queue consumers | "Workers process the uploads." |
| CPU-heavy work | Video transcoding, image processing |
| I/O-heavy work | Calls to slow external APIs |
| The interviewer asks about capacity | "How many workers do you need?" |

## How to introduce it?

1. **Say if the work is CPU-bound or I/O-bound.**
2. **Size the slots for each worker.** Approximately one thread for each core for CPU-bound work. More threads for I/O-bound work (use the formula below).
3. **Calculate the capacity:** workers × slots, compared with the jobs each second that you need. Show the number.
4. **Scale on queue depth,** and use separate pools for different work types.
5. **Tell what occurs when a worker crashes:** a lease timeout, a retry, [idempotency](idempotency.md), graceful shutdown.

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

![CPU-bound and I/O-bound threads: CPU-bound threads keep each core busy, so a fifth thread only waits; I/O-bound threads wait 90% of the time, so 10 threads share one core](../images/concepts/cpu-vs-io.svg)

**Why the formula works:** A thread that waits for I/O does not use the core. While one thread waits, other threads can compute. With 10 ms compute and 90 ms wait, one thread uses the core 10% of the time. Thus, 10 threads keep one core busy.

**The formula gives a start value, not a final value.** The downstream service also has a limit. Example: 40 threads that each hold a database connection need 40 connections. Measure, and then adjust.

**Python note:** In the default CPython build, the GIL lets only one thread run Python code at a time. For CPU-bound work in Python, use processes, not threads.

## Thread pool

- A thread pool makes a fixed number of threads one time, and uses them again for each job.
- New jobs wait in a bounded queue.
- When the queue is full, the pool rejects the job or blocks the caller. This is [backpressure](message-queues.md#backpressure-producers-faster-than-consumers). It prevents an overload.

## Worker pool (system level)

![Worker pool: three worker processes with 4 slots each pull jobs from a queue when they have a free slot](../images/concepts/worker-pool.svg)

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
| Thread pool exhaustion | All threads wait for a slow downstream service. | Timeouts on each call. A [circuit breaker](circuit-breakers.md). A separate pool for each downstream service (bulkhead). |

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

## Check yourself

<details>
<summary>1. A worker transcodes video on an 8-core server. How many threads do you give it, and why?</summary>

Approximately 8. Transcoding is CPU-bound, so each thread uses a core all the time. More threads only add context switches.
</details>

<details>
<summary>2. Each request computes for 20 ms and waits 180 ms for an API. The server has 2 cores. How many threads?</summary>

2 × (1 + 180 / 20) = 2 × 10 = 20 threads. Then check that the API and the database can accept 20 calls at the same time.
</details>

<details>
<summary>3. Why does a worker pull jobs, and not get jobs pushed to it?</summary>

A worker pulls a job only when it has a free slot. Thus, a busy worker never gets more work than it can do. This gives backpressure automatically.
</details>

<details>
<summary>4. All threads of a service wait for one slow downstream service. What are the fixes?</summary>

A timeout on each call, a circuit breaker for the slow service, and a separate thread pool (bulkhead) for each downstream service.
</details>

## Related

- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [Retries](retries.md)
- [Circuit breakers](circuit-breakers.md)
- Tool: [Temporal](../technologies/temporal.md#workers-and-threads)
