# 08. Proximity search

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 8 of 9: Other problems** · [Learning path](../README.md#learning-path)

## Problem

"Find the drivers or restaurants near me."

A usual [B-tree index](../concepts/database-indexes.md#b-tree-index) can filter a range on one column efficiently, but not on two columns (latitude and longitude) together. See [Database indexes: Geospatial index](../concepts/database-indexes.md#geospatial-index).

## Why?

- **Without it:** The database compares the location of the user with each row. With millions of places, this is too slow.
- **With it:** A geospatial index examines only the places in the cells near the user.
- **Simple idea:** Divide the map into cells, and search only the cells near the user.

## Start simple

If the dataset is small, a simple query with a latitude/longitude bounding box can be sufficient. Tell this first, and then scale up.

| Number of items | What to do |
|---|---|
| Approximately 1,000 | Compare the location with all of them. No special index is necessary. |
| Some thousands | A bounding box query |
| Hundreds of thousands or more | A geospatial index |

**Decrease the search area first.** Most users search only near their location. Thus, filter by city or region before you compare distances.

## Geospatial index types

### Geohash

![Geohash: a grid of named cells; search the user's cell and its 8 neighbors](../images/patterns/geohash.svg)

![Geohash in a B-tree: the places in cell 9q3 are next to each other in the sorted index, so LIKE '9q3%' reads one range](../images/concepts/idx-geohash-btree.svg)

Encodes latitude and longitude into one string. Near points usually have the same prefix, so a usual B-tree index can find them.

| Pros | Cons |
|---|---|
| Simple storage in any database or in Redis. | Two near points can be in different cells. Thus, also search the 8 adjacent cells. |
| One string column and a usual index. | All cells have the same size, also where there are few points. |

**Use it when:** You need simple storage in any database or in Redis.

### Quadtree

![Quadtree: with k = 4, the map with 9 points is divided into 4 cells, and the cell with 6 points is divided again](../images/concepts/idx-quadtree-split.svg)

![Quadtree: small cells in the dense city area, big cells in the countryside](../images/patterns/quadtree.svg)

Divides the map into 4 cells. When a cell has more than k points, for example k = 100, it divides that cell again into 4.

| Pros | Cons |
|---|---|
| The cell size follows the density of the data. | More complex to build, and to update when points move. |

**Use it when:** Data with density that is not equal, for example city areas and rural areas.

### R-tree

![R-tree: near objects grouped in bounding rectangles; the search opens only the rectangles it touches](../images/patterns/r-tree.svg)

Puts near objects into bounding rectangles.

| Pros | Cons |
|---|---|
| Works for shapes and areas, not only points. | More complex than a geohash. You usually use it through a database, not build it yourself. |
| PostGIS uses this method through a GiST index. |  |

**Use it when:** Shapes and areas, not only points.

## Tools

| Tool | How it works | Use it when |
|---|---|---|
| PostgreSQL + PostGIS | A `geography` column, a GiST index and `ST_DWithin(location, point, 5000)` | The data is already in Postgres, and you need transactions or complex queries. |
| Redis GEO commands | `GEOADD` adds a location. `GEOSEARCH ... BYRADIUS 5 km` finds near locations. Redis stores a geohash in a sorted set. | The locations change very frequently, for example drivers that send a location every few seconds. |
| Elasticsearch geo queries | A `geo_point` field and a `geo_distance` query | You need location search together with full-text search and filters, for example "vegan restaurants in 2 km". |

**Note:** In new Redis code, use `GEOSEARCH`. The older `GEORADIUS` command is deprecated.

## Interview tip

1. **Ask how many objects there are, and how frequently they move.** Static places (restaurants) and moving objects (drivers) need different designs.
2. **Start simple:** a bounding-box query is sufficient for a small dataset.
3. **Select the index:** a geohash for simple storage, a quadtree for data with very different density, an R-tree (PostGIS) for shapes.
4. **Handle the cell borders:** search the cell of the user and its 8 neighbors, then filter by the real distance.
5. **For moving objects, treat the location updates as a write problem:** an in-memory store, and drop old updates.

**Example answer:** "Restaurants change rarely, so I use PostGIS with a GiST index and `ST_DWithin`. Drivers send a location every 5 seconds, so I keep the driver locations in Redis with `GEOADD`, and search with `GEOSEARCH`. If an update is lost, the next one comes in 5 seconds."

## Check yourself

<details>
<summary>1. Why can a normal B-tree index on latitude and longitude not find near places efficiently?</summary>

A B-tree filters a range on one column well. It can find all rows in a latitude range, but then it must check the longitude of each of them. A geospatial index searches on both together.
</details>

<details>
<summary>2. With a geohash, why search the 8 neighbor cells too?</summary>

Two near points can be in different cells, for example at each side of a cell border. Without the neighbors, the search misses them.
</details>

<details>
<summary>3. When is a quadtree better than a geohash?</summary>

When the density of the data is very different: many points in a city and few in the countryside. A quadtree makes small cells where there are many points.
</details>

<details>
<summary>4. 1 million drivers send a location every 5 seconds. What is the main problem?</summary>

The writes: 200,000 updates each second. Use an in-memory store, for example Redis GEO, and accept that an update can be lost.
</details>

## Related

- [02. Scale writes](02-scale-writes.md): frequent location updates are a write problem.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- [Hello Interview: Common patterns](https://www.hellointerview.com/learn/system-design/in-a-hurry/patterns)

---

← Previous: [03. Deal with contention](03-contention.md) · Next: [Sample problem: YouTube](../problems/youtube.md) →
