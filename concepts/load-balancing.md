# Load balancing

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A load balancer is a component that receives all incoming requests and divides them across many servers. Clients see one address. Behind it, many identical servers do the work.

- It sends each request to one server, with a balancing algorithm.
- It sends traffic only to healthy servers (health checks).
- It lets you add or remove servers without a change for the clients.

```mermaid
flowchart LR
    U1[User] --> LB[Load balancer]
    U2[User] --> LB
    U3[User] --> LB
    LB --> A1[App server 1]
    LB --> A2[App server 2]
    LB -.->|no traffic: health check failed| A3[App server 3]
    A1 --> DB[(Database)]
    A2 --> DB
```

## Why?

- **Without it:** One server receives all requests. When traffic increases, it becomes slow. When it fails, the full system stops.
- **With it:** Many servers share the requests. You add servers when traffic increases, and the system continues when one server fails.
- **Simple idea:** Put one front door in front of many identical servers, and send each request to a server that can handle it.

| Benefit | How the load balancer gives it |
|---|---|
| Horizontal scaling | Add more servers behind the same address. |
| Availability | Health checks remove failed servers from the traffic. |
| Deployments without downtime | Remove a server from the traffic, update it, and add it back. |
| One entry point | TLS termination, routing and rate limits in one place |

## Where load balancers are

A request can pass through many levels of load balancing.

| Level | What it balances | Example |
|---|---|---|
| Global (DNS or anycast) | Users across regions. Each user goes to the nearest healthy region. | DNS with latency or location routing |
| Regional (L4 or L7) | Requests across the app servers in one region | A load balancer in front of the API servers |
| Service to service | Calls from one service to the instances of another service | A client-side load balancer, or a service mesh |
| Database | Reads across read replicas | A database proxy |

## L4 and L7 load balancers

| Property | L4 (transport layer) | L7 (application layer) |
|---|---|---|
| What it sees | IP addresses and ports (TCP, UDP) | The full HTTP request: path, headers, cookies |
| Routing | By connection | By request content, for example `/api` to one group and `/images` to another |
| Speed | Faster. It does not read the content. | Slower. It reads each request. |
| TLS | Usually passes the encrypted traffic through | Usually ends TLS, and can then read the request |
| Use it for | Very high throughput, non-HTTP traffic, long-lived connections | HTTP APIs and web apps, routing by path, rate limits |

## Balancing algorithms

