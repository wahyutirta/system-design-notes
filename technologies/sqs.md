# Amazon SQS

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Amazon Simple Queue Service (SQS) is a message queue that AWS operates for you. You do not manage brokers or partitions. Consumers poll the queue through an API.

> **Scope:** This file explains how Amazon SQS operates. The general ideas are in [Message queues](../concepts/message-queues.md). Read the generic note first, and then the SQS section.

## Why?

- **Without it:** You install, operate and scale your own broker, only to get a job queue.
- **With it:** AWS operates the queue. You send, receive and delete messages through an API, and the queue scales automatically.
- **Simple idea:** A job queue with no servers to operate.

## When to bring it up?

**Use it when:**

- The system runs on AWS.
- You need a simple job queue with no servers to operate.
- Each message is a separate job.

**Do not use it when:**

- You need replay or a history of messages. Use [Kafka](kafka.md).
- You need very high throughput with strict order. FIFO queues have throughput limits.

## How to introduce it?

1. **Select a standard queue or a FIFO queue.** FIFO gives order and deduplication, but lower throughput.
2. **Set the visibility timeout** longer than the processing time.
3. **Delete the message after the work,** and make the consumer [idempotent](../concepts/idempotency.md).
4. **Set a [DLQ](../concepts/message-queues.md#dead-letter-queue-dlq)** with `maxReceiveCount`.
5. **Use long polling,** and batches of up to 10 messages.
6. **For pub/sub,** put an SNS topic in front of many queues.

## Generic concepts and how SQS implements them

| Generic concept | Generic note | In SQS |
|---|---|---|
| Ack | [Message queues](../concepts/message-queues.md#acknowledgement) | The consumer deletes the message after the work. |
| Redelivery after a crash | [Message queues](../concepts/message-queues.md#acknowledgement) | Visibility timeout |
| Delivery guarantees | [Message queues](../concepts/message-queues.md#delivery-guarantees) | Standard queues: at-least-once. FIFO queues: deduplication. |
| Competing consumers | [Message queues](../concepts/message-queues.md#multiple-consumers) | Many consumers poll one queue. |
| Pub/sub | [Message queues](../concepts/message-queues.md#multiple-consumers) | An SNS topic that sends to many SQS queues |
| Ordering | [Message queues](../concepts/message-queues.md#partitions-and-ordering) | FIFO queues, in each message group |
| Dead-letter queue | [Message queues](../concepts/message-queues.md#dead-letter-queue-dlq) | Redrive policy with `maxReceiveCount` |
| Retention | [Message queues](../concepts/message-queues.md#durability-replication-and-retention) | Only for messages that are not deleted yet. No replay. |

## Standard and FIFO queues

### Standard queue

![SQS standard queue: messages can arrive out of order, and one message arrives two times](../images/technologies/sqs-standard.svg)

[At-least-once](../concepts/message-queues.md#delivery-guarantees) delivery. The order is best effort.

| Pros | Cons |
|---|---|
| Very high throughput. | Duplicates can occur. |
|  | The order is best effort only. |

**Use it when:** The consumer is idempotent, and the order is not important.

### FIFO queue

![SQS FIFO queue: the messages of group A stay in order, and group B is independent](../images/technologies/sqs-fifo.svg)

Order in each message group (`MessageGroupId`). Deduplication in a 5-minute interval.

| Pros | Cons |
|---|---|
| Order in each message group. | Limited throughput (see below). |
| Deduplication in a 5-minute interval. |  |

**Use it when:** The order of the messages for one key is important, for example the events of one user.

**FIFO throughput:**

- Without high throughput mode, each partition of a FIFO queue allows 300 transactions each second for each API action.
- With batches of 10 messages, that is up to 3,000 messages each second.
- High throughput mode allows more.

**Message group:** Messages with the same `MessageGroupId` stay in sequence. This is the SQS form of a partition key. Use a key like `user_id`.

## Visibility timeout (the ack)

1. A consumer receives a message. SQS hides the message from other consumers for the visibility timeout.
2. The consumer does the work, and then deletes the message. The delete is the ack.
3. If the consumer does not delete the message before the timeout ends, the message becomes visible again. Another consumer gets it.

![SQS visibility timeout: consumer 1 crashes, the message becomes visible again, consumer 2 receives it and deletes it](../images/technologies/sqs-visibility-timeout.svg)

- The default visibility timeout is 30 seconds. The maximum is 12 hours.
- For a long job, extend the timeout while the work continues (`ChangeMessageVisibility`).
- Set the timeout longer than the usual processing time. If it is too short, two consumers process the same message.

## Limits

| Limit | Value |
|---|---|
| Maximum message size | 1 MiB. For larger data, the Extended Client Library stores the payload in S3 (up to 2 GB). |
| Retention | Default 4 days. Minimum 60 seconds. Maximum 14 days. |
| Batch | Maximum 10 messages in one request |
| Delay | 0 to 15 minutes for each message |
| Long polling | A receive request can wait up to 20 seconds for messages. This decreases empty responses. |

## Dead-letter queue

- A redrive policy on the source queue sets `maxReceiveCount`.
- When a message is received more times than this number without a delete, SQS moves it to the [DLQ](../concepts/message-queues.md#dead-letter-queue-dlq).
- After you fix the cause, you can move the messages from the DLQ back to the source queue (DLQ redrive).
- Set the DLQ retention longer than the source queue retention.

## Check yourself

<details>
<summary>1. How does a consumer acknowledge an SQS message?</summary>

It deletes the message. If it does not delete it before the visibility timeout ends, the message becomes visible again, and another consumer gets it.
</details>

<details>
<summary>2. A job takes 10 minutes, and the visibility timeout is 30 seconds. What goes wrong, and what is the fix?</summary>

Other consumers get the same message while the first consumer still works. Extend the timeout while the work continues (`ChangeMessageVisibility`), or set a longer timeout.
</details>

<details>
<summary>3. The events of each user must stay in sequence. Which queue type and which field?</summary>

A FIFO queue, with the `user_id` as the `MessageGroupId`.
</details>

<details>
<summary>4. A message is larger than the maximum message size. What do you do?</summary>

Store the data in S3, and send a reference in the message. The Extended Client Library can do this for you.
</details>

## Related

- [Message queues](../concepts/message-queues.md)
- [Kafka](kafka.md)
- [RabbitMQ](rabbitmq.md)
- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)

## Sources

- [Amazon SQS message quotas](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html)
- [Amazon SQS quotas](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/limits-queues.html)
