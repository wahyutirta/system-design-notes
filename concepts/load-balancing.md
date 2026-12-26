# Load balancing

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A load balancer is a component that receives all incoming requests and divides them across many servers. Clients see one address. Behind it, many identical servers do the work.

- It sends each request to one server, with a balancing algorithm.
- It sends traffic only to healthy servers (health checks).
- It lets you add or remove servers without a change for the clients.

![Load balancer: users send requests to one load balancer, which sends them only to the healthy app servers](../images/concepts/load-balancer.svg)

## Why?

- **Without it:** One server receives all requests. When traffic increases, it becomes slow. When it fails, the full system stops.
- **With it:** Many servers share the requests. You add servers when traffic increases, and the system continues when one server fails.
- **Simple idea:** Put one front door in front of many identical servers, and send each request to a server that can handle it.

| Benefit | How the load balancer gives it |
|---|---|
| Horizontal scaling | Add more servers behind the same address. |
| Availability | Health checks remove failed servers from the traffic. |
| Deployments without downtime | Remove a server from the traffic, update it, and add it back. |
| One entry point | [TLS termination](https.md#where-tls-ends), routing and rate limits in one place |

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| More than one app server | "We scale the API horizontally." |
| High availability | "One server failure must not stop the system." |
| Traffic increases | The traffic is more than one server can handle. |
| Deployments without downtime | Update the servers one at a time. |
| Users in many regions | Send each user to the nearest region. See [Users far from your servers](../patterns/01-scale-reads.md#users-far-from-your-servers). |

## How to introduce it?

1. **Draw a load balancer in front of stateless app servers** early in the design.
2. **Say L4 or L7, and why.** See [How to choose](#do-you-need-to-choose-how-to-choose).
3. **Say the algorithm:** least connections for most APIs, [consistent hashing](consistent-hashing.md) when a server keeps data for a key.
4. **Tell how health checks remove failed servers,** and how the load balancer itself is not a single point of failure.
5. **Say clearly:** "The load balancer scales the app tier. For the database, I use replicas, a cache or shards."

**Hint:** Do not draw a load balancer in front of each service. Draw the first one, and say: "The services are stateless, and they scale horizontally." For the box that selects the service, see [API gateway](api-gateway.md).

## Where load balancers are

A request can pass through many levels of load balancing.

| Level | What it balances | Example |
|---|---|---|
| Global (DNS or anycast) | Users across regions. Each user goes to the nearest healthy region. | DNS with latency or location routing |
| Regional (L4 or L7) | Requests across the app servers in one region | A load balancer in front of the API servers |
| Service to service | Calls from one service to the instances of another service | A client-side load balancer, or a service mesh |
| Database | Reads across read replicas | A database proxy |

## L4 and L7 load balancers

### What "L4" and "L7" mean

Network communication is described in layers (the OSI model). Each layer adds information to the data. "L4" and "L7" are the layer numbers where the load balancer reads the traffic and makes its decision.

| Layer | Name | What it holds | Examples |
|---|---|---|---|
| L3 | Network | The IP address of each machine | IP |
| L4 | Transport | A connection between two programs: IP address and port | TCP, UDP |
| L7 | Application | The content of the message | [HTTP](http.md), [gRPC](../technologies/grpc.md), [WebSocket](../patterns/06-real-time-updates.md#websocket), DNS |

**TCP or UDP?** TCP is reliable and keeps the order. UDP has less delay, but data can be lost. Use UDP when new data is more important than lost data, for example a video call.

**Simple picture:** A letter in an envelope.

- An **L4 load balancer** reads only the address on the envelope (IP address and port). It does not open the envelope.
- An **L7 load balancer** opens the envelope and reads the letter (the HTTP request: path, headers, cookies). Then it decides where to send it.

![L4 reads only the address on the envelope; L7 opens it and reads the HTTP request](../images/concepts/l4-l7-envelope.svg)

### How each one operates

**L4 load balancer:**

1. A client opens a TCP connection.
2. The load balancer selects one server for that connection.
3. All data on that connection goes to the same server, until the connection closes.

The load balancer balances **connections**, not requests. It does not know what is inside the connection.

**L7 load balancer:**

1. The client connects to the load balancer. The load balancer ends the client connection (and the [TLS encryption](https.md#where-tls-ends)).
2. The load balancer reads each HTTP request.
3. It selects a server for each request, and sends the request on its own connection to that server.

The load balancer balances **requests**. Two requests on the same client connection can go to two different servers.

### What each one can do

| Capability | L4 | L7 |
|---|---|---|
| Spread traffic across servers | Yes | Yes |
| Route by path or host (`/api` to one group, `/images` to another) | No | Yes |
| Route by header or cookie (sticky sessions by cookie, canary by header) | No | Yes |
| Balance each request on a long-lived HTTP/2 or gRPC connection | No. All requests on the connection go to one server. | Yes |
| Rate limits, authentication, retries for each request | No | Yes |
| Metrics for each request (status codes, latency for each path) | No. Only connection counts and bytes. | Yes |
| Any TCP or UDP protocol (databases, MQTT, games, custom protocols) | Yes | Only the protocols that it understands |
| Keep TLS encrypted until the server (passthrough) | Yes | No. It must decrypt to read the request. |
| Speed and cost for each connection | Very fast. Little CPU. | Slower. It must parse each request. |

### Why the HTTP/2 and gRPC point is important

[HTTP/2](http.md#http-versions) and gRPC send many requests on one long-lived connection. An L4 load balancer selects a server only when the connection opens. Thus, all requests from that client go to one server for a long time. Some servers become overloaded, and others stay idle. An L7 load balancer selects a server for each request, so the load stays equal.

### Do you need to choose? How to choose

Yes. Each load balancer operates at L4 or at L7, and the choice changes what it can do. Answer these questions in sequence:

1. **Is the traffic HTTP, HTTPS, gRPC or WebSocket?** If not (for example, a database protocol, MQTT or a UDP game), use L4.
2. **Do you need routing by path, host, header or cookie, or a feature for each request (authentication, rate limits, retries)?** If yes, use L7.
3. **Do you use HTTP/2 or gRPC between services?** If yes, use L7, so that each request is balanced.
4. **Must the traffic stay encrypted until the server, so that the load balancer never sees the content?** If yes, use L4 with TLS passthrough.
5. **Do you need extreme throughput or millions of connections, and only simple spreading?** If yes, use L4.
6. **None of the above?** For a web app or an HTTP API, use L7. It is the usual default.

![How to choose L4 or L7: five yes/no questions in sequence; the default is L7](../images/concepts/l4-l7-choose.svg)

### Use both together

Large systems frequently use both.

![An L4 load balancer spreads connections to two L7 proxies, which route /api and /images](../images/concepts/l4-plus-l7.svg)

- The L4 load balancer is the fast entry point. It spreads connections across a group of L7 proxies.
- The L7 proxies read each request and route it by path, header or cookie.
- If one L7 proxy fails, the L4 load balancer sends its connections to the others.

### Interview line

"For the HTTP API, I use an L7 load balancer, because I route by path and I balance each request. For the non-HTTP traffic, or if the TLS must stay encrypted until the server, I use L4."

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
| Consistent hashing | See [Consistent hashing](consistent-hashing.md). | Caches and shards: each key stays on the same node. | Hot keys still overload one node. |

**Which one to select:**

- For HTTP APIs with requests of different durations: least connections, or power of two choices.
- For identical, short requests: round robin.
- When the server keeps data for the key (a cache, a shard, a user session): consistent hashing.

### Consistent hashing

**Problem:** With `hash(key) mod N`, a change of N (one server added or removed) moves almost all keys to a different server. For a cache, this empties the cache.

**Fix:** Put the servers and the keys on a ring. Each key belongs to the next server clockwise. When you add a server, only approximately 1/N of the keys move. Virtual nodes spread the keys more equally.

![Consistent hashing ring: servers A, B and C; new server D takes only the keys between A and D](../images/concepts/consistent-hashing.svg)

Full explanation, with a picture for each step: [Consistent hashing](consistent-hashing.md).

## Sticky sessions

**What it is:** The load balancer sends all requests from one user to the same server, usually with a cookie or an IP hash.

**Why some systems use it:** The server keeps the session of the user in its memory.

**Problems:**

- The load becomes unequal, because some users are much more active than others.
- If the server fails, the sessions on it are lost.
- It is difficult to remove servers, because users are attached to them.

**Better design:** Make the app servers stateless. Keep the session in a shared store (for example, Redis) or in a signed token (a [JWT](api-design.md#session-or-jwt)). Then any server can serve any request, and the load balancer can use the best algorithm.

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
| [Shards](sharding.md) | No. Each key belongs to one shard. | Route each request by its shard key (hash routing or consistent hashing). This is not "any server". |

**Key point for interviews:** A load balancer scales the app tier. It does not scale the database. To scale database reads, add replicas or a cache. To scale database writes, shard the data. See [01. Scale reads](../patterns/01-scale-reads.md) and [02. Scale writes](../patterns/02-scale-writes.md).

## How tools do this

| Tool | Level | Notes |
|---|---|---|
| NGINX, HAProxy, Envoy | L4 (TCP mode) or L7 (HTTP mode) | Software that you run yourself |
| AWS Application Load Balancer | L7 | Managed |
| AWS Network Load Balancer | L4 | Managed |
| Kubernetes Service and Ingress (or Gateway API) | Service: L4 inside the cluster. Ingress or Gateway: L7. | |
| DNS services (for example, Amazon Route 53) | Global | Routing by location or latency |

Algorithm names differ between tools. Examples:

- NGINX: round robin, least connections, IP hash, hash with a `consistent` option, and random with two choices.
- Envoy: weighted round robin, least request (power of two choices when all weights are equal), ring hash and Maglev (both consistent hashing).

## Check yourself

<details>
<summary>1. Your services talk with gRPC. Why can an L4 load balancer give an unequal load?</summary>

gRPC sends many requests on one long-lived connection. L4 selects a server only when the connection opens, so all requests on it go to one server. L7 balances each request.
</details>

<details>
<summary>2. With <code>hash(key) mod N</code>, you add one cache server. What occurs, and what is the fix?</summary>

Almost all keys move to a different server, so the cache is almost empty. Consistent hashing moves only approximately 1/N of the keys.
</details>

<details>
<summary>3. Why is it a bad idea to make the health check fail when the database is slow?</summary>

All servers use the same database, so all fail the check at the same time. The load balancer then removes all servers, and the full system stops.
</details>

<details>
<summary>4. Does a load balancer in front of the database servers scale writes?</summary>

No. All writes go to the primary, or to the shard that owns the key. Route each write by its shard key. A load balancer can only spread reads across replicas.
</details>

## Related

- [01. Scale reads](../patterns/01-scale-reads.md)
- [02. Scale writes](../patterns/02-scale-writes.md)
- [06. Real-time updates](../patterns/06-real-time-updates.md): long-lived connections.
- [Replication](replication.md)
- [Caching and caching patterns](cache.md): consistent hashing for cache nodes.
- [Consistent hashing](consistent-hashing.md)
- [HTTPS](https.md): where TLS ends.
- [gRPC](../technologies/grpc.md): load balancing for long-lived HTTP/2 connections.

## Sources

- [Hello Interview: Networking essentials](https://www.hellointerview.com/learn/system-design/core-concepts/networking-essentials)
- [NGINX: HTTP load balancing](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/)
- [NGINX: The "power of two choices" load-balancing algorithm](https://www.f5.com/company/blog/nginx/nginx-power-of-two-choices-load-balancing-algorithm)
- [Envoy: Supported load balancers](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/load_balancing/load_balancers)
