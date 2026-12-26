# Database indexes

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

An index is a separate data structure that tells the database where the rows with a given value are. It works like the index at the back of a book.

- A database stores the rows in **pages** on disk. A page is a fixed-size block, for example 8 KB.
- To read a row, the database reads its page from disk into memory.
- Without an index, the database must read every page to find the matching rows. This is a **full table scan**.
- With an index, it reads a few index pages, and then only the pages that hold the matching rows.

## Why?

![Why an index: without an index, the database reads all 20 data pages; with an index, it reads 3 index pages and 1 data page](../images/concepts/idx-full-scan.svg)

- **Without it:** `SELECT * FROM users WHERE email = 'ana@x.com'` reads all pages of a table with 100 million rows. Each page read from disk adds latency.
- **With it:** The same query reads approximately 3 or 4 index pages and 1 data page.
- **Simple idea:** An index is a map from a value to the place of its row, so the database does not read the whole table.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| A query filters, joins or sorts on a column | "Get the orders of a user": index `user_id`. |
| Read-heavy workload | Index first, before replicas and a cache. See [01. Scale reads](../patterns/01-scale-reads.md). |
| "Find things near me" | A geospatial index. See [08. Proximity search](../patterns/08-proximity-search.md). |
| Search by words in a text | An inverted index, for example in a search engine. |
| Search by part of a name, or with typos | A trigram index. |

Say the index when you write the [data model](data-modeling.md). For each main query, tell which index it uses.

## How to introduce it?

