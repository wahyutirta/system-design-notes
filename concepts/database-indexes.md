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

Say the index when you write the data model. For each main query, tell which index it uses.

## How to introduce it?

1. **Start with the queries.** List the main queries and the columns that they filter or sort on.
2. **Select the index type** for each query: a B-tree for most queries, a geospatial index for location, an inverted index for words.
3. **Say the cost:** each index makes writes slower and uses more storage. Index only the columns that the queries use.

## Index types

| Query | Index type |
|---|---|
| `=`, `<`, `>`, `BETWEEN`, `ORDER BY`, prefix `LIKE 'abc%'` | [B-tree](#b-tree-index) (the usual default) |
| `=` only, in memory | [Hash index](#hash-index) |
| Near a point, or inside an area | [Geospatial index](#geospatial-index) |
| Documents that contain some words | [Inverted index](#inverted-index) |
| Any part of a text (`'%abc%'`), or a name with typos | [Trigram index](#trigram-index) |

### B-tree index

![B-tree index: the search for 42 goes from the root page to the middle leaf, and then to the row on data page 7](../images/concepts/idx-btree.svg)

A balanced, sorted tree of pages. Each page holds many sorted keys, often hundreds, and the pointers between them.

1. Read the root page. Compare the search key with the keys in the page, and follow the pointer for its range.
2. Do the same on each level, until you reach a leaf page.
3. The leaf holds the key and a pointer to the row. In some databases, the leaf holds the row itself.

Each page holds many keys, so the tree is shallow. With 500 keys in each page, 3 levels hold 125 million keys. A lookup reads only 3 or 4 pages, and the top pages are usually already in memory.

The leaves are sorted and linked. Thus, a range query finds the first key, and then reads the next leaves in order.

| Pros | Cons |
|---|---|
| Equality, ranges, sorting and prefix search, in O(log n) | Does not help `LIKE '%abc%'`: the start of the text is unknown. |
| The usual default in relational databases | Each write must also update the tree. |

**Use it when:** Almost always. It is the default index for most queries.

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

A geospatial index keeps the points that are near on the map near in the index.

| Type | How it works |
|---|---|
| [Geohash](../patterns/08-proximity-search.md#geohash) | Encode latitude and longitude into one string. Near points usually have the same prefix. Then a usual B-tree on the string finds a cell with a prefix (range) query. |
| [Quadtree](../patterns/08-proximity-search.md#quadtree) | Divide the map into 4 cells. When a cell has more than k points, for example k = 100, divide it again into 4. Dense areas get small cells. |
| [R-tree](../patterns/08-proximity-search.md#r-tree) | Group near objects into bounding rectangles, and group those rectangles into bigger rectangles. Many databases with spatial support use it. |

**Use it when:** "Near me" and "inside this area" queries. Full explanation, with a picture for each type: [08. Proximity search](../patterns/08-proximity-search.md#geospatial-index-types).

### Inverted index

![Inverted index: split each document into words; each word points to the documents that contain it; red jacket gives doc 3](../images/concepts/idx-inverted.svg)

Split each document into words. For each word, keep the list of documents that contain it. To search several words, read the list of each word, and keep the documents in all the lists.

| Pros | Cons |
|---|---|
| Fast search for words in a large amount of text | Finds whole words only, not any part of a word. |
| Supports ranking: which documents match best | A large index. Each new document updates the list of each of its words. |

**Use it when:** Full-text search: search posts, products or messages by words.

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

## Design rules

| Rule | Reason |
|---|---|
| Index the columns that your queries filter, join or sort on. | An index helps only the queries that use its columns. |
| **Composite index:** one index on several columns, for example `(user_id, created_at)`. Put the column that the queries always filter on first. | A composite index works only for its leftmost columns. `(user_id, created_at)` helps `WHERE user_id = 7`, but not `WHERE created_at > ...` alone. |
| **Covering index:** add all the columns that a query reads to the index. | The database answers from the index only, without the data pages. |
| Do not index a column with few different values, for example a `true`/`false` column. | The index still points to half of the rows, so a full table scan can be faster. |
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
