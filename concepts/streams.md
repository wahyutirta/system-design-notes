# Streams

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A stream is a log of events that only grows. It keeps the events for a set time, and consumers can read them again. A [queue](message-queues.md) usually deletes a message after the work is complete. For the picture, see [Queue or log](message-queues.md#durability-replication-and-retention).

## Why?

- **Without it:** The producer must send each event to each service. A new service cannot see the old events.
- **With it:** The producer writes each event one time. Many consumers read it at their own speed, also later.
- **Simple idea:** Keep the events after you read them, so that others can read them too, or you can read them again.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Real-time analytics | Clicks or views on a dashboard, some seconds later |
| Many independent consumers | Email, analytics and search all read "order created". |
| A full history, or replay | [Event sourcing](#event-sourcing), or a new service that needs the old events |

**Do not use it when** you only need a list of jobs, and one worker does each job. A queue is simpler.

## How to introduce it?

1. **Say why a queue is not sufficient:** many consumers, or replay.
2. **Name the events and the [partition key](message-queues.md#partitions-and-ordering).** The order is kept only inside one partition, not in the full stream, and not by priority.
3. **Say who reads the stream,** and what each consumer does.
4. **Say the retention time:** how long the stream keeps the events.

**The downside:** It is more complex to operate than a queue. An event can arrive two times, so make each consumer [idempotent](idempotency.md).

## Windowing

A stream has no end, so you cannot wait for all the events. **Windowing** groups the events by time, and calculates one result for each group.

![Windowing: a tumbling window counts the events of each hour one time; a sliding window counts the last hour again every 30 minutes](../images/concepts/windowing.svg)

| Window | How it works | Example |
|---|---|---|
| Tumbling | Windows that do not overlap | The number of orders for each hour |
| Sliding | Windows that overlap | The average of the last hour, calculated again each 5 minutes |

**Late events:** An event can arrive after its window is closed. Decide how long you wait, or correct the result later.

## Event sourcing

Store each change as an event. Do not store only the current state. To get the state, **replay** the events.

| Event in the log | Balance after the replay |
|---|---|
| Deposit $100 | $100 |
| Withdraw $30 | $70 |
| Deposit $50 | $120 |

| Pros | Cons |
|---|---|
| An audit trail: you know each change, and when it occurred. | The full process is difficult to see and to debug. |
| You can build the state again, or build a new view from the old events. | A replay of many events is slow. Save the state regularly (a snapshot). |

**Use it when:** The history is important, for example for payments and orders. For services that start their work from events, see [07. Multi-step processes](../patterns/07-multi-step-processes.md#option-3-event-sourcing).

## Tools

| Tool | Its job |
|---|---|
| [Kafka](../technologies/kafka.md), Amazon Kinesis | Hold the events |
| Apache Flink | Processes the events: windows, totals and joins. It reads them from Kafka or Kinesis. |

## Check yourself

<details>
<summary>1. A new fraud service needs all the orders of the last week. Queue or stream?</summary>

A stream, if it keeps the events for a week or more. A queue deleted the messages after the first consumer did its work.
</details>

<details>
<summary>2. A dashboard shows the average delivery time of the last hour, and updates each 5 minutes. Which window?</summary>

A sliding window. The windows overlap, because each update uses the last 60 minutes.
</details>

<details>
<summary>3. Two events of the same order go to different partitions. What can go wrong?</summary>

A consumer can process them in the wrong order. Use the order ID as the partition key, so both events go to one partition.
</details>

## Related

- [Message queues](message-queues.md): partitions, order, delivery guarantees and retention.
- [Fan-out](fan-out.md), [Caching](cache.md#the-dual-write-problem): change data capture is a stream of database changes.

## Sources

- [Hello Interview: Key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies)
- [Apache Flink documentation: Windows](https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/)
- [Amazon Kinesis Data Streams: Key concepts](https://docs.aws.amazon.com/streams/latest/dev/key-concepts.html)
- [Microsoft Azure Architecture Center: Event sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)
