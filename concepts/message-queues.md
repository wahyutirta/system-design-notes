# Message queues

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A message queue holds messages between a producer and a consumer.

- The **producer** sends a message to the queue and continues. It does not wait for the result (send and forget).
- The **consumer** pulls the message from the queue and processes it later (pull and process).
- The **broker** is the server that holds the queues.

**Key word: decoupling.** The producer and the consumer do not need to know each other, run at the same time, or scale together.

![Message queue: the API writes a message and answers; three workers read the queue and write to the database](../images/concepts/message-queue.svg)

The API server stays small and fast. It only writes a message to the queue. The workers do the slow work at their own speed.

## Why?

- **Without it:** Services call each other directly. If the receiver is slow or stopped, the sender fails too, and a peak of traffic overloads all services.
- **With it:** The sender writes a message and continues. The receiver processes it at its own speed, and the queue keeps the message if the receiver fails.
- **Simple idea:** Put a buffer between the service that makes the work and the service that does the work.

## When to bring it up?

### Use a queue when

| Reason | What the queue does | Examples |
|---|---|---|
| Async work | The user does not need the result now. | Emails, reports, upload processing |
| Bursty traffic | The queue absorbs peaks, so the system does not drop requests. | Flash sales, ticket releases |
| Decoupling | Services scale and fail separately. If the consumer stops, the producer continues. | Order service and email service |
| Reliability | The queue keeps the work until a consumer completes it. | Payments, order processing |

### Do not use a queue when

- **The user waits for the answer, and latency is strict.** A queue adds delay and more parts that can fail. Use a direct call. Example: if the response must be faster than 500 ms, do not put a queue in the request path.
- **The task is fast.** If it is complete in less than approximately 1 second, keep it synchronous. See [05. Long-running tasks](../patterns/05-long-running-tasks.md).
- **The consumer is too slow for the average load.** A queue absorbs short peaks only. If producers are faster than consumers all the time, the backlog increases without a limit.
- **The system is small.** A queue is one more system to operate and monitor.

## How to introduce it?

1. **Tell why you need the queue:** async work, peaks, decoupling or reliability. Do not only say "for scale".
2. **Select the delivery guarantee** (usually at-least-once), and make the consumers [idempotent](idempotency.md).
3. **Select the partition key** for order, and the number of partitions for the peak.
4. **Tell how you handle backpressure:** scale the consumers on queue depth, or slow down the producers.
5. **Add retries with a delay, and a DLQ** for poison messages.
6. **Say the durability** (replication, retention), and select a tool ([Amazon SQS](../technologies/sqs.md), [Kafka](../technologies/kafka.md) or [RabbitMQ](../technologies/rabbitmq.md)).

## Acknowledgement

The consumer tells the broker when it completed the work (an acknowledgement, or "ack").

![Ack: consumer 1 crashes before the ack, the queue gives the message to consumer 2, which acks it](../images/concepts/ack.svg)

**Crash before the ack:**

1. Consumer 1 does the work, but crashes before it sends the ack.
2. The broker does not get an ack. After a timeout, or when the connection closes, it gives the message to consumer 2.
3. Consumer 2 does the same work again.

