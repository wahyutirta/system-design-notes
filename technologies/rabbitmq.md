# RabbitMQ

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

RabbitMQ is a message broker. Producers send messages to an exchange. The exchange routes the messages to queues. Consumers get the messages from the queues and ack each one.

> **Scope:** This file explains how RabbitMQ operates. The general ideas are in [Message queues](../concepts/message-queues.md). Read the generic note first, and then the RabbitMQ section.

## Why?

- **Without it:** You write your own logic to send each message to the correct worker queues, and to track which messages failed.
- **With it:** Exchanges route the messages by rules. Each message gets its own ack, retries and dead lettering.
- **Simple idea:** A post office for messages: it routes each message to the correct queues and tracks its delivery.

## When to bring it up?

**Use it when:**

- You need flexible routing (by type, by pattern).
- You need per-message acks, retries and priorities.
- The throughput is moderate.

**Do not use it when:** You need very high throughput with a long history and replay. [Kafka](kafka.md) is a better fit, or RabbitMQ streams.

## How to introduce it?

1. **Say the exchange type and the routing:** direct, fanout or topic.
2. **Use quorum queues** for important data.
3. **Ack after the work,** and make the consumers [idempotent](../concepts/idempotency.md).
4. **Set the prefetch limit** for each consumer.
5. **Configure a dead letter exchange** for poison messages.

## Generic concepts and how RabbitMQ implements them

| Generic concept | Generic note | In RabbitMQ |
|---|---|---|
| Ack | [Message queues](../concepts/message-queues.md#acknowledgement) | Manual ack for each message. Reject or nack to fail it. |
| Competing consumers | [Message queues](../concepts/message-queues.md#multiple-consumers) | Many consumers on one queue |
| Pub/sub | [Message queues](../concepts/message-queues.md#multiple-consumers) | A fanout or topic exchange that routes to many queues |
| Ordering | [Message queues](../concepts/message-queues.md#partitions-and-ordering) | In one queue, with one active consumer |
| Backpressure | [Message queues](../concepts/message-queues.md#backpressure-producers-faster-than-consumers) | Prefetch limit for each consumer |
| Dead-letter queue | [Message queues](../concepts/message-queues.md#dead-letter-queue-dlq) | Dead letter exchange (DLX) |
| Replication and retention | [Message queues](../concepts/message-queues.md#durability-replication-and-retention) | Quorum queues and streams |

## Main parts

| Part | What it does |
|---|---|
| Exchange | Gets messages from producers, and routes them to queues. |
| Binding | A rule that connects an exchange to a queue. |
| Queue | Holds messages until a consumer acks them. |
| Consumer | Gets messages from a queue. |

**Exchange types:**

| Type | Routes a message to |
|---|---|
| Direct | The queues with a binding key that is the same as the routing key |
| Fanout | All bound queues (pub/sub) |
| Topic | The queues with a binding pattern that matches the routing key, for example `order.*` |
| Headers | The queues that match the message headers |

![RabbitMQ: a topic exchange routes order.created to two queues by the binding order.*; a rejected message goes to the dead letter exchange](../images/technologies/rabbitmq-routing.svg)

## Ack, reject and requeue

- The consumer acks a message after the work. Then RabbitMQ removes it.
- The consumer can reject (or nack) a message. With `requeue=true`, RabbitMQ puts it back in the queue. With `requeue=false`, RabbitMQ dead-letters it or drops it.
- If the consumer connection closes before the ack, RabbitMQ puts the unacked messages back in the queue. Another consumer gets them. Thus, consumers must be [idempotent](../concepts/idempotency.md).

## Prefetch (backpressure)

- The prefetch limit (`basic.qos`) sets the maximum number of unacked messages for each consumer.
- RabbitMQ does not send more messages to a consumer that has reached its limit.
- This protects slow consumers, and divides the work more equally.

## Queue types

| Type | Replicated | After the ack | Use it for |
|---|---|---|---|
| Classic queue | No (since RabbitMQ 4.0) | The message is removed. | Temporary data where loss is acceptable |
| Quorum queue | Yes (Raft consensus) | The message is removed. | Durable work queues. The recommended type for important data. |
| Stream | Yes | The message stays until its retention ends. | Replay, and many consumers that read the same messages (like a log) |

RabbitMQ 4.0 removed classic queue mirroring. For replication, use quorum queues or streams.

## Poison messages and dead lettering

- Since RabbitMQ 4.0, quorum queues have a default delivery limit of 20.
- A message that RabbitMQ redelivers 20 times is dead-lettered, or dropped if there is no dead letter configuration.
- Thus, configure a dead letter exchange (usually with a policy). Without it, messages that reach the limit are lost.
- RabbitMQ recommends that you do not increase the limit. 20 redeliveries usually means that the consumer is in a fail-requeue loop.

A message also goes to the DLX when a consumer rejects it with `requeue=false`, when its TTL expires, or when the queue is full.

## Other limits

- Since RabbitMQ 4.0, the default maximum message size is 16 MiB. For large data, store the data in object storage and send a reference. See [04. Large blobs](../patterns/04-large-blobs.md).

## Check yourself

<details>
<summary>1. How does a message get from a producer to a queue?</summary>

The producer sends it to an exchange. The exchange routes it to the queues by the bindings and the routing key.
</details>

<details>
<summary>2. A consumer gets too many messages and falls behind. Which setting helps?</summary>

The prefetch limit. RabbitMQ does not send more unacked messages to a consumer that reached its limit.
</details>

<details>
<summary>3. Which queue type do you use for important data, and why?</summary>

A quorum queue. It is replicated with Raft. Classic queues are not replicated since RabbitMQ 4.0.
</details>

<details>
<summary>4. A quorum queue has no dead letter configuration. What occurs to a message that reaches the delivery limit?</summary>

RabbitMQ drops it. Configure a dead letter exchange, so that these messages are kept.
</details>

## Related

- [Message queues](../concepts/message-queues.md)
- [Kafka](kafka.md)
- [Amazon SQS](sqs.md)

## Sources

- [RabbitMQ 4.0.1 release notes](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.0.1)
- [RabbitMQ: Quorum queues](https://www.rabbitmq.com/docs/quorum-queues)
- [RabbitMQ blog: New quorum queue features in 4.0](https://rabbitmq.com/blog/2024/08/28/quorum-queues-in-4.0)
