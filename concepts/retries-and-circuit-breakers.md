# Retries and circuit breakers

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A retry sends a failed request again. A circuit breaker stops all requests to a service that fails again and again. Retries help with short failures. Circuit breakers help with long outages.

## Why?

- **Without it:** One short network error fails the user request. Or, retries without a limit overload a service that is already slow.
- **With it:** Short failures recover automatically, and a long outage of one service does not cause failures in all services.
- **Simple idea:** Retry what can recover, stop what cannot, and give a failing service time to recover.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Calls to other services over the network | Microservices, databases |
| Third-party APIs | Payment providers, email providers |
| Strict availability | "A short failure must not fail the user request." |
| The interviewer asks about failures | "What if the payment provider is down?" |

## How to introduce it?

1. **Classify the errors.** Retry temporary errors. Fail immediately on permanent errors.
2. **Set the backoff:** exponential backoff with jitter, a maximum interval, and a maximum number of attempts or a total time.
3. **Make each retried operation [idempotent](idempotency.md).**
4. **Add a circuit breaker for long outages,** and a fallback: cached data, a queue for later, or a smaller feature.
5. **Tell what occurs after the last attempt:** a [DLQ](message-queues.md#dead-letter-queue-dlq), compensation or an alert.

## Which errors to retry

| Error type | Examples | Retry? |
|---|---|---|
| Temporary | Timeout, HTTP `503`, HTTP `429`, connection reset | Yes, with backoff |
| Permanent | HTTP `400` (validation), `401`, `403`, `404`, card declined | No. Fail immediately. |
| Unknown result | A timeout after the server got the request. The operation can be complete. | Only with an [idempotency key](idempotency.md), or after you examine the status. |

## How long to wait between retries

- **Exponential backoff:** Each wait is longer than the previous wait. Example: 1 s, 2 s, 4 s, 8 s.
- **Maximum interval:** Set a limit for the wait, for example 60 seconds.
- **Jitter:** Add a random part to each wait. Then many clients do not retry at the same time.
- **Retry-After:** If the server sends a `Retry-After` header (with `429` or `503`), wait that time.

## When to stop

- Stop after a maximum number of attempts, or after a total time limit.
- After the last attempt, do one of these:
  - Move the job to a [dead-letter queue](message-queues.md#dead-letter-queue-dlq) (DLQ).
  - Run compensation steps ([saga](../patterns/03-contention.md#saga)).
  - Send an alert to a person.

## Retry storm

**Problem:** A service becomes slow. All clients retry at the same time. The extra requests make the service slower, and it cannot recover.

**Fix:** Use backoff, jitter, a retry budget (for example, retries can be maximum 10% of all requests) and a circuit breaker.

## Circuit breaker

| State | What occurs | Next state |
|---|---|---|
| Closed | Requests go to the service. The breaker counts the failures. | Open, when the failures are more than a limit |
| Open | The breaker rejects all requests immediately. It does not call the service. | Half-open, after a wait time |
| Half-open | The breaker lets a small number of test requests go to the service. | Closed, if the tests are successful. Open, if they fail. |

```mermaid
stateDiagram-v2
    state "Half-open" as HalfOpen
    [*] --> Closed
    Closed --> Open: failures more than the limit
    Open --> HalfOpen: after a wait time
    HalfOpen --> Closed: test requests successful
    HalfOpen --> Open: a test request fails
```

**Retries and circuit breakers together:**

- A retry handles a short failure of one request.
- A circuit breaker handles a long outage of the full service.
- When the breaker is open, the retry logic must stop. It must not retry immediately.

## How tools do this

Each tool has its own names and settings for these ideas.

| Tool | Retries | Circuit breaker |
|---|---|---|
| Message queue (for example, [Amazon SQS](../technologies/sqs.md)) | The queue delivers the message again after its visibility timeout. After a maximum number of deliveries, it moves the message to a [DLQ](message-queues.md#dead-letter-queue-dlq). | Not built in |
| [Kafka](../technologies/kafka.md) (consumer group) | No retry for each message. The consumer retries in code, or writes the message to a retry topic. | Not built in |
| [RabbitMQ](../technologies/rabbitmq.md) (quorum queue) | The broker redelivers messages that are rejected or not acked. After a delivery limit, it dead-letters them. | Not built in |
| AWS Step Functions | `Retry` and `Catch` fields on each state | Not built in |
| Temporal | A retry policy on each activity. See [Temporal: Retries](../technologies/temporal.md#retries). | Not built in |
| Libraries (for example, Resilience4j for Java, Polly for .NET) | Retry with backoff | Built in |

## Related

- [Idempotency](idempotency.md)
- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [07. Multi-step processes](../patterns/07-multi-step-processes.md)
- Tool: [Temporal](../technologies/temporal.md)

## Sources

- [Microsoft Azure Architecture Center: Circuit Breaker pattern](https://learn.microsoft.com/azure/architecture/patterns/circuit-breaker)
- [AWS Prescriptive Guidance: Circuit breaker pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/circuit-breaker.html)