Thus, the consumer must be idempotent. See [Idempotency: The crash window](idempotency.md#the-crash-window).

**When to send the ack:**

| Ack time | If the consumer crashes | Result |
|---|---|---|
| Before the work | The message is lost. | At-most-once |
| After the work | The message is processed again. | At-least-once |

## Delivery guarantees

### At-most-once

![At-most-once: the consumer acks first, then crashes, and the message is lost](../images/concepts/at-most-once.svg)

The message arrives 0 or 1 time. It can be lost. How: fire and forget, or ack before the work.

| Pros | Cons |
|---|---|
| The simplest and the fastest. | A crash loses the message. |
| No duplicates. |  |

**Use it when:** Loss is acceptable: metrics, logs, location updates.

### At-least-once

![At-least-once: the consumer crashes before the ack, so the message comes again and the work runs two times](../images/concepts/at-least-once.svg)

The message arrives 1 or more times. Duplicates can occur. How: ack after the work.

| Pros | Cons |
|---|---|
| No message is lost. | Duplicates can occur. The consumer must be [idempotent](idempotency.md). |

**Use it when:** Most systems.

### Exactly-once

![Exactly-once processing: the second delivery finds the key already done, and skips the work](../images/concepts/exactly-once.svg)

Each message has its effect one time only. This is not possible across a network by delivery alone. See below.

| Pros | Cons |
|---|---|
| The effect occurs one time, also after a crash. | You must store a key for each message, and check it. |

**Use it when:** Money, orders and other side effects that must not occur two times.

**Exactly-once in practice:**

- Exactly-once **delivery** is not possible across a network, because an ack can be lost.
- Exactly-once **processing** (also called "effectively once") is possible: at-least-once delivery and an idempotent consumer.
- Some brokers give exactly-once inside the broker only (for example, [Kafka](../technologies/kafka.md) transactions, when the input and the output are both in Kafka). Side effects outside the broker, for example a payment or a database write, still need idempotency.

**Interview line:** "I use at-least-once delivery and make the consumer idempotent with a key."

## Multiple consumers

### Competing consumers (work queue)

![Competing consumers: three workers share one queue, and each message goes to one worker](../images/concepts/competing-consumers.svg)

Each message goes to one consumer from the group.

| Pros | Cons |
|---|---|
| Add consumers to process more jobs. | The order across consumers is not kept. |

**Use it when:** You want to divide jobs between workers.

### Publish/subscribe (pub/sub)

![Pub/sub: one order placed event goes to the email, analytics and inventory subscriber groups](../images/concepts/pub-sub.svg)

Each subscriber group gets one copy of each message.

| Pros | Cons |
|---|---|
| The producer does not need to know the subscribers. | Each group must handle all messages at its own speed. |
| Add a new subscriber without a change to the producer. |  |

**Use it when:** Many services must react to the same event. Example: "order placed" goes to email, analytics and inventory.

You can combine the two. Each service is one subscriber group, and inside each group, many consumers compete for the messages.

**Duplicates:** With many consumers, a crash before the ack causes a different consumer to process the message again. Each consumer must be [idempotent](idempotency.md).

## Partitions and ordering

**Scale:** One queue on one server has a throughput limit (see [Numbers to know](numbers-to-know.md#what-one-component-can-do)). To scale horizontally, divide a topic into partitions on different brokers. In this note, "partition" means a part of a topic, not a network partition.

**Ordering:**

- In a consumer group, one consumer processes each partition. Thus, messages in one partition stay in sequence.
- There is no order across different partitions.
- A **partition key** selects the partition: `partition = hash(key) mod N`. Messages with the same key go to the same partition, so they stay in sequence.

![Partition key: both messages of user 42 go to partition 1, so one consumer processes them in sequence](../images/concepts/partition-key.svg)

**Example:** User 42 deposits $100, and then withdraws $50.

| Partition key | Result |
|---|---|
| None (random partition) | The two messages can go to different partitions. The withdrawal can be processed first, and fail because the balance is too low. |
| `user_id` | Both messages go to the same partition. The consumer processes the deposit first, and then the withdrawal. |

**Rule:** Use the smallest unit that needs order as the key. Example: `user_id` for a bank account, `order_id` for order events.

**The parallelism limit:**

- In a consumer group, the maximum number of active consumers is the number of partitions. Extra consumers do nothing.
- Thus, create enough partitions for the future peak.
- If you add partitions later, `hash(key) mod N` changes. Some keys move to a different partition, and their order can break during the change.
- Some brokers have a different model without this limit, but it does not keep order. See [Kafka: Share groups](../technologies/kafka.md#share-groups-queues-for-kafka).

**Hot partition:** One key gets much more traffic than other keys, for example a very large customer. One partition and its consumer become overloaded.

| Fix | Trade-off |
|---|---|
| Select a key with more distinct values | You can lose order across the larger unit. |
| Add a suffix to the hot key (`customer42_0` to `customer42_9`) | The traffic spreads across 10 partitions, but the order for that key is lost. |
| Put the hot keys in a separate topic with more consumers | More parts to operate |

This is the same problem as a hot key in a shard. See [Sharding: Hot spots](sharding.md#hot-spots).

**Ordering and distribution are a trade-off.** A key that keeps more messages in order also puts more traffic on one partition.

## Backpressure: producers faster than consumers

**Signal:** The queue depth (also called consumer lag) increases all the time.

| Option | How it works | Limit |
|---|---|---|
| Scale the consumers | Add consumers when the queue depth increases (autoscaling). | The number of partitions. The capacity of the database behind the consumers. |
| Make each consumer faster | Process messages in batches. Remove slow calls. | |
| Apply backpressure to producers | When the queue is too full, reject or slow down producers (for example, [HTTP](http.md#status-codes) `429` or `503`). The client retries later. | Users see errors or delays. |
| Load shedding | Drop the least important messages. | Only for data where loss is acceptable. See [02. Scale writes](../patterns/02-scale-writes.md#step-3-use-load-shedding). |

**Remember:** A queue absorbs short peaks. It cannot fix a consumer that is too slow for the average load.

## Dead-letter queue (DLQ)

**Problem: a poison message.** Some messages always fail, for example because of a bad format, a bug or missing data. Without a limit, the broker retries them again and again. In an ordered partition, one poison message blocks all the messages behind it (head-of-line blocking).

**Solution:** After N failed attempts, move the message to a dead-letter queue.

![Dead-letter queue: after N failed attempts the message moves to the DLQ, which alerts and can redrive it](../images/concepts/dead-letter-queue.svg)

**What to do with dead messages (this shows seniority):**

1. **Retry with a delay first.** Before the DLQ, use retry queues with longer delays (for example, 1 minute, 10 minutes, 1 hour). Do not retry immediately in a loop. See [Retries](retries.md#how-long-to-wait-between-retries).
2. **Keep the context.** Store the original message, the error, the number of attempts, the times and the source queue.
3. **Alert.** Send an alert when the DLQ is not empty, or when its oldest message becomes too old.
4. **Classify the cause.** A temporary cause (a downstream service was down) needs only a redrive. A permanent cause (bad data or a bug) needs a fix first.
5. **Fix and redrive.** Deploy the fix, then move the messages back to the main queue. The consumer must be [idempotent](idempotency.md), because some messages partly succeeded before they failed.
6. **Decide about order.** When a message goes to the DLQ, the next messages with the same key continue. If order is important, stop the processing for that key until the fix.
7. **Set the retention.** Keep DLQ messages long enough for an engineer to examine them. The DLQ retention must be longer than the main queue retention.
8. **Discard with a record.** If a message cannot be fixed, delete it, and keep a record of why.

## Durability: replication and retention

**Replication:**

- The broker writes each message to disk and copies it to replicas on other servers.
- If the leader server fails, a replica becomes the leader. See [Replication](replication.md).
- The producer can wait for the leader only (fast, but a message can be lost), or for all in-sync replicas (safe, but slower).

**Retention:** Brokers have two models.

![Queue or log: a queue deletes acked messages; a log keeps them, and each consumer group has its own offset](../images/concepts/queue-vs-log.svg)

| Model | After the consumer acks | Replay | Examples |
|---|---|---|---|
| Queue | The broker removes the message. | Not possible | [RabbitMQ](../technologies/rabbitmq.md) quorum queues, [Amazon SQS](../technologies/sqs.md) |
| Log | The message stays until its retention time ends. | Possible. A consumer can read old messages again, and a new consumer can read the history. | [Kafka](../technologies/kafka.md), RabbitMQ streams |

**More about logs:** For analytics, windowing and event sourcing, see [Streams](streams.md).

## How tools do this

| Generic idea | Kafka | RabbitMQ | Amazon SQS |
|---|---|---|---|
| Ack | The consumer commits an offset for each partition. | The consumer acks each message. | The consumer deletes the message. |
| Redelivery after a crash | From the last committed offset | When the consumer connection closes | After the visibility timeout |
| Competing consumers | Consumer group | Many consumers on one queue | Many consumers on one queue |
| Pub/sub | Many consumer groups on one topic | An exchange that sends to many queues | An SNS topic that sends to many queues |
| Ordering | In each partition | In each queue, with one active consumer | In each message group (FIFO queues) |
| DLQ | Not built into consumer groups. The application writes to a dead-letter topic. | Dead letter exchange | Redrive policy |
| Retention after the ack | Yes (log) | No for queues. Yes for streams. | No |

Tool details: [Kafka](../technologies/kafka.md), [RabbitMQ](../technologies/rabbitmq.md), [Amazon SQS](../technologies/sqs.md).

## Check yourself

<details>
<summary>1. Your queue gives at-least-once delivery. What must the consumer do?</summary>

Be idempotent. A crash before the ack makes the queue deliver the message again, so the work can run two times.
</details>

<details>
<summary>2. A deposit and a withdrawal of user 42 must stay in sequence. How?</summary>

Use `user_id` as the partition key. Both messages go to the same partition, and one consumer processes them in sequence.
</details>

<details>
<summary>3. A topic has 6 partitions. You start 10 consumers in one group. What occurs?</summary>

Only 6 consumers get a partition. The other 4 do nothing. Create enough partitions for the future peak.
</details>

<details>
<summary>4. One message always fails, and it blocks all the messages behind it. What do you do?</summary>

Retry it a few times with a delay. Then move it to a dead-letter queue, alert, fix the cause, and redrive it.
</details>

## Related

- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [02. Scale writes](../patterns/02-scale-writes.md)
- [Idempotency](idempotency.md)
- [Retries](retries.md)
- [Circuit breakers](circuit-breakers.md)
- [Threads and workers](threads-and-workers.md)

## Sources

- Video: [Message Queues in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=1ISRd0bS714)
