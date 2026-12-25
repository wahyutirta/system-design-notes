# HTTP

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

HTTP (Hypertext Transfer Protocol) is how browsers, apps and services talk to a server. The client sends a **request**, and the server sends back one **response**. The client always starts. The server only answers.

[HTTPS](https.md) is the same HTTP inside an encrypted connection.

![An HTTP request and its response: the request has a method, a path, headers and a body; the response has a status code, headers and a body](../images/concepts/http-request-response.svg)

## Why?

- **Without it:** Each app invents its own message format. A [load balancer](load-balancing.md), a cache or a CDN cannot read the messages, so it cannot route, cache or retry them.
- **With it:** All tools understand the same methods, status codes and headers.
- **Simple idea:** The client asks, and the server answers. Each request carries all the data that the server needs.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| You design the API | Give each endpoint a method and a path. See [REST](rest.md). |
| The client retries | "The payment request timed out." Tell which methods are [idempotent](idempotency.md). |
| Overload or errors | Return `429` or `503`. The client retries later. |
| The server must send news first | Plain HTTP cannot. Go to [06. Real-time updates](../patterns/06-real-time-updates.md). |

## How to introduce it?

1. **Give each operation a method and a path:** `POST /orders`, `GET /orders/{id}`.
2. **Say which calls are safe to retry.** `POST` is not idempotent, so add an idempotency key to it.
3. **Select the status codes** that drive the client: `202` for async work, `429` for rate limits, `503` for overload.
4. **Say that the servers are stateless,** so any server behind the load balancer can answer.

## Methods

| Method | Use | Idempotent? |
|---|---|---|
| `GET` | Read. Never changes data. | Yes |
| `POST` | Make a resource, or start an action | **No** |
| `PUT` | Replace a resource | Yes |
| `PATCH` | Change some fields | Not always |
| `DELETE` | Remove a resource | Yes |

**Interview point:** Two identical `POST /payments` requests make two payments. The client sends an `Idempotency-Key` header, and the server does the work one time for each key.

## Status codes

| Class | Meaning | Codes to know | Retry? |
|---|---|---|---|
| `2xx` | Success | `200 OK`, `201 Created`, `202 Accepted` (work continues later) | No |
| `3xx` | Go somewhere else | `301` (moved), `304` (use your cached copy) | Follow it |
| `4xx` | The client made an error | `400`, `401`, `403`, `404`, `409` (conflict), `429` (too many requests) | No. Only `429`, after a wait. |
| `5xx` | The server failed | `500`, `502`, `503` (overloaded), `504` (timeout) | `503`: yes, with [backoff](retries.md). `502` and `504`: the work can be complete, so retry only idempotent calls. |

## Stateless

The server keeps no memory between requests. Each request carries its login token and its parameters.

- **Why it is important:** Any server can answer any request. You can add or remove servers behind the load balancer freely.
- **Where the state goes:** A database, a shared cache or a signed token (a [JWT](api-design.md#session-or-jwt)). Not the memory of one server. See [Load balancing: Sticky sessions](load-balancing.md#sticky-sessions).

## HTTP versions

| Version | What changed | Interview point |
|---|---|---|
| HTTP/1.1 | The connection stays open for the next request (keep-alive). | One request at a time on each connection. |
| HTTP/2 | Many requests at the same time on one connection (multiplexing). | One long-lived connection: an L4 load balancer sends all its requests to one server. See [Load balancing](load-balancing.md#why-the-http2-and-grpc-point-is-important). |
| HTTP/3 | Runs on QUIC (UDP), not TCP. | Better on mobile networks that lose packets. |

## The limit: the server cannot send first

![From one request to real-time: request, polling, long polling, SSE and WebSocket side by side](../images/concepts/http-realtime-overview.svg)

When the server must tell the client about a change, use one of these. Each one is explained in [06. Real-time updates](../patterns/06-real-time-updates.md):

| Method | In one line |
|---|---|
| [Polling](../patterns/06-real-time-updates.md#polling) | The client asks every N seconds. The server answers at once, usually "no news". |
| [Long polling](../patterns/06-real-time-updates.md#long-polling) | The client asks. The server waits, and answers when news comes. See [the comparison](../patterns/06-real-time-updates.md#polling-and-long-polling-compared). |
| [SSE](../patterns/06-real-time-updates.md#sse-server-sent-events) | One response stays open. The server writes events into it. Server to client only. |
| [WebSocket](../patterns/06-real-time-updates.md#websocket) | One two-way connection. Both sides send messages at any time. |

## Check yourself

<details>
<summary>1. "The client retries a <code>POST /payments</code> after a timeout. What can go wrong?"</summary>

The payment can occur two times, because `POST` is not idempotent. Send an idempotency key, and let the server do the work one time for each key.
</details>

<details>
<summary>2. "Which errors must the client retry?"</summary>

Temporary ones: `429` and `503`, with backoff. After a `502` or `504`, the server can have done the work, so retry only idempotent calls or calls with an idempotency key. Never `400` or `404`: they give the same error again.
</details>

<details>
<summary>3. "Why do you keep the app servers stateless?"</summary>

Any server can answer any request. Thus, the load balancer can add, remove or replace servers, and no user loses a session.
</details>

## Related

- [HTTPS](https.md), [REST](rest.md), [RPC](rpc.md)
- [06. Real-time updates](../patterns/06-real-time-updates.md)
- [Idempotency](idempotency.md), [Retries](retries.md)

## Sources

- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [MDN: Evolution of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Evolution_of_HTTP)
