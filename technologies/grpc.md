# gRPC

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

gRPC is an open-source [RPC](../concepts/rpc.md) framework. You describe the services in a `.proto` file. gRPC generates typed clients and servers in many languages, and sends binary messages (Protocol Buffers) on [HTTP/2](../concepts/http.md#http-versions).

> **Scope:** This file explains how gRPC operates. The general ideas are in [RPC](../concepts/rpc.md). Read it first.

## Why?

- **Without it:** Each internal service writes JSON-over-HTTP clients by hand, in each language.
- **With it:** One contract, generated clients, small messages on one reused connection, and streams.
- **Simple idea:** Write the interface one time, and get fast, typed clients in each language.

## When to bring it up?

**Use it when:**

- Internal services call each other at high traffic.
- The services use different languages.
- You need streams between services.

**Do not use it when:** Browsers or third-party developers call the API. Use [REST](../concepts/rest.md).

## How to introduce it?

1. **REST for the public API, gRPC between internal services.**
2. **Set a deadline on each call.**
3. **Use an L7 proxy or client-side load balancing,** not an L4 load balancer.
4. **Retry only `UNAVAILABLE`,** with backoff, and only idempotent methods.

## Generic concepts and how gRPC implements them

| Generic concept | Generic note | In gRPC |
|---|---|---|
| Interface file | [RPC](../concepts/rpc.md) | A `.proto` file (Protocol Buffers) |
| Transport | [HTTP](../concepts/http.md#http-versions) | HTTP/2. Each call is one stream. |
| Timeout | [RPC](../concepts/rpc.md#a-remote-call-is-not-a-local-call) | Deadline. Fails with `DEADLINE_EXCEEDED`. |
| Temporary error | [Retries](../concepts/retries.md) | `UNAVAILABLE` |
| Server push | [06. Real-time updates](../patterns/06-real-time-updates.md) | Server streaming and bidirectional streaming |

## The four call types

![The four gRPC call types: unary, server streaming, client streaming and bidirectional streaming](../images/technologies/grpc-call-types.svg)

| Type | Example |
|---|---|
| Unary: 1 request, 1 response | `GetOrder` |
| Server streaming | Follow the status of an order |
| Client streaming | Upload metrics in parts |
| Bidirectional | Chat or live sync between services |

## Load balancing: the main interview point

gRPC keeps one long-lived HTTP/2 connection. An L4 load balancer selects a server only when the connection opens, so all calls of a client go to one server. See [Load balancing](../concepts/load-balancing.md#why-the-http2-and-grpc-point-is-important).

### L7 proxy

![gRPC with an L7 proxy: the client sends all calls on one connection; the proxy sends each call to a different server](../images/technologies/grpc-lb-proxy.svg)

A proxy (for example, Envoy) reads each call, and sends it to a server.

| Pros | Cons |
|---|---|
| Simple clients | One more hop |

**Use it when:** You do not control all the clients.

### Client-side load balancing

![gRPC with client-side load balancing: the client gets the server list from a registry, and selects a server for each call](../images/technologies/grpc-lb-client.svg)

The client gets the server list, connects to each server, and selects one for each call.

| Pros | Cons |
|---|---|
| No extra hop | Each client needs the logic |

**Use it when:** You control all clients, and latency is very important.

## Important settings and default values

| Setting | Default | Why it is important |
|---|---|---|
| Deadline | No default in some languages. Without one, the server waits with no limit. | Always set one. |
| Retry policy | No default policy. You set one for each method in the service config. | Retry only idempotent methods. |

## Failure cases

| Failure | What occurs | What you must do |
|---|---|---|
| No deadline | A slow service holds the callers, and the failure spreads. | Set a deadline on each call. |
| L4 load balancer | One server gets all the calls of a client. | L7 proxy or client-side load balancing. |
| A reused field number in the `.proto` file | Old clients send data that new code reads wrongly. | Never reuse a field number. |

## Check yourself

<details>
<summary>1. "Your gRPC servers are behind an L4 load balancer. One server is at 90% CPU. Why?"</summary>

Each client keeps one long-lived HTTP/2 connection, and all its calls go to one server. Use an L7 proxy or client-side load balancing.
</details>

<details>
<summary>2. "Can the browser call your gRPC service?"</summary>

Not directly. It needs gRPC-Web and a proxy. Usually the browser calls REST on an API gateway, and gRPC is used behind it.
</details>

## Related

- [RPC](../concepts/rpc.md), [REST](../concepts/rest.md), [HTTP](../concepts/http.md)
- [Load balancing](../concepts/load-balancing.md)

## Sources

- [gRPC: Core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/)
- [gRPC: Status codes](https://grpc.io/docs/guides/status-codes/)
- [gRPC: Retry](https://grpc.io/docs/guides/retry/)
- [gRPC over HTTP/2 protocol](https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md)
- [gRPC-Web basics](https://grpc.io/docs/platforms/web/basics/)
- [Protocol Buffers: proto3 language guide](https://protobuf.dev/programming-guides/proto3/)