1. **Start with the queries.** List the main queries and the columns that they filter or sort on.
2. **Select the index type** for each query: a B-tree for most queries, a geospatial index for location, an inverted index for words.
3. **Say the cost:** each index makes inserts, updates and deletes slower, and uses more storage. Index only the columns that the queries use. See [The cost: slower writes](#the-cost-slower-writes).

## Index types

| Query | Index type |
|---|---|
| `=`, `<`, `>`, `BETWEEN`, `ORDER BY`, prefix `LIKE 'abc%'` | [B-tree](#b-tree-index) (the usual default) |
| The same queries, with very many writes | [LSM tree](#lsm-tree) |
| `=` only, in memory | [Hash index](#hash-index) |
| Near a point, or inside an area | [Geospatial index](#geospatial-index) |
| Documents that contain some words | [Inverted index](#inverted-index) |
| Any part of a text (`'%abc%'`), or a name with typos | [Trigram index](#trigram-index) |
| Only some rows, the result of a function, analytics, logs, similar items | [Other index types](#other-index-types) |

### B-tree index

![B-tree index: the search for 42 goes from the root page to the middle leaf, and then to the row on data page 7](../images/concepts/idx-btree.svg)

A balanced, sorted tree of pages. Each page holds many sorted keys, often hundreds, and the pointers between them.

1. Read the root page. Compare the search key with the keys in the page, and follow the pointer for its range.
2. Do the same on each level, until you reach a leaf page.
3. The leaf holds the key and a pointer to the row. In some databases, the leaf holds the row itself. See [Heap or clustered storage](#heap-or-clustered-storage).

Each page holds many keys, so the tree is shallow. With 500 keys in each page, 3 levels hold 125 million keys. A lookup reads only 3 or 4 pages, and the top pages are usually already in memory.

The leaves are sorted and linked. Thus, a range query finds the first key, and then reads the next leaves in order.

| Pros | Cons |
|---|---|
| Equality, ranges, sorting and prefix search, in O(log n) | Does not help `LIKE '%abc%'`: the start of the text is unknown. |
| The usual default in relational databases | Each write must also update the tree. See [The cost: slower writes](#the-cost-slower-writes). |

**Use it when:** Almost always. It is the default index for most queries.

### LSM tree

![LSM tree: a write goes to a log and to a sorted table in memory; full tables become sorted files on disk; compaction merges the files; a read looks in memory first, and then in the files](../images/concepts/idx-lsm.svg)

An LSM tree (log-structured merge tree) is the main alternative to a B-tree. It does not change old pages on disk. It only adds new data.

1. **Write:** Add the change to a log on disk, and put it in a sorted table in memory. The log protects the data from a crash.
2. **Flush:** When the table in memory is full, write it to disk as one sorted file. This file never changes.
3. **Compaction:** In the background, merge the small files into larger files, and remove the old versions.
4. **Read:** Look in memory first, and then in the files. A **Bloom filter** for each file tells that a key is definitely not there, so the read skips that file.

| Pros | Cons |
|---|---|
| Fast writes: it adds data in large blocks, and does not change random pages. | A read can need to look in many files. |
| Sorted files, so range queries are possible. | Compaction uses CPU and disk in the background. If it is too slow, reads become slower. |

**Use it when:** The system has very many writes: messages, events, metrics, logs. Examples: Cassandra, RocksDB.

**B-tree or LSM tree?** Use a B-tree for most systems, and when reads are more important. Use an LSM tree when one B-tree database cannot accept all the writes. You usually select it with the database, not for each table. See [02. Scale writes](../patterns/02-scale-writes.md).

### Hash index

![Hash index: hash(email) gives the bucket, and the bucket points to the row; equality reads one bucket, but a range or a sort is not possible](../images/concepts/idx-hash.svg)

A hash table: `hash(key)` gives a bucket, and the bucket holds a pointer to the row.

| Pros | Cons |
|---|---|
| Equality lookup in O(1) | No ranges and no sorting. Near values go to random buckets. |
| Simple | A B-tree is almost as fast for equality, and it also does ranges. |

**Use it when:** You only look up exact keys, usually in memory. A key-value store or a cache works this way: the key gives the place of the value.

### Geospatial index

![Why a normal index is slow for near me: an index on latitude finds a horizontal band, an index on longitude finds a vertical band, and only a few points are in both](../images/concepts/idx-2d.svg)

**The problem:** A B-tree sorts by one value. Location has 2 values: latitude and longitude.

- An index on latitude finds all points in a horizontal band, around the whole world.
- An index on longitude finds all points in a vertical band.
- The database must merge the two large lists, but only a few points are in both.

A geospatial index keeps the points that are near on the map near in the index. There are 3 common types.

#### Geohash

![Geohash: a grid of named cells; search the user's cell and its 8 neighbors](../images/patterns/geohash.svg)

![Geohash in a B-tree: the places in cell 9q3 are next to each other in the sorted index, so LIKE '9q3%' reads one range](../images/concepts/idx-geohash-btree.svg)

Encode latitude and longitude into one short string. Each extra character makes the cell smaller. Near places usually share a prefix.

1. Store the geohash of each place in a column with a usual B-tree index.
2. To search a cell, search its prefix, for example `LIKE '9q3%'`. The B-tree reads one range.
3. Also search the 8 cells around the user's cell. A near place can be just across the edge.

| Pros | Cons |
|---|---|
| Works with a usual B-tree, in any database | Near points on two sides of a cell edge have different prefixes. |
| Simple to build and to update | All cells at one length have the same size, also where there are few points. |

**Use it when:** You want a simple location search in a database that has no spatial index.

#### Quadtree

![Quadtree: with k = 4, the map with 9 points is divided into 4 cells, and the cell with 6 points is divided again](../images/concepts/idx-quadtree-split.svg)

![Quadtree search: small cells in the dense city area; the search checks only the cells that the search circle touches](../images/patterns/quadtree.svg)

1. Select k, the maximum number of points in one cell, for example k = 100.
2. Start with the whole map as one cell.
3. When a cell has more than k points, divide it into 4 cells. Do this again for each new cell.
4. To search, check only the points in the cells that the search area touches.

| Pros | Cons |
|---|---|
| The cell size follows the density: small cells in cities, big cells in the countryside | More complex to build, and to update when points move |
| Fast search in dense areas | Usually kept in memory by the application, not in a database |

**Use it when:** The density is very different from area to area, and you can keep the tree in memory.

#### R-tree

![R-tree: near objects grouped in bounding rectangles; the search opens only the rectangles it touches](../images/patterns/r-tree.svg)

1. Put near objects into one bounding rectangle.
2. Put near rectangles into a bigger rectangle. This makes a tree, like a B-tree for 2D.
3. To search, open only the rectangles that the search area touches.

| Pros | Cons |
|---|---|
| Works for shapes and areas, not only points | More complex than a geohash |
| Many databases with spatial support use it, so you do not build it yourself | Rectangles can overlap, so a search can open several of them |

**Use it when:** You use a database with a spatial index, or you store shapes and areas. This is the usual choice in production.

How to use these in an interview: [08. Proximity search](../patterns/08-proximity-search.md).

### Inverted index

![Inverted index: split each document into words; each word points to the documents that contain it; red jacket gives doc 3](../images/concepts/idx-inverted.svg)

Split each document into words. For each word, keep the list of documents that contain it. To search several words, read the list of each word, and keep the documents in all the lists.

| Pros | Cons |
|---|---|
| Fast search for words in a large amount of text | Finds whole words only, not any part of a word. |
| Supports ranking: which documents match best | A large index. Each new document updates the list of each of its words. |

**Use it when:** Full-text search: search posts, products or messages by words.

#### External search engine

Use a search engine, for example Elasticsearch or OpenSearch, for full-text search with ranking when the database is not sufficient.

- **It is a second copy of the data.** The database stays the source, and the search results can be stale for a short time.
- **Send the changes to it with [change data capture](cache.md#the-dual-write-problem).** Do not write to the two systems from the app, because one write can fail.
- **More:** For typos, word forms and scale, see [Search](search.md).

### Trigram index

![Trigram index: jonathan and jonatan share 6 trigrams; for '%nath%', the index finds rows 1 and 3](../images/concepts/idx-trigram.svg)

Split the text into all its pieces of 3 characters (**trigrams**). Then keep an inverted index from each trigram to the rows that contain it.

- **Any part of a text:** For `'%nath%'`, look up the trigrams `nat` and `ath`. Check only the rows that have both.
- **Typos:** Two words that share many trigrams are similar. "jonathan" and "jonatan" share 6 trigrams. Thus, a name search still finds a match when the spelling is not exact.

| Pros | Cons |
|---|---|
| Finds `'%abc%'` without a full table scan | Much larger than a B-tree: each text gives many trigrams. |
| Finds similar spellings | A search text with fewer than 3 characters gives no full trigram, so the index helps little. |

**Use it when:** Search by part of a name, an email or a product code, or search with typos.

### Other index types

| Index | What it does | Example query | Use it when |
|---|---|---|---|
| Unique | Prevents duplicate values. | `INSERT INTO users (email) VALUES ('ana@x.com')` fails the second time. | A value must occur one time only: one account for each email. |
| Partial | Indexes only some rows, so it is small and makes fewer writes. | `WHERE status = 'pending'` | The queries always need the same small part of the table, for example the open orders. |
| Expression | Indexes the result of a function. | `WHERE lower(email) = 'ana@x.com'` | The query uses a function on the column. |
| Bitmap | Keeps one list of bits for each value. | `WHERE region = 'west' AND channel = 'web'` | Analytics with few writes, on columns with few different values. |
| Block range | Stores the minimum and maximum of each group of pages, and skips the groups that cannot match. | `WHERE created_at > '2026-12-01'` | Very large tables in time order, for example logs. |
| Vector | Finds the most similar items. The result is approximate. | "The 10 products most similar to this one" | Semantic search and recommendations. |

Not all databases have all these types.

## Heap or clustered storage

This tells how the table itself is stored.

![Heap or clustered: in a heap, the rows have no order and each index points to a row; with a clustered index, the rows are in key order and other indexes point to the key](../images/concepts/idx-heap-clustered.svg)

| | Heap | Clustered index |
|---|---|---|
| Order of the rows | No order | The order of the key |
| How many for each table | One heap, with many indexes | Only one, because the rows can have only one order |
| What the other indexes point to | The place of the row | The key of the clustered index |
| Good for | Fast inserts | Reads by the key, and ranges of the key |
| Example | PostgreSQL | SQL Server, when the table has a clustered index |

## The cost: slower writes

![The cost of an index: one insert writes the table and 3 indexes; an update moves an entry to a different page](../images/concepts/idx-write-cost.svg)

An index makes reads faster, but each write must also change each index.

| Write | Extra work for each index |
|---|---|
| Insert | Add 1 entry at its sorted place. A table with 3 indexes needs 4 writes for 1 row. |
| Delete | Remove the entry. |
| Update of an indexed column | Delete the old entry, and insert the new entry at its sorted place, often in a different page. |
| Update of other columns | Usually no change to that index. In some databases, an update writes a new version of the row, so each index can need a new entry. |
| Any write to a full page | A B-tree splits the full page into 2 pages. This adds more writes. |

Also:

- Each index uses disk. It also uses memory, because the database keeps its hot pages in the cache.
- The writes to the indexes are part of the transaction, so each index adds latency to each write.
- A trigram index or an inverted index changes many entries for one row: one entry for each trigram or word.

| Workload | What to do |
|---|---|
| Read-heavy, for example a news feed | Add an index for each main query. The faster reads are worth the slower writes. |
| Write-heavy, for example location updates or logs | Keep only the indexes that the main queries need. See [02. Scale writes](../patterns/02-scale-writes.md). |
| Load a large amount of data at one time | Load the data first, and create the indexes after. One build is faster than millions of single updates. |

## Design rules

### Composite index

![Composite index on (user_id, created_at): WHERE user_id = 7 reads one range; WHERE created_at alone finds rows spread across the index](../images/concepts/idx-composite.svg)

A composite index is one index on several columns, for example `(user_id, created_at)`. It sorts by the first column, and by the next column only inside each value of the first.

- `WHERE user_id = 7`: the rows are next to each other. The index reads one range.
- `WHERE user_id = 7 AND created_at > 'Feb 15'`: also one range, inside user 7.
- `WHERE created_at > 'Feb 15'` alone: the rows are spread across the index. The database cannot use it to find them.

**Rule:** A composite index works only for its leftmost columns. Put the column that the queries always filter on first.

### Other rules

| Rule | Reason |
|---|---|
| Index the columns that your queries filter, join or sort on. | An index helps only the queries that use its columns. |
| **Covering index:** add all the columns that a query reads to the index. | The database answers from the index only, without the data pages. |
| Do not index a column with few different values, for example a `true`/`false` column. | The index still points to half of the rows, so a full table scan can be faster. Exceptions: a partial index on a rare value, and a bitmap index for analytics. |
| Do not add indexes that no query uses. | Each insert, update and delete must also update each index, and each index uses storage. |

## Check yourself

<details>
<summary>1. Without an index, what does the database do for <code>WHERE email = 'ana@x.com'</code>?</summary>

A full table scan. It reads every page of the table from disk to find the matching rows.
</details>

<details>
<summary>2. Why is a B-tree only 3 or 4 levels deep, also for 100 million rows?</summary>

Each page holds hundreds of keys, so each level multiplies the number of keys by hundreds. With 500 keys in each page, 3 levels hold 125 million keys.
</details>

<details>
<summary>3. Why not use a hash index for <code>WHERE created_at > '2026-01-01'</code>?</summary>

A hash puts near values in random buckets, so the buckets have no order. A range query must read all rows. Use a B-tree.
</details>

<details>
<summary>4. You have an index on latitude and an index on longitude. Why is "near me" still slow?</summary>

Each index finds a long band of points around the world. The database must merge two large lists to find the few points in both. A geospatial index keeps near points together.
</details>

<details>
<summary>5. Which index helps <code>WHERE name LIKE '%nath%'</code>? Which index helps a search for the words "red jacket"?</summary>

A trigram index for any part of a text. An inverted index for whole words. A B-tree helps neither, because the start of the text is unknown.
</details>

<details>
<summary>6. You have the index <code>(user_id, created_at)</code>. Does it help <code>WHERE created_at > '2026-01-01'</code>?</summary>

No. A composite index works only for its leftmost columns. The query does not filter on `user_id`, so the database cannot use the index to find the rows.
</details>

<details>
<summary>7. A table has 5 indexes and receives 50,000 inserts each second. What is the problem, and what do you do?</summary>

Each insert also writes 1 entry in each of the 5 indexes, so the database does 6 writes for each row. Remove the indexes that no main query uses, and keep only the necessary ones.
</details>

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [08. Proximity search](../patterns/08-proximity-search.md)
- [Sharding](sharding.md)
- [Caching and caching patterns](cache.md)

## Sources

- [PostgreSQL documentation: Index types](https://www.postgresql.org/docs/current/indexes-types.html)
- [PostgreSQL documentation: pg_trgm (trigrams)](https://www.postgresql.org/docs/current/pgtrgm.html)
- [MySQL documentation: Multiple-column indexes](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html)
- [MySQL documentation: Creating spatial indexes](https://dev.mysql.com/doc/refman/8.4/en/creating-spatial-indexes.html)
- [SQLite documentation: The R*Tree module](https://www.sqlite.org/rtree.html)
- PostgreSQL documentation: [Unique indexes](https://www.postgresql.org/docs/current/indexes-unique.html), [Partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html), [Indexes on expressions](https://www.postgresql.org/docs/current/indexes-expressional.html), [BRIN (block range)](https://www.postgresql.org/docs/current/brin.html), [Heap and index-only scans](https://www.postgresql.org/docs/current/indexes-index-only-scans.html)
- [Oracle documentation: Indexes (bitmap)](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/indexes-and-index-organized-tables.html)
- [Microsoft SQL Server documentation: Clustered and nonclustered indexes](https://learn.microsoft.com/en-us/sql/relational-databases/indexes/clustered-and-nonclustered-indexes-described)
- [Apache Cassandra documentation: Storage engine](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html) and [Bloom filters](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/bloom_filters.html)
- [RocksDB overview](https://github.com/facebook/rocksdb/wiki/RocksDB-Overview)
- [pgvector: Vector search for PostgreSQL](https://github.com/pgvector/pgvector)
- [Elastic documentation: Near real-time search](https://www.elastic.co/docs/manage-data/data-store/near-real-time-search)
