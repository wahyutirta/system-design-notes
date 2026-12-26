# System design notes

Learn system design for interviews: one Twitter design that grows, one problem at a time.

**[My progress](PROGRESS.md)** · **[Cheatsheet](cheatsheet.md)** · **[Glossary](glossary.md)**

## Learning path

![Learning path in 9 stages: method, simple design, fast feed, many writes, background work, video, live updates, other problems, and a test](images/concepts/learning-path.svg)

**Start here: [Delivery framework](concepts/delivery-framework.md).** Each note on the path links to the next one.

| Stage | The problem | Read | Know first |
|---|---|---|---|
| **1. Method** | "Design Twitter." Where do I start? | [Delivery framework](concepts/delivery-framework.md) → [Requirements](concepts/requirements.md) → [Capacity estimation](concepts/capacity-estimation.md) → [Core entities](concepts/core-entities.md) → [API design](concepts/api-design.md) | Nothing |
| **2. Simple design** | Make each endpoint work. | [High-level design](concepts/high-level-design.md) | [HTTP](concepts/http.md), [REST](concepts/rest.md), [Load balancing](concepts/load-balancing.md), [Data modeling](concepts/data-modeling.md), [Database indexes](concepts/database-indexes.md) |
| **3. Fast feed** | The feed must load in less than 200 ms. | [01. Scale reads](patterns/01-scale-reads.md) | [Caching](concepts/cache.md), [Replication](concepts/replication.md), [CAP and PACELC](concepts/cap-and-pacelc.md) |
| **4. Many writes** | One tweet goes to 10 million followers. | [Fan-out](concepts/fan-out.md) → [02. Scale writes](patterns/02-scale-writes.md) | [Sharding](concepts/sharding.md), [Message queues](concepts/message-queues.md) |
| **5. Background work** | The user sees "Posted". Who does the remaining work? | [05. Long-running tasks](patterns/05-long-running-tasks.md) | [Threads and workers](concepts/threads-and-workers.md), [Idempotency](concepts/idempotency.md), [Retries](concepts/retries.md) |
| **6. Video** | Users upload 10 TB of video each day. | [04. Large blobs](patterns/04-large-blobs.md) → [07. Multi-step processes](patterns/07-multi-step-processes.md) | [Circuit breakers](concepts/circuit-breakers.md) |
| **7. Live updates** | A user must see a new notification immediately. | [06. Real-time updates](patterns/06-real-time-updates.md) | Nothing new |
| **8. Other problems** | Two users buy the last seat. Find a driver near me. | [03. Contention](patterns/03-contention.md) → [08. Proximity search](patterns/08-proximity-search.md) | Nothing new |
| **9. Test yourself** | Design YouTube without the notes. | [YouTube](problems/youtube.md) | All the stages |

### How to study one stage

1. **Read the problem** in the table.
2. **Try to solve it** before you read. Write your answer in the [Twitter worksheet](problems/twitter.md).
3. **Read the note.** Start with the problem or "What it is", then "Why?". Open a "Know first" note only if you do not know the topic.
4. **Correct your answer** in the worksheet.
5. **Answer "Check yourself"** before you open the answers. If you cannot answer a question, read its section again.

**Before an interview:** Read the [cheatsheet](cheatsheet.md). Then read "When to bring it up?" and "How to introduce it?" in the concept notes, and "Interview tip" in the patterns.

**A term is not clear?** Look in the [glossary](glossary.md). **A deep dive into one tool?** Read `technologies/`, for example [Temporal](technologies/temporal.md).

## Contents

All the notes, by type. Use this list to find one topic.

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
| [Delivery framework](concepts/delivery-framework.md) | All problems |
| [Requirements](concepts/requirements.md) | All problems |
| [Capacity estimation](concepts/capacity-estimation.md) | All problems, 02 |
| [Numbers to know](concepts/numbers-to-know.md) | All problems, Capacity estimation, Sharding, Caching, Message queues |
| [Core entities](concepts/core-entities.md) | All problems, API design |
| [API design](concepts/api-design.md) | All problems |
| [Data modeling](concepts/data-modeling.md) | All problems, 01, Sharding |
| [High-level design](concepts/high-level-design.md) | All problems |
| [Key technologies](concepts/key-technologies.md) | All problems, High-level design |
| [API gateway](concepts/api-gateway.md) | All API designs, Load balancing |
| [Fan-out](concepts/fan-out.md) | 01, 02, 05, Twitter |
| [Replication](concepts/replication.md) | 01 |
| [CAP and PACELC](concepts/cap-and-pacelc.md) | 01, 03 |
| [Caching and caching patterns](concepts/cache.md) | 01 |
| [Redis expiration and eviction](concepts/redis-eviction.md) | 01 |
| [Idempotency](concepts/idempotency.md) | 05, 07 |
| [Retries](concepts/retries.md) | 05, 07 |
| [Circuit breakers](concepts/circuit-breakers.md) | 07 |
| [Threads and workers](concepts/threads-and-workers.md) | 05, 07 |
| [Message queues](concepts/message-queues.md) | 02, 05, YouTube |
| [Streams](concepts/streams.md) | 07, Message queues, Kafka |
| [Load balancing](concepts/load-balancing.md) | 01, 02, 06, YouTube |
| [Sharding](concepts/sharding.md) | 02, 03, YouTube |
| [Consistent hashing](concepts/consistent-hashing.md) | 02, Sharding, Load balancing, Caching |
| [Database indexes](concepts/database-indexes.md) | 01, 08, Sharding |
| [Search](concepts/search.md) | Database indexes |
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
| [Twitter](problems/twitter.md) (in progress) | 01, 02, 04, 05, 06, 07 |
| [YouTube](problems/youtube.md) | 01, 02, 04, 05, 06, 07 |

