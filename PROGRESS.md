# Progress

[Home](README.md) · [Cheatsheet](cheatsheet.md) · [Glossary](glossary.md)

Last update: 2026-12-26  
Current topic: [Key technologies](concepts/key-technologies.md) and [common patterns](README.md#patterns), with Twitter as the example

## Steps
- [x] [Functional requirements](concepts/requirements.md#functional-or-non-functional)
- [x] [Non-functional requirements](concepts/requirements.md#non-functional-checklist)
- [x] [Capacity estimation](concepts/capacity-estimation.md)
- [x] [Core entities](concepts/core-entities.md)
- [x] [API or system interface](concepts/api-design.md)
- [x] [High-level design: the method](concepts/high-level-design.md)
- [x] [Deep dives: the method](concepts/high-level-design.md#deep-dives)
- [x] Core concepts: networking essentials
  - [x] [Network layers](concepts/load-balancing.md#what-l4-and-l7-mean), and [L4 or L7 load balancing](concepts/load-balancing.md#do-you-need-to-choose-how-to-choose)
  - [x] [Real-time updates](patterns/06-real-time-updates.md), and [stateful connections](patterns/06-real-time-updates.md#also-know)
  - [x] [REST or gRPC](concepts/rpc.md#rpc-or-rest)
  - [x] [Geography and latency](patterns/01-scale-reads.md#users-far-from-your-servers)
- [x] Core concepts: API design
  - [x] [Pagination](concepts/rest.md#pagination)
  - [x] [Session or JWT](concepts/api-design.md#session-or-jwt)
  - [x] [Rate limiting](concepts/api-design.md#rate-limiting)
- [x] Core concepts: [data modeling](concepts/data-modeling.md)
  - [x] [Relational or NoSQL](concepts/data-modeling.md#relational-or-nosql)
  - [x] [Normalize or denormalize](concepts/data-modeling.md#normalize-or-denormalize)
  - [x] [Partition key and sort key](concepts/data-modeling.md#nosql-know-your-queries-first)
- [x] Core concepts: [database indexes](concepts/database-indexes.md)
  - [x] [Index types](concepts/database-indexes.md#index-types), and [other index types](concepts/database-indexes.md#other-index-types)
  - [ ] [LSM tree](concepts/database-indexes.md#lsm-tree)
  - [x] [Heap or clustered storage](concepts/database-indexes.md#heap-or-clustered-storage)
- [x] Core concepts: [caching](concepts/cache.md)
  - [x] [Caching patterns](concepts/cache.md#patterns), and [which ones need an extra component](concepts/cache.md#which-patterns-need-an-extra-component)
  - [x] [Problems and fixes](concepts/cache.md#problems-and-fixes)
- [x] Core concepts: [sharding](concepts/sharding.md)
  - [x] [Choose a shard key](concepts/sharding.md#choose-a-shard-key)
  - [x] [Distribution methods](concepts/sharding.md#distribution-methods)
  - [x] [Hot spots](concepts/sharding.md#hot-spots)
- [x] Core concepts: [consistent hashing](concepts/consistent-hashing.md)
- [x] Core concepts: [CAP theorem](concepts/cap-and-pacelc.md)
  - [x] [Consistency levels](concepts/cap-and-pacelc.md#consistency-levels)
- [x] Core concepts: [numbers to know](concepts/numbers-to-know.md)
- [ ] [Key technologies](concepts/key-technologies.md) (in progress)
- [ ] [Common patterns](README.md#patterns) (in progress)
- [ ] [Draw the full Twitter design](problems/twitter.md#high-level-design) (next)
- [ ] [Do the Twitter deep dives](problems/twitter.md#deep-dives)

## What I learned
- Functional = what a user can do. Non-functional = how well the system does it.
- Select availability or consistency for each feature, not for the full system.
- Redundancy = extra copies. Idempotency = two runs give the same result as one.
- A retry with the same idempotency key does not make a duplicate tweet.
- Calculate only when the result can change the design.
- FIFO = queue. LIFO = stack.
- Get the current user from the auth token, not from the request body.
- First make a simple design that works. Then make it better in the deep dives.
- Fan-out on write saves the tweet one time, and adds only its ID to the feed list of each follower.
- A user with 10 million followers: use fan-out on read with a cache. A user with 200 followers: use fan-out on write.
- Real-time: use the simplest method that is sufficient. Polling, then SSE, then WebSocket.
- After a server stops, clients connect again after a random wait, and get the missed messages.
- REST for external APIs. gRPC for internal services that need speed.
- Faster servers cannot remove the delay from distance. New York to London is 56 ms or more for each round trip.
- A cursor is fast on deep pages, and new items do not cause duplicates.
- A session is easy to cancel, but the server must store it. A JWT is difficult to cancel, so use a short expiry time and a refresh token.
- Use a relational database as the default. Change only for a clear reason.
- Start with a normalized model. Denormalize only the slow, frequent reads, and tell the trade-off.
- With NoSQL, know the queries first. The partition key selects the place, and the sort key gives the order.
- The feed is not a core entity. We can build it again from Tweet and Follow.
- After the user sees "Posted", a queue and workers change the feeds.
- Add an index first. Add a cache only when a number shows that it is necessary.
- Copy data only when the total update work is small: how often it changes × how many copies.
- Shard only when a number shows that one server is not sufficient.
- A good shard key has high cardinality, an equal distribution, and agrees with the main query.
- From 4 to 5 shards, modulo moves approximately 80% of the data. Consistent hashing moves approximately 20%.
- Consistent hashing makes the data equal, not the traffic. A hot key needs salting, copies or a dedicated shard.
- During a network partition, select an error (consistency) or old data (availability).
- Calculate the number of servers with spare capacity: requests / capacity of one server / 0.7.
- A scale trigger is a sign to examine the problem, not an order to shard.

## Open questions
- Do we add a Video entity, or put a video_url in Tweet?
