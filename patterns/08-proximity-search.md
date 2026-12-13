# 08. Proximity search

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

"Find the drivers or restaurants near me."

A usual B-tree index can filter a range on one column efficiently, but not on two columns (latitude and longitude) together.

## Why?

- **Without it:** The database compares the location of the user with each row. With millions of places, this is too slow.
- **With it:** A geospatial index examines only the places in the cells near the user.
- **Simple idea:** Divide the map into cells, and search only the cells near the user.

## Start simple

If the dataset is small, a simple query with a latitude/longitude bounding box can be sufficient. Tell this first, and then scale up.

## Geospatial index types

| Index | How it works | Good for |
|---|---|---|
| Geohash | Encodes latitude and longitude into one string. Near points usually have the same prefix, so a usual B-tree index can find them. | Simple storage in any database or in Redis. |
| Quadtree | Divides the map into 4 cells, and divides each cell again where there are many points. | Data with density that is not equal, for example city areas and rural areas. |
| R-tree | Puts near objects into bounding rectangles. | Shapes and areas, not only points. PostGIS uses this method through a GiST index. |

A quadtree divides only the cells with many points:

```mermaid
flowchart TD
    M[Full map] --> NW[North-west cell: city, many points]
    M --> NE[North-east cell: few points]
    M --> SW[South-west cell: few points]
    M --> SE[South-east cell: few points]
    NW --> NW1[Smaller cell]
    NW --> NW2[Smaller cell]
    NW --> NW3[Smaller cell]
    NW --> NW4[Smaller cell]
```

**Geohash edge problem:** Two near points can be in different cells. Thus, also search the 8 adjacent cells.

## Tools

| Tool | How it works | Use it when |
|---|---|---|
| PostgreSQL + PostGIS | A `geography` column, a GiST index and `ST_DWithin(location, point, 5000)` | The data is already in Postgres, and you need transactions or complex queries. |
| Redis GEO commands | `GEOADD` adds a location. `GEOSEARCH ... BYRADIUS 5 km` finds near locations. Redis stores a geohash in a sorted set. | The locations change very frequently, for example drivers that send a location every few seconds. |
| Elasticsearch geo queries | A `geo_point` field and a `geo_distance` query | You need location search together with full-text search and filters, for example "vegan restaurants in 2 km". |

**Note:** In new Redis code, use `GEOSEARCH`. The older `GEORADIUS` command is deprecated.

## Interview tip

Ask how many objects there are and how frequently they move. Static places (restaurants) and moving objects (drivers) need different designs.

## Related

- [02. Scale writes](02-scale-writes.md): frequent location updates are a write problem.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [07. Multi-step processes](07-multi-step-processes.md) · Next: [Sample problem: YouTube](../problems/youtube.md) →
