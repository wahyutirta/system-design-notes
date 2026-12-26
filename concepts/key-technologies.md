# Key technologies

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Key technologies are the building blocks of a design: databases, storage, queues, caches and more. For each category, you know one tool well, and you use it as your default.

## Why?

- **Without it:** You name a tool, but you cannot say why you selected it. Or, you compare many tools and lose time.
- **With it:** You select a default quickly, and give one reason that fits the problem.
- **Simple idea:** Know one tool in each category. Learn all the categories first, and then learn the details.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| You draw a new box in the [high-level design](high-level-design.md) | "The videos go to blob storage, for example S3." |
| "Why this tool?" | "Why PostgreSQL, and not DynamoDB?" |

## How to introduce it?

1. **Name the category first,** and then your tool: "I need a queue. I use SQS."
2. **Give one reason from this problem.** Do not compare SQL and NoSQL in general. Example: "I use PostgreSQL, because its transactions keep the orders correct."
3. **Say the main limit** of the tool, and how you handle it.

**The downside:** A tool that you do not know invites questions that you cannot answer. Use the tools that you know.

**What interviewers expect:**

| Level | Example: search |
|---|---|
| Mid level | "Elasticsearch is a search index" is sufficient. |
| Senior level | Also explain the [inverted index](database-indexes.md#inverted-index), and how the [search engine scales](search.md#how-it-scales). |

## The categories

| Category | Use it when | Default choice | Note |
|---|---|---|---|
| Relational database | Most systems: relations, transactions, joins | PostgreSQL | [Data modeling](data-modeling.md#relational-or-nosql) |
| NoSQL database | Very large scale, with simple queries that you know first | DynamoDB | [The 4 NoSQL types](data-modeling.md#the-4-nosql-types) |
| Blob storage | Large files: images, video, backups | Amazon S3 | [04. Large blobs](../patterns/04-large-blobs.md) |
| Search engine | Search by words, with ranking and typos | Elasticsearch | [Search](search.md) |
| API gateway | One entry point for many services | AWS API Gateway | [API gateway](api-gateway.md) |
| Load balancer | Many servers do the same work | NGINX | [Load balancing](load-balancing.md) |
| Queue | Work that can wait. One worker does each job. | Amazon SQS | [Message queues](message-queues.md), [Amazon SQS](../technologies/sqs.md) |
| Stream | Many consumers read the same events, or read them again | Kafka | [Streams](streams.md), [Kafka](../technologies/kafka.md) |
| Cache | The same data is read many times | Redis | [Caching](cache.md) |
| Distributed lock | Only one server can do a task for a short time | Redis | [Distributed lock](../patterns/03-contention.md#distributed-lock) |
| CDN | Static files for users in many locations | Amazon CloudFront | [01. Scale reads](../patterns/01-scale-reads.md#step-5-add-a-cdn) |

You can select a different tool in each category. The reason is more important than the name.

## Check yourself

<details>
<summary>1. "Why PostgreSQL for an order system?" Give a good answer in one sentence.</summary>

"I use PostgreSQL, because one transaction can save the order and decrease the stock together." Do not start a general comparison of SQL and NoSQL.
</details>

<details>
<summary>2. Five services must read each "order created" event. Queue or stream?</summary>

A stream, for example Kafka. Each service reads all the events at its own speed, and can read them again.
</details>

<details>
<summary>3. You know Redis well, but not Memcached. The interviewer asks for a cache. Which one do you name?</summary>

Redis. You can answer questions about it. The interviewer wants to see a good reason, not a specific tool.
</details>

## Related

- [High-level design](high-level-design.md): where the boxes go.
- [Numbers to know](numbers-to-know.md): what one server of each type can do.

## Sources

- [Hello Interview: Key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies)
