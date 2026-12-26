# Data modeling

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Data modeling decides how the database stores the [core entities](core-entities.md): which tables, which fields and which keys. It also includes the type of database: relational (SQL) or NoSQL.

## Why?

- **Without it:** The name of a user is in 5,000 rows. The user changes it, and some rows still show the old name.
- **With it:** Each fact has one clear place, and each main query is fast.
- **Simple idea:** Store each fact one time. Make a copy only when a frequent read is too slow.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| A request gets to the database in the [high-level design](high-level-design.md) | "Which tables do you need?" |
| "SQL or NoSQL?" | Payments, or a very large feed |
| A frequent read needs many joins | A feed that shows the name of each author |

## How to introduce it?

1. **Start with a relational database,** for example PostgreSQL. Change only for a clear reason.
2. **Start with a normalized model.** Write only the important fields.
3. **Name the main queries,** and the [index](database-indexes.md) that each one uses.
4. **Denormalize only the slow, frequent reads,** and tell the trade-off.

**The downside:** Each copy makes reads faster, but you must keep it correct.

## Relational or NoSQL?

| | Relational (SQL) | NoSQL |
|---|---|---|
| Data | Structured, with relations: users → orders → products | The structure changes frequently |
| Queries | Joins, and new queries later | Simple queries that you know first |
| Strength | Transactions and strong consistency | Very large scale on many servers |
| Use it for | Payments, bookings and most systems | The posts of a very large social app |
| Examples | PostgreSQL, MySQL | DynamoDB, Cassandra |

**Do not say "SQL cannot scale".** Replicas, a cache and [shards](sharding.md) scale a relational database too. Some NoSQL databases also have transactions.

### The 4 NoSQL types

| Type | How it stores data | Use it for | Examples |
|---|---|---|---|
| Key-value | One value for each key | Very fast reads and writes by key: sessions, carts | DynamoDB, Redis |
| Document | JSON documents with a flexible structure | Data that has different fields in each item: product catalogs | MongoDB |
| Column-family (wide-column) | Rows in partitions, sorted inside each partition | Very many writes: messages, events, metrics. See [LSM tree](database-indexes.md#lsm-tree). | Cassandra |
| Graph | Nodes, and the relations between them | Queries across many relations: friends of friends of friends | Neo4j |

- **A graph database is rarely necessary.** A Follow table in a relational database is usually sufficient, also for a social app.
- **A flexible structure is not always a reason for NoSQL.** PostgreSQL also has JSON columns (`jsonb`), and you can index them.

## Normalize or denormalize?

### Normalization

![Normalized: the posts table stores only the user ID, and a join gets the name from the one row in the users table](../images/concepts/normalized.svg)

Store each fact one time. Other tables point to it with an ID.

| Pros | Cons |
|---|---|
| No duplicate data. | You need joins to get the full data. |
| A change is necessary in only one place. | Joins are slow with very many rows or many [shards](sharding.md#cross-shard-operations). |

**Use it when:** You start a design. Joins are fast with an [index](database-indexes.md) and few rows.

### Denormalization

![Denormalized: each post holds a copy of the user name, so one read is sufficient, but a name change must update each copy](../images/concepts/denormalized.svg)

Copy the data to the place where the read needs it. This prevents the join.

| Pros | Cons |
|---|---|
| Fast reads: no join. | A change needs many updates. Example: a user changes their name. |
| | If one update fails, the copies do not agree. |

**Use it when:** Reads are frequent, and the data rarely changes. Also count the copies that must change. See [How to decide on a copy](#how-to-decide-on-a-copy).

**Another option:** Keep the normalized tables, and put the copy in a [cache](cache.md). The tables stay correct, and you can build the copy again. The cached copy can be stale for a short time.

### How to decide on a copy

Ask two questions: **How frequently does the data change? How many copies must change each time?**

| Data | Decision | Why |
|---|---|---|
| Author name | Keep it in the User table, and [cache](cache.md) the user data. | Names change rarely, but one change must update all the tweets of that user. |
| Order price | Save the price in the order. | If the product price changes later, the old order must not change. |
| Like count | Save `like_count` in the Tweet table. | Each read gets the number, and does not count all the rows in the Like table. |

**More about likes:**

- The Like table is still necessary. It prevents a second like from the same user, with a [unique index](database-indexes.md#other-index-types) on `user_id` and `tweet_id`.
- For a very popular tweet, add the likes [in batches](../patterns/02-scale-writes.md#step-4-batch-the-writes). Otherwise, all the likes change the same row.

## NoSQL: know your queries first

In a relational database, you model the data first. In many NoSQL databases, you list the queries first, because the key decides which queries are fast.

**Example: the posts of a social app**

![Partition key and sort key: the partition key user_id selects one partition, and the sort key keeps the posts of that user in time order](../images/concepts/partition-sort-key.svg)

- **Partition key** = `user_id`: selects where the data is stored. It does the same job as a [shard key](sharding.md#choose-a-shard-key). Many NoSQL databases use the word "partition" for a shard.
- **Sort key** = `created_at` and `post_id`: sorts the posts of one user.

**Why add `post_id`?** The two keys together must be unique. If a user makes two posts at the same moment, `created_at` alone gives them the same key. Then one post can replace the other.

| Query | Speed | Why |
|---|---|---|
| "Get the newest posts of user X" | Fast | It reads one partition, and the posts are already in order. |
| "Get all posts with hashtag Y" | Slow | It must scan the full table. |

**Fix for the hashtag query:** Make a second table, with the hashtag as the partition key and one small item for each post ID.

- **The cost:** Each post needs more writes: one for each hashtag.
- **The risk:** A very popular hashtag puts all its load on one partition. See [Hot spots](sharding.md#hot-spots).

## Check yourself

<details>
<summary>1. "SQL or NoSQL for a ticket booking system?"</summary>

Relational. Bookings need transactions and strong consistency, so that two users cannot buy the same seat.
</details>

<details>
<summary>2. Each post stores a copy of the author's name. What becomes faster, and what becomes more difficult?</summary>

The read of a post is faster, because it needs no join. A name change is more difficult, because it must update each post of that user.
</details>

<details>
<summary>3. The partition key is <code>user_id</code>. Why is "all posts with hashtag Y" slow, and what is the fix?</summary>

The posts with that hashtag are in many partitions, so the database scans the full table. Make a second table with the hashtag as the partition key and the post IDs as items.
</details>

<details>
<summary>4. A join is slow on a page that users open very frequently. What are your options?</summary>

First examine the index. Then denormalize the fields that this page needs, or keep the normalized tables and put the result in a cache.
</details>

## Related

- [Core entities](core-entities.md): the list of names that the model starts from.
- [Database indexes](database-indexes.md), [Sharding](sharding.md), [Caching](cache.md)
- [01. Scale reads](../patterns/01-scale-reads.md): when to denormalize.
- [03. Deal with contention](../patterns/03-contention.md): transactions for bookings.

## Sources

- [Hello Interview: Data modeling](https://www.hellointerview.com/learn/system-design/core-concepts/data-modeling)
- [PostgreSQL documentation: Joins between tables](https://www.postgresql.org/docs/current/tutorial-join.html)
- [Amazon DynamoDB: Core components (partition key and sort key)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)
- [Amazon DynamoDB: Transactions](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transactions.html)
- [Hello Interview: Key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies)
- [PostgreSQL documentation: JSON types](https://www.postgresql.org/docs/current/datatype-json.html)
- [Apache Cassandra: RDBMS design compared with Cassandra](https://cassandra.apache.org/doc/latest/cassandra/developing/data-modeling/data-modeling_rdbms.html)
