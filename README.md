# System design notes

Study notes for system design interviews. Each note starts as a short, rough note, and then gets complete explanations, trade-offs and interview tips.

All notes use ASD-STE100 Simplified Technical English (STE). See [CONTRIBUTING.md](CONTRIBUTING.md) for the writing rules.

## How to use these notes

1. For a quick revision, read the [cheatsheet](cheatsheet.md). It has the simple idea of each note in one line.
2. In each note, read "What it is" and "Why?" first. They tell you what the idea is and why we use it. Before an interview, read "When to bring it up?" and "How to introduce it?" in each concept and technology note. The details come after.
3. To learn a pattern, read the files in `patterns/` in sequence.
4. When a pattern uses a general topic (for example, CAP or caching), follow the link to `concepts/`.
5. For a deep dive into one tool (for example, Temporal), read `technologies/`.
6. To practice, read a sample problem in `problems/`. It shows how the patterns work together.
7. At the end of each note, answer the "Check yourself" questions before you open the answers. If you cannot answer one, read its section again.
8. If a term is not clear, look in the [glossary](glossary.md). In each note, the first mention of an important term in each section links to the note that explains it.

## Contents

### Patterns

| # | Pattern | Use it when |
|---|---|---|
| 01 | [Scale reads](patterns/01-scale-reads.md) | There are many more reads than writes. |
| 02 | [Scale writes](patterns/02-scale-writes.md) | One database server cannot accept all writes. |
| 03 | [Deal with contention](patterns/03-contention.md) | Many users change the same data at the same time. |
| 04 | [Handle large blobs](patterns/04-large-blobs.md) | Users upload or download large files. |
| 05 | [Manage long-running tasks](patterns/05-long-running-tasks.md) | A task takes longer than approximately 1 second. |
| 06 | [Real-time updates](patterns/06-real-time-updates.md) | Users must see changes immediately. |
| 07 | [Multi-step processes](patterns/07-multi-step-processes.md) | A process has many steps across services, and each step can fail. |
| 08 | [Proximity search](patterns/08-proximity-search.md) | Users search for objects near a location. |

### Concepts

| Concept | Used by |
|---|---|
| [Requirements](concepts/requirements.md) | All problems |
| [Replication](concepts/replication.md) | 01 |
| [CAP and PACELC](concepts/cap-and-pacelc.md) | 01, 03 |
| [Caching and caching patterns](concepts/cache.md) | 01 |
| [Redis expiration and eviction](concepts/redis-eviction.md) | 01 |
| [Idempotency](concepts/idempotency.md) | 05, 07 |
| [Retries](concepts/retries.md) | 05, 07 |
| [Circuit breakers](concepts/circuit-breakers.md) | 07 |
| [Threads and workers](concepts/threads-and-workers.md) | 05, 07 |
| [Message queues](concepts/message-queues.md) | 02, 05, YouTube |
| [Load balancing](concepts/load-balancing.md) | 01, 02, 06, YouTube |
| [Sharding](concepts/sharding.md) | 02, 03, YouTube |
| [Consistent hashing](concepts/consistent-hashing.md) | 02, Sharding, Load balancing, Caching |
| [Database indexes](concepts/database-indexes.md) | 01, 08, Sharding |
| [Real-time collaboration](concepts/real-time-collaboration.md) | 06 |
| [HTTP](concepts/http.md) | 05, 06, REST, RPC |
| [HTTPS](concepts/https.md) | Load balancing |
| [REST](concepts/rest.md) | All API designs, RPC |
| [RPC](concepts/rpc.md) | gRPC |

### Technologies

Patterns and concepts hold generic knowledge. Technology files show how one tool implements that knowledge. Each technology file starts with a table that links each tool feature to its generic note.

| Technology | Used by |
|---|---|
| [Temporal](technologies/temporal.md) | 07 |
| [Kafka](technologies/kafka.md) | Message queues, 06 |
| [RabbitMQ](technologies/rabbitmq.md) | Message queues |
| [Amazon SQS](technologies/sqs.md) | Message queues, 05 |
| [gRPC](technologies/grpc.md) | RPC, Load balancing |

### Sample problems

| Problem | Patterns |
|---|---|
| [YouTube](problems/youtube.md) | 01, 02, 04, 05, 06, 07 |

### Reference

- [Cheatsheet](cheatsheet.md): all patterns on one page.
- [Glossary](glossary.md): the meaning of each technical name.

## Folder structure

