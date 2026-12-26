# Search

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Full-text search finds the documents that contain some words, and puts the best matches first. A search engine, for example Elasticsearch, is a separate system that is made for this work.

## Why?

- **Without it:** The query `LIKE '%jacket%'` reads each row of the table (a full table scan). It also finds nothing when the user makes a typo.
- **With it:** The engine looks up each word in an [inverted index](database-indexes.md#inverted-index), so it finds the documents quickly.
- **Simple idea:** Prepare a list of words in advance. Each word points to the documents that contain it.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Search by words in a text | Find tweets, products or events by a keyword |
| Ranking | The best match must be first. |
| Typos and different word forms | "jaket", "running" and "run" |

**Do not add a search engine too early.** PostgreSQL has full-text search with a GIN index, which is an inverted index. This can be sufficient for a small system, and there is no second copy of the data.

## How to introduce it?

1. **Say why the database is not sufficient:** `LIKE '%word%'` reads the full table.
2. **Start with the search in your database** if the system is small.
3. **Add a search engine** for many documents, ranking or typos. Name the inverted index.
4. **Tell how the data gets there:** [change data capture](cache.md#the-dual-write-problem) from the main database.

**The downside:** The engine holds a copy of the data, so the results can be stale for a short time. It is also one more system to operate.

## How it finds words

The engine changes the text before it writes the index. It does the same to the words of the search.

| Term | What it does | Example |
|---|---|---|
| **Tokenization** | Splits the text into words (tokens) | "Red running shoes" → "red", "running", "shoes" |
| **Stemming** | Changes a word to its base form | "running" → "run" |
| **Fuzzy search** | Accepts typos. It finds words with a small **edit distance**: the number of letters that you must change, add or remove. | "jaket" finds "jacket" (1 change) |

**Find a part of a word?** An inverted index finds whole words. For a part of a word, use a [trigram index](database-indexes.md#trigram-index).

## How it scales

- **[Shards](sharding.md):** Divide the index across many servers. A search asks all the shards, and merges the results.
- **[Replicas](replication.md):** Copies of each shard serve more searches, and protect from a failed server.

**Keep the copy correct:** The main database stays the source of truth. Send each change to the engine with change data capture. If the index is lost, build it again from the database.

## Check yourself

<details>
<summary>1. Why is <code>LIKE '%word%'</code> slow on a large table?</summary>

A usual index is sorted by the start of the text, and here the start is unknown. Thus, the database reads each row.
</details>

<details>
<summary>2. A user searches "jaket". The product is "Red jackets". Which two techniques find it?</summary>

Stemming changes "jackets" to "jacket" in the index. Fuzzy search then accepts the typo, because "jaket" and "jacket" are different by only one letter.
</details>

<details>
<summary>3. A user changes a product name, but the search still shows the old name. Why?</summary>

The search engine is a copy, and the change did not arrive yet. The database is correct, and change data capture updates the index after a short time.
</details>

## Related

- [Database indexes](database-indexes.md): the inverted index and the trigram index.
- [08. Proximity search](../patterns/08-proximity-search.md): search by location.

## Sources

- [Hello Interview: Key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies)
- [Elastic documentation: Text analysis](https://www.elastic.co/docs/manage-data/data-store/text-analysis) and [stemming](https://www.elastic.co/docs/manage-data/data-store/text-analysis/stemming)
- [Elastic documentation: Fuzzy query (edit distance)](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-fuzzy-query)
- [Elastic documentation: Clusters, nodes and shards](https://www.elastic.co/docs/deploy-manage/distributed-architecture/clusters-nodes-shards)
- [PostgreSQL documentation: Index types for text search](https://www.postgresql.org/docs/current/textsearch-indexes.html)