| Algorithm | How it works | Good for | Problem |
|---|---|---|---|
| Round robin | Each new request goes to the next server in a fixed sequence. | Identical servers, and requests that take approximately the same time | A server with slow requests gets as many new requests as the others. |
| Weighted round robin | Like round robin, but a server with weight 2 gets 2 times more requests. | Servers with different capacity. A canary release that gets 10% of the traffic. | The weights are fixed. They do not show the real load. |
| Least connections | The new request goes to the server with the fewest active connections. | Requests with very different durations. Long-lived connections (WebSocket). | The load balancer must track the connections. A new, empty server can get too many requests at the same time. |
| Least response time | The new request goes to the server with the shortest response time. | Servers with different speeds | Needs measurements. It can react too strongly to short changes. |
| Random | Each request goes to a random server. | Simple. Many load balancers that do not share state. | The distribution is not equal for a small number of requests. |
| Power of two choices | Select 2 servers at random. Send the request to the one with fewer active requests. | Many load balancer instances. Almost as good as least connections, with a very small cost. | |
| Hash (IP hash or key hash) | `hash(client IP or key) mod N` selects the server. The same client always goes to the same server. | Servers that keep data for a key, for example a local cache | When you add or remove a server, most keys move to a different server. |
| Consistent hashing | See [below](#consistent-hashing). | Caches and shards: each key stays on the same node. | Hot keys still overload one node. |

**Which one to select:**

- For HTTP APIs with requests of different durations: least connections, or power of two choices.
- For identical, short requests: round robin.
- When the server keeps data for the key (a cache, a shard, a user session): consistent hashing.

### Consistent hashing

**Problem:** With `hash(key) mod N`, a change of N (one server added or removed) moves almost all keys to a different server. For a cache, this empties the cache. For a database, this moves almost all the data.

**How it works:**

1. Put the servers on a ring, at the position `hash(server)`.
2. Put each key on the same ring, at the position `hash(key)`.
3. Each key belongs to the next server clockwise on the ring.
4. When you add a server, it takes only the keys between it and the previous server. Approximately 1/N of the keys move.

**Virtual nodes:** Put each server on the ring many times (for example, 100 positions). This spreads the keys more equally, and a stronger server can get more positions.

## Sticky sessions

**What it is:** The load balancer sends all requests from one user to the same server, usually with a cookie or an IP hash.

**Why some systems use it:** The server keeps the session of the user in its memory.

**Problems:**

- The load becomes unequal, because some users are much more active than others.
- If the server fails, the sessions on it are lost.
- It is difficult to remove servers, because users are attached to them.

**Better design:** Make the app servers stateless. Keep the session in a shared store (for example, Redis) or in a signed token. Then any server can serve any request, and the load balancer can use the best algorithm.

## Health checks

| Type | How it works |
|---|---|
| Active | The load balancer sends a request (for example, `GET /health`) every few seconds. After some failures, it removes the server. After some successes, it adds the server back. |
| Passive | The load balancer watches the real responses. Too many errors or timeouts from a server remove it for a time (outlier detection). |

**Rules:**

- The health endpoint must show if the server can serve requests. But do not make it fail when a shared dependency is slow. If the database is slow, all servers fail the check at the same time, and the load balancer removes all of them.
- Some load balancers have a "panic" mode: if too many servers fail the health check, they send traffic to all servers again. Example: Envoy.
- **Connection draining:** Before you stop a server (a deployment or a scale-in), stop new requests to it. Let the current requests complete, and then stop it. See [Threads and workers: Worker failures](threads-and-workers.md#worker-failures).

## The load balancer must not be a single point of failure

- Run two or more load balancer instances. Use an active-passive pair with a floating IP address, or active-active instances behind DNS or anycast.
- Managed load balancers from cloud providers already run on many machines.

## Reads, writes and the database

A load balancer can send a request to any server only when all the servers are the same.

| Tier | Same servers? | How to spread the load |
|---|---|---|
| App servers (stateless) | Yes | A load balancer. This scales reads and writes in the app tier. |
| Read replicas | Yes, for reads | A load balancer or a database proxy spreads reads across replicas. Watch [replication lag](replication.md). |
| Primary database | No. One primary holds the writes. | A load balancer does not help. All writes go to the primary. |
| Shards | No. Each key belongs to one shard. | Route each request by its shard key (hash routing or consistent hashing). This is not "any server". |

**Key point for interviews:** A load balancer scales the app tier. It does not scale the database. To scale database reads, add replicas or a cache. To scale database writes, shard the data. See [01. Scale reads](../patterns/01-scale-reads.md) and [02. Scale writes](../patterns/02-scale-writes.md).

## How tools do this

| Tool | Level | Notes |
|---|---|---|
| NGINX, HAProxy, Envoy | L4 and L7 software load balancers | You run them yourself. |
| AWS Application Load Balancer | L7 | Managed |
| AWS Network Load Balancer | L4 | Managed |
| Kubernetes Service and Ingress (or Gateway API) | Service: L4 inside the cluster. Ingress or Gateway: L7. | |
| DNS services (for example, Amazon Route 53) | Global | Routing by location or latency |

Algorithm names differ between tools. Examples:

- NGINX: round robin, least connections, IP hash, hash with a `consistent` option, and random with two choices.
- Envoy: weighted round robin, least request (power of two choices when all weights are equal), ring hash and Maglev (both consistent hashing).

## Interview tip

1. Draw a load balancer in front of stateless app servers early in the design.
2. Say L4 or L7, and the algorithm (least connections for most APIs).
3. Tell how health checks remove failed servers, and how the load balancer itself is not a single point of failure.
4. Then say clearly: "The load balancer scales the app tier. For the database, I use replicas, a cache or shards."

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [02. Scale writes](../patterns/02-scale-writes.md)
- [06. Real-time updates](../patterns/06-real-time-updates.md): long-lived connections.
- [Replication](replication.md)
- [Caching and caching patterns](caching-patterns.md): consistent hashing for cache nodes.

## Sources

- [NGINX: HTTP load balancing](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/)
- [NGINX: The "power of two choices" load-balancing algorithm](https://www.f5.com/company/blog/nginx/nginx-power-of-two-choices-load-balancing-algorithm)
- [Envoy: Supported load balancers](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers)