All notes use ASD-STE100 Simplified Technical English (STE). See [CONTRIBUTING.md](CONTRIBUTING.md) for the writing rules.

## Folder structure

<details>
<summary>Show the folders</summary>

```text
system-design-notes/
├── README.md            This file: the learning path and the index
├── PROGRESS.md          My learning progress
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

</details>

## Add a new note

<details>
<summary>Show the steps</summary>

1. Copy a file from `templates/`.
2. Write the note. Follow the rules in [CONTRIBUTING.md](CONTRIBUTING.md).
3. Add a link to the note in the "Contents" section of this file.
4. Add new technical names to the [glossary](glossary.md).

If you use Claude Code, give it your rough notes. It follows [CLAUDE.md](CLAUDE.md) and does these steps for you.

</details>

## Sources

<details>
<summary>Show all the sources</summary>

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
| [Amazon DynamoDB paper (USENIX ATC 2022)](https://www.usenix.org/conference/atc22/presentation/elhemali) | Replication, Consistent hashing, Sharding |
| [Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) | Replication, 03 |
| [Amazon S3: Download and upload objects with presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) | 04 |
| Video: [Sharding in System Design Interviews w/ Meta Staff Engineer](https://www.youtube.com/watch?v=L521gizea4s) | Sharding |
| [MongoDB documentation: Sharding](https://www.mongodb.com/docs/manual/sharding/) | Sharding |
| [Apache Cassandra documentation: Dynamo](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) | Sharding, Consistent hashing |
| Video: [Consistent Hashing: Easy Explanation for System Design Interviews](https://www.youtube.com/watch?v=vccwdhfqIrI) | Consistent hashing |
| [Amazon Dynamo paper (SOSP 2007)](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) | Consistent hashing |
| [Redis Cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) | Consistent hashing, CAP and PACELC |
| [Vitess documentation: Sharding](https://vitess.io/docs/24.0/reference/features/sharding/) | Sharding |
| [Citus documentation: Concepts](https://docs.citusdata.com/en/stable/get_started/concepts.html) | Sharding |
| [Google Spanner documentation: Schema and data model](https://docs.cloud.google.com/spanner/docs/schema-and-data-model) | Sharding |
| [Hello Interview: Sharding](https://www.hellointerview.com/learn/system-design/core-concepts/sharding) | Sharding |
| [Hello Interview: Consistent hashing](https://www.hellointerview.com/learn/system-design/core-concepts/consistent-hashing) | Consistent hashing |
| [Hello Interview: CAP theorem](https://www.hellointerview.com/learn/system-design/core-concepts/cap-theorem) | CAP and PACELC |
| [Amazon DynamoDB documentation: Read consistency](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html) | CAP and PACELC |
| [Werner Vogels: Eventually consistent](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html) | CAP and PACELC |
| [PostgreSQL documentation: Index types](https://www.postgresql.org/docs/current/indexes-types.html) | Database indexes |
| [PostgreSQL documentation: Indexes](https://www.postgresql.org/docs/current/indexes.html) (unique, partial, expression, block range, index-only scans) | Database indexes |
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
| [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) | Delivery framework, Requirements, Capacity estimation, Core entities, API design, High-level design |
| [Hello Interview: Numbers to know](https://www.hellointerview.com/learn/system-design/core-concepts/numbers-to-know) | Numbers to know |
| [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832) | Numbers to know |
| [Redis documentation: Benchmarks](https://redis.io/docs/latest/operate/oss_and_stack/management/optimization/benchmarks/) | Numbers to know |
| [EDB: pgbench benchmark of PostgreSQL 12](https://www.enterprisedb.com/blog/pgbench-performance-benchmark-postgresql-12-and-edb-advanced-server-12) | Numbers to know |
| [Amazon RDS documentation: Storage](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Storage.html) | Numbers to know |
| [LinkedIn: Kafka benchmark](https://engineering.linkedin.com/kafka/benchmarking-apache-kafka-2-million-writes-second-three-cheap-machines) | Numbers to know |
| [Apache Kafka blog: More partitions in one cluster](https://blogsarchive.apache.org/kafka/entry/apache-kafka-supports-more-partitions) | Kafka |
| [Confluent documentation: KRaft overview](https://docs.confluent.io/platform/current/kafka-metadata/kraft.html) | Kafka |
| [Hello Interview: Common patterns](https://www.hellointerview.com/learn/system-design/in-a-hurry/patterns) | 02, 03, 06, 07, 08 |
| [Temporal documentation: Activity definition](https://docs.temporal.io/activity-definition) | 07 |
| [AWS Step Functions documentation: Standard and Express workflows](https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html) | 07 |
| [Microsoft Azure Architecture Center: Event sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) | 07, Streams |
| [Hello Interview: Key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies) | Key technologies, API gateway, Search, Streams, Data modeling |
| [Microsoft Azure Architecture Center: API gateways](https://learn.microsoft.com/en-us/azure/architecture/microservices/design/gateway) | API gateway |
| [Amazon API Gateway documentation](https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html) | API gateway |
| [Elastic documentation: Text analysis](https://www.elastic.co/docs/manage-data/data-store/text-analysis) (also stemming, fuzzy query, shards) | Search |
| [PostgreSQL documentation: Index types for text search](https://www.postgresql.org/docs/current/textsearch-indexes.html) | Search |
| [PostgreSQL documentation: JSON types](https://www.postgresql.org/docs/current/datatype-json.html) | Data modeling |
| [Apache Flink documentation: Windows](https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/) | Streams |
| [Amazon Kinesis Data Streams: Key concepts](https://docs.aws.amazon.com/streams/latest/dev/key-concepts.html) | Streams |
| [Redis documentation: Distributed locks](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/) | 03 |
| [Salvatore Sanfilippo: Is Redlock safe?](https://antirez.com/news/101) | 03 |
| [Redis documentation: Sorted sets](https://redis.io/docs/latest/develop/data-types/sorted-sets/) | Caching |
| [Amazon S3: Data durability](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DataDurability.html) | 04 |
| [Andy Warfield: Building and operating S3](https://www.allthingsdistributed.com/2023/07/building-and-operating-a-pretty-big-storage-system.html) | 04 |
| Prices: [Amazon S3](https://aws.amazon.com/s3/pricing/) and [Amazon DynamoDB](https://aws.amazon.com/dynamodb/pricing/) | 04 |
| [RFC 3629: UTF-8](https://www.rfc-editor.org/rfc/rfc3629) | Capacity estimation |
| [PostgreSQL documentation: Joins between tables](https://www.postgresql.org/docs/current/tutorial-join.html) | Data modeling |
| [Amazon DynamoDB developer guide](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html) | Data modeling |
| [Apache Cassandra: RDBMS design compared with Cassandra](https://cassandra.apache.org/doc/latest/cassandra/developing/data-modeling/data-modeling_rdbms.html) | Data modeling |
| [Hello Interview: Data modeling](https://www.hellointerview.com/learn/system-design/core-concepts/data-modeling) | Data modeling |
| [Hello Interview: Networking essentials](https://www.hellointerview.com/learn/system-design/core-concepts/networking-essentials) | Load balancing, 06 |
| [Redisson documentation](https://redisson.pro/docs/data-and-services/collections/) | Caching |
| [Amazon DynamoDB Accelerator (DAX)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DAX.concepts.html) | Caching |
| [Cloudflare: Sometimes I cache](https://blog.cloudflare.com/sometimes-i-cache/) | Caching |
| [Oracle documentation: Indexes](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/indexes-and-index-organized-tables.html) | Database indexes |
| [Microsoft SQL Server documentation: Clustered and nonclustered indexes](https://learn.microsoft.com/en-us/sql/relational-databases/indexes/clustered-and-nonclustered-indexes-described) | Database indexes |
| [Apache Cassandra documentation: Storage engine](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html) | Database indexes |
| [RocksDB overview](https://github.com/facebook/rocksdb/wiki/RocksDB-Overview) | Database indexes |
| [pgvector](https://github.com/pgvector/pgvector) | Database indexes |
| [Elastic documentation: Near real-time search](https://www.elastic.co/docs/manage-data/data-store/near-real-time-search) | Database indexes |
| [RFC 7519: JSON Web Token (JWT)](https://www.rfc-editor.org/rfc/rfc7519) | API design |
| [RFC 6749: OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749) | API design |
| [RFC 6585: Status code 429](https://www.rfc-editor.org/rfc/rfc6585) | API design |
| [High Performance Browser Networking: Primer on latency and bandwidth](https://hpbn.co/primer-on-latency-and-bandwidth/) | 01 |
| [Hats Network: New York to London round trip](https://hatsnet.io/docs/network/latency/pairs/nyc-lon-rtt) | 01 |

</details>
