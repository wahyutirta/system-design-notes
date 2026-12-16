# Retries

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A retry sends a failed request again. Many failures in a distributed system are short: a timeout, a lost packet, a server that restarts. A retry hides these short failures from the user.

A retry is not free. Each retry adds load to a service that already has a problem. Thus, a retry needs three rules: which errors to retry, how long to wait, and when to stop.

For long outages, a retry is the wrong tool. Use a [circuit breaker](circuit-breakers.md).

## Why?

- **Without it:** One short network error fails the user request, also when the next attempt is successful.
- **With it:** Short failures recover automatically, and the user does not see them.
- **Simple idea:** Retry only temporary errors, wait longer after each attempt, and stop at a limit.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Calls to other services over the network | Microservices, databases, caches |
| Third-party APIs | Payment providers, email providers |
| Queues and workflows | A worker fails, and the job must run again. |
| Strict availability | "A short failure must not fail the user request." |
| The interviewer asks about failures | "What if the call to the payment provider times out?" |

## How to introduce it?

1. **Classify the errors.** Retry temporary errors. Fail immediately on permanent errors.
2. **Set a timeout on each attempt,** and a total time limit for all attempts.
3. **Set the backoff:** exponential backoff with jitter, and a maximum interval.
4. **Set the stop rule,** and what occurs after the last attempt: a [DLQ](message-queues.md#dead-letter-queue-dlq), compensation or an alert.
5. **Make each retried operation [idempotent](idempotency.md).** A retry after a timeout can run the operation two times.
6. **Prevent a retry storm:** retry at one layer only (the layer directly above the failing service), and use a retry budget. For long outages, add a [circuit breaker](circuit-breakers.md).

## Which errors to retry

| Error type | Examples | Retry? |
|---|---|---|
| Temporary | Timeout, HTTP `503`, HTTP `429` (see [HTTP status codes](http.md#status-codes)), connection reset | Yes, with backoff |
| Permanent | HTTP `400` (validation), `401`, `403`, `404`, card declined | No. Fail immediately. |
| Unknown result | A timeout after the server got the request. The operation can be complete. | Only with an [idempotency key](idempotency.md), or after you examine the status. |

**Why the unknown result is dangerous:** A timeout does not tell you if the server did the work. Example: the payment provider charged the card, but the response was lost. A retry without an idempotency key charges the card again. See [Idempotency: The crash window](idempotency.md#the-crash-window).

## Timeouts

A retry starts only after a failure. A slow call without a timeout never fails, so it never gets a retry. It only holds a thread.

- **Timeout for each attempt:** Set it a little above the normal response time of the service. Example: the service usually answers in 200 ms, so stop the attempt after 1 second.
- **Total time limit (deadline):** All attempts together must finish before the caller stops waiting. Example: the user request has 3 seconds, so the retries must stop before 3 seconds.
- **Pass the deadline on.** When service A calls service B, A tells B how much time remains. B does not continue work that A no longer waits for.

## How long to wait between retries

- **Exponential backoff:** Each wait is longer than the previous wait. Example: 1 s, 2 s, 4 s, 8 s.
- **Maximum interval:** Set a limit for the wait, for example 60 seconds.
- **Jitter:** Add a random part to each wait. Then many clients do not retry at the same time.
- **Retry-After:** If the server sends a `Retry-After` header (with `429` or `503`), wait that time.

![Exponential backoff: each wait doubles up to a maximum, and jitter adds a random part](../images/concepts/backoff.svg)

**Why jitter is necessary:** A service fails at 10:00:00, and 1,000 clients get an error at the same time. Without jitter, all 1,000 clients retry at 10:00:01, then all at 10:00:03. Each retry is a new peak. With jitter, the retries spread across the full wait time.

## When to stop

- Stop after a maximum number of attempts, or after the total time limit.
- After the last attempt, do one of these:
  - Move the job to a [dead-letter queue](message-queues.md#dead-letter-queue-dlq) (DLQ).
  - Run compensation steps ([saga](../patterns/03-contention.md#saga)).
  - Send an alert to a person.
  - Return an error to the user, with a clear message.

## Retry storm

**Problem:** A service becomes slow. All its clients retry at the same time. The extra requests make the service slower, and it cannot recover.

**Retry amplification:** The problem becomes much worse when each layer of a call chain retries. Example: the API, service A and service B each make 3 attempts. One user request can then cause 3 × 3 × 3 = 27 calls to the database.

![Retry amplification: three layers that each make 3 attempts send 27 calls to the database for one user request](../images/concepts/retry-amplification.svg)

**Fixes:**

| Fix | How it helps |
|---|---|
| Backoff and jitter | The retries spread over time, so they do not make one peak. |
| Retry at one layer only | Usually the layer directly above the service that fails. The other layers pass the error up, and do not retry. |
| Retry budget | Limit retries to a small part of all requests, for example 10%. When the budget is used, fail fast. |
| [Circuit breaker](circuit-breakers.md) | After many failures, stop all calls for a short time. |

## Retries and circuit breakers together

| | Retry | Circuit breaker |
|---|---|---|
| Scope | One request | All requests to one service |
| Failure that it handles | Short: one lost packet, one restart | Long: the service is down for minutes |
| What it does | Tries the same request again | Stops all requests for a time |

- A retry handles a short failure of one request. A circuit breaker handles a long outage of the full service.
- When the breaker is open, the retry logic must stop. Treat the "breaker open" error as a permanent error for this request.

See [Circuit breakers](circuit-breakers.md) for the states and the settings.

## How tools do this

Each tool has its own names and settings for these ideas.

| Tool | How it retries | After the last attempt |
|---|---|---|
| Message queue (for example, [Amazon SQS](../technologies/sqs.md)) | The queue delivers the message again after its visibility timeout. | After a maximum number of deliveries, it moves the message to a [DLQ](message-queues.md#dead-letter-queue-dlq). |
| [Kafka](../technologies/kafka.md) (consumer group) | No retry for each message. The consumer retries in code, or writes the message to a retry topic. | The application writes the message to a dead-letter topic. |
| [RabbitMQ](../technologies/rabbitmq.md) (quorum queue) | The broker redelivers messages that are rejected or not acked. | After a delivery limit, it dead-letters them. |
| AWS Step Functions | `Retry` fields on each state | `Catch` fields send the error to a different state. |
| [Temporal](../technologies/temporal.md) | A retry policy on each activity. See [Temporal: Retries](../technologies/temporal.md#retries). | The workflow gets the error, and can run compensation. |
| Libraries (for example, Resilience4j for Java, Polly for .NET) | Retry with backoff | The error goes to the caller. |

## Check yourself

<details>
<summary>1. A call to the payment provider times out. Is it safe to retry?</summary>

Only with an idempotency key, or after you look up the payment status. A timeout does not tell you if the provider charged the card. A retry without a key can charge the card two times.
</details>

<details>
<summary>2. Why add jitter to the backoff?</summary>

Without jitter, all clients that failed at the same time also retry at the same time. Each retry round is a new peak. Jitter spreads the retries across the wait time.
</details>

<details>
<summary>3. The API, service A and service B each retry 3 times. The database is slow. What occurs?</summary>

Retry amplification: one user request can cause 3 × 3 × 3 = 27 database calls. The database gets more load exactly when it is slow. Retry at one layer only, and use a retry budget and a circuit breaker.
</details>

<details>
<summary>4. Which of these errors do you retry: 503, 400, 429, card declined?</summary>

Retry `503` and `429` with backoff. For `429`, use the `Retry-After` header if the server sends it. Do not retry `400` or "card declined", because a retry cannot fix them.
</details>

## Related

- [Circuit breakers](circuit-breakers.md)
- [Idempotency](idempotency.md)
- [Message queues](message-queues.md): redelivery and dead-letter queues.
- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [07. Multi-step processes](../patterns/07-multi-step-processes.md)
- Tool: [Temporal](../technologies/temporal.md)

## Sources

- [AWS Builders' Library: Timeouts, retries and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)
- [Google SRE book: Handling overload](https://sre.google/sre-book/handling-overload/)