```text
system-design-notes/
├── README.md            This file: the index
├── cheatsheet.md        All patterns on one page
├── glossary.md          Technical names and their meanings
├── CONTRIBUTING.md      Writing rules and file structure
├── CLAUDE.md            Instructions for Claude when it adds notes
├── patterns/            One file for each design pattern
├── concepts/            General topics that many patterns use
├── technologies/        Deep dives into one tool, for example Temporal
├── problems/            Sample interview problems
├── templates/           Start files for new notes
├── images/              SVG pictures, one folder for each note folder
└── scripts/             check-links.py, and the scripts that make the pictures (pictures/)
```

## Add a new note

1. Copy a file from `templates/`.
2. Write the note. Follow the rules in [CONTRIBUTING.md](CONTRIBUTING.md).
3. Add a link to the note in the "Contents" section of this file.
4. Add new technical names to the [glossary](glossary.md).

If you use Claude Code, give it your rough notes. It follows [CLAUDE.md](CLAUDE.md) and does these steps for you.

## Sources

| Source | Notes that use it |
|---|---|
| Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA) | All patterns, YouTube problem |
| [Redis documentation: Key eviction](https://redis.io/docs/latest/develop/reference/eviction/) | Redis expiration and eviction |
| Video: [Temporal In System Design Interviews](https://www.youtube.com/watch?v=xKgx4XykUp0) | Temporal, 07 |
| [Temporal documentation](https://docs.temporal.io/) | Temporal |
| [Stripe: Idempotent requests](https://docs.stripe.com/api/idempotent_requests) | Temporal, Idempotency |
| Video: [Real-Time Collaboration Explained - System Design](https://www.youtube.com/watch?v=EX5uZV3Tzss) | Real-time collaboration |
| Video: [Message Queues in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=1ISRd0bS714) | Message queues |
| [Apache Kafka documentation and KIPs](https://kafka.apache.org/) | Kafka |
| [RabbitMQ documentation](https://www.rabbitmq.com/docs) | RabbitMQ |
| [Amazon SQS quotas](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/quotas-messages.html) | Amazon SQS |
| [AWS Builders' Library: Timeouts, retries and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) | Retries |
| [Google SRE book: Handling overload](https://sre.google/sre-book/handling-overload/) | Retries |
| [Martin Fowler: CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html) | Circuit breakers |
| [Envoy: Circuit breaking](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/circuit_breaking) | Circuit breakers |
| [Amazon DynamoDB paper (USENIX ATC 2022)](https://www.usenix.org/conference/atc22/presentation/elhemali) | Replication, Consistent hashing |
| [Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) | Replication, 03 |
| [Amazon S3: Download and upload objects with presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) | 04 |
| Video: [Sharding in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=L521gizea4s) | Sharding |
| [MongoDB documentation: Sharding](https://www.mongodb.com/docs/manual/sharding/) | Sharding |
| [Apache Cassandra documentation: Dynamo](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) | Sharding, Consistent hashing |
| Video: [Consistent Hashing: Easy Explanation for System Design Interviews](https://www.youtube.com/watch?v=vccwdhfqIrI) | Consistent hashing |
| [Amazon Dynamo paper (SOSP 2007)](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) | Consistent hashing |
| [Redis Cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) | Consistent hashing |
| [PostgreSQL documentation: Index types](https://www.postgresql.org/docs/current/indexes-types.html) | Database indexes |
| [PostgreSQL documentation: pg_trgm](https://www.postgresql.org/docs/current/pgtrgm.html) | Database indexes |
| [MySQL documentation: Multiple-column indexes](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html) | Database indexes |
| [MySQL documentation: Creating spatial indexes](https://dev.mysql.com/doc/refman/8.4/en/creating-spatial-indexes.html) | Database indexes |
| [SQLite documentation: The R*Tree module](https://www.sqlite.org/rtree.html) | Database indexes |
| [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110) | HTTP, HTTPS, REST |
| [MDN: Evolution of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Evolution_of_HTTP) | HTTP |
| [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) | HTTPS |
| [RFC 6455: The WebSocket Protocol](https://www.rfc-editor.org/rfc/rfc6455) | 06 |
| [WHATWG HTML: Server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html) | 06 |
| [MDN: EventSource](https://developer.mozilla.org/en-US/docs/Web/API/EventSource) | 06 |
| [Roy Fielding: REST (dissertation, chapter 5)](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm) | REST |
| [gRPC documentation](https://grpc.io/docs/) | RPC, gRPC |
| [Protocol Buffers: proto3 language guide](https://protobuf.dev/programming-guides/proto3/) | gRPC |
| [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) | Requirements |
