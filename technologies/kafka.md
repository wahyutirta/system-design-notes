# Kafka

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Apache Kafka is a distributed log. Producers append messages to topics. Consumers read the messages, and Kafka keeps them for a retention time, also after the consumers read them.

> **Scope:** This file explains how Kafka operates. The general ideas are in [Message queues](../concepts/message-queues.md) and [Streams](../concepts/streams.md). Read the generic note first, and then the Kafka section.

## Why?

- **Without it:** Each service that needs an event must get its own copy from the sender. Very high throughput and replay of old events are difficult.
- **With it:** Producers write each event one time. Many consumer groups read it at their own speed, and can read it again later.
- **Simple idea:** A durable, ordered log that many readers can read, and read again.

## When to bring it up?

**Use it when:**

- The throughput is very high (event streams, logs, clicks).
- Many services must read the same events (pub/sub).
- You need replay, or a history of events.
- You need order for each key.

**Do not use it when:** You need a simple job queue with per-message retries and delays. [Amazon SQS](sqs.md) or [RabbitMQ](rabbitmq.md) is easier, unless you use share groups.

## How to introduce it?

1. **Name the topics,** and what each message is.
2. **Select the [partition key](../concepts/message-queues.md#partitions-and-ordering)** (order for each key) and the number of partitions (the maximum number of consumers in a group).
3. **Use one consumer group for each service** that reads the topic.
4. **Commit the offset after the work,** and make the consumer [idempotent](../concepts/idempotency.md).
5. **Send poison messages to a retry topic,** and then to a dead-letter topic.
6. **Say the replication factor, `acks=all`, and the retention time.**

## Generic concepts and how Kafka implements them

| Generic concept | Generic note | In Kafka |
|---|---|---|
| Ack | [Message queues](../concepts/message-queues.md#acknowledgement) | The consumer commits an offset for each partition. |
| Delivery guarantees | [Message queues](../concepts/message-queues.md#delivery-guarantees) | Producer `acks`, [idempotent](../concepts/idempotency.md) producer, transactions |
| Competing consumers and pub/sub | [Message queues](../concepts/message-queues.md#multiple-consumers) | Consumer groups. One topic can have many consumer groups. |
| Partitions and ordering | [Message queues](../concepts/message-queues.md#partitions-and-ordering) | Order in each partition. The message key selects the partition. |
| Backpressure | [Message queues](../concepts/message-queues.md#backpressure-producers-faster-than-consumers) | Consumers pull at their own speed. Monitor the consumer lag. |
| Dead-letter queue | [Message queues](../concepts/message-queues.md#dead-letter-queue-dlq) | Not built into consumer groups. Use a dead-letter topic. |
| Replication and retention | [Message queues](../concepts/message-queues.md#durability-replication-and-retention) | Replication factor, in-sync replicas, retention time |
| (No generic equivalent) | | Share groups (Queues for Kafka) |

## Main parts

| Part | What it does |
|---|---|
| Broker | A Kafka server. A cluster has many brokers. |
| Topic | A named stream of messages, for example `orders`. |
| Partition | A part of a topic. Each partition is an ordered log on one leader broker, with copies on other brokers. |
| Offset | The position of a message in a partition. |
| Producer | Writes messages to a topic. |
| Consumer group | A set of consumers that share the work of a topic. Each partition goes to one consumer in the group. |

Since Kafka 4.0, Kafka runs without ZooKeeper. The brokers manage the cluster metadata themselves (KRaft mode).

## How consumers read

- Each consumer reads its partitions in sequence, and keeps its position (the offset).
- The consumer commits the offset to Kafka. This is the Kafka form of an ack.
- After a crash, the new consumer of the partition starts from the last committed offset.

| Commit time | If the consumer crashes | Result |
|---|---|---|
| Before the work | Messages after the commit are skipped. | [At-most-once](../concepts/message-queues.md#delivery-guarantees) |
| After the work | Messages since the last commit are processed again. | At-least-once |

**Consumer groups:**

- In one group, each partition goes to exactly one consumer. Thus, the maximum number of active consumers is the number of partitions.
- When a consumer joins or leaves, Kafka moves partitions between consumers (a rebalance). Kafka 4.0 made a new rebalance protocol generally available. It makes rebalances faster and more stable.
- For pub/sub, use one consumer group for each service. Each group gets all the messages.

![Kafka: a producer writes to 3 partitions; consumer 1 of the email group reads P0 and P1, consumer 2 reads P2, and the analytics consumer reads all three](../images/technologies/kafka-consumer-groups.svg)

Each group gets all 3 partitions. Inside a group, each partition goes to one consumer only.

## Ordering

- Kafka keeps order inside one partition only.
- The producer sends a key with each message. Kafka hashes the key to select the partition. Messages with the same key stay in sequence.
- If you add partitions to a topic, some keys move to a different partition.

## Share groups (Queues for Kafka)

Share groups are a new group type (KIP-932) for queue-style work.

- In a share group, many consumers can read from the same partition. The number of consumers is not limited by the number of partitions.
- Kafka locks each record for one consumer. The consumer acks, releases or rejects each record separately.
- **Trade-off:** Share groups do not keep the order in a partition.
- **Status:** Early access in Kafka 4.0, preview in Kafka 4.1, production-ready from Kafka 4.2.
- **Failed records:** Records that use all their delivery attempts are archived. One source (Thoughtworks Technology Radar) says that [DLQ](../concepts/message-queues.md#dead-letter-queue-dlq) support (KIP-1191) is not available yet. Examine the current status before you use it.

## Producer durability

| `acks` setting | The producer waits for | Risk |
|---|---|---|
| `0` | Nothing | Messages can be lost. |
| `1` | The leader only | Messages can be lost if the leader fails before the copy. |
| `all` | All in-sync replicas | Safest. Slower. |

- Since Kafka 3.0, the producer defaults are `acks=all` and `enable.idempotence=true`.
- The **idempotent producer** prevents duplicates from producer retries. It does not prevent duplicates from a consumer crash. The consumer must still be [idempotent](../concepts/idempotency.md).
- `min.insync.replicas` sets how many replicas must have the message before a write with `acks=all` is successful. A common setup is a replication factor of 3 and `min.insync.replicas=2`.

## Exactly-once in Kafka

- **Transactions** write to many partitions atomically. They can also include the consumer offsets.
- Consumers must use `isolation.level=read_committed` to see only committed messages.
- This gives [exactly-once](../concepts/message-queues.md#delivery-guarantees) processing only when the input and the output are both Kafka topics.
- Side effects outside Kafka (a database write, a payment) still need an [idempotency key](../concepts/idempotency.md).

## Retention and replay

- Kafka keeps messages for a retention time or a size limit, also after the consumers read them. The usual default is 7 days.
- A consumer can reset its offset and read old messages again (replay).
- **Log compaction:** For some topics, Kafka can keep only the latest message for each key.

## Partition limits

- **Older guideline (2018, with ZooKeeper):** up to 4,000 partitions for each broker, and 200,000 for each cluster.
- **New versions use KRaft, not ZooKeeper,** and can have more. Confluent tested a cluster with 2 million partitions.

For the approximate limits of other components, see [Numbers to know](../concepts/numbers-to-know.md).

## Failed messages

Consumer groups do not have a built-in [DLQ](../concepts/message-queues.md#dead-letter-queue-dlq). A consumer cannot skip a message without committing past it. Thus, one poison message can block its partition.

The usual design:

1. The consumer catches the error.
2. It writes the message to a retry topic (for example, `orders-retry-10m`), or to a dead-letter topic (`orders-dlt`).
3. It commits the offset, and continues with the next message.

Some frameworks do this for you, for example Spring for Apache Kafka, and Kafka Connect for sink connectors.

## Backpressure

- Consumers pull messages at their own speed, so a slow consumer is not overloaded. The lag increases instead.
- Monitor the consumer lag for each consumer group.
- Add consumers up to the number of partitions. After that, add partitions, or use share groups.
- Kafka can also limit the rate of each client (quotas).

## Check yourself

<details>
<summary>1. How does a Kafka consumer acknowledge a message?</summary>

It commits its offset for the partition. After a crash, the next consumer of the partition starts from the last committed offset.
</details>

<details>
<summary>2. Kafka transactions give exactly-once. Does that protect a payment that the consumer makes?</summary>

No. Exactly-once applies only when the input and the output are both Kafka topics. A payment is outside Kafka, so it still needs an idempotency key.
</details>

<details>
<summary>3. One poison message blocks a partition. What is the usual design?</summary>

The consumer catches the error, writes the message to a retry topic or a dead-letter topic, commits the offset, and continues.
</details>

<details>
<summary>4. You need more consumers than partitions for a job queue. What are the options?</summary>

Add partitions (some keys move to a different partition), or use share groups. Share groups do not keep the order in a partition.
</details>

## Related

- [Message queues](../concepts/message-queues.md)
- [RabbitMQ](rabbitmq.md)
- [Amazon SQS](sqs.md)
- [06. Real-time updates](../patterns/06-real-time-updates.md): Kafka as pub/sub.

## Sources

- [Apache Kafka 4.0.0 release announcement](https://kafka.apache.org/blog/2025/03/18/apache-kafka-4.0.0-release-announcement/)
- [KIP-679: Producer will enable the strongest delivery guarantee by default](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/165221843/KIP-679+Producer+will+enable+the+strongest+delivery+guarantee+by+default)
- [KIP-932: Queues for Kafka](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/255070434/KIP-932+Queues+for+Kafka)
- [Queues for Kafka: early access release notes (Kafka 4.0)](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/337676939/Queues+for+Kafka+KIP-932+-+Early+Access+Release+Notes)
- [Queues for Kafka: preview release notes (Kafka 4.1)](https://cwiki.apache.org/confluence/spaces/KAFKA/pages/364349960/Queues+for+Kafka+KIP-932+-+Preview+Release+Notes)
- [Thoughtworks Technology Radar: Kafka share groups](https://www.thoughtworks.com/en-ca/radar/platforms/kafka-share-groups)
- [Confluent: Queues for Apache Kafka is here](https://confluent.io/blog/kafka-queue-semantics-share-consumer-ga/)
- [Apache Kafka blog: More partitions in one cluster (2018)](https://blogsarchive.apache.org/kafka/entry/apache-kafka-supports-more-partitions)
- [Confluent documentation: KRaft overview](https://docs.confluent.io/platform/current/kafka-metadata/kraft.html)
