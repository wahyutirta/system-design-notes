# REST

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

REST (Representational State Transfer) is a style to design an API on [HTTP](http.md). Each thing is a **resource** with its own URL. The HTTP method tells what to do with it.

- The path is the noun: `/orders/981`.
- The method is the verb: `GET` reads it, `DELETE` removes it.
- The server answers with the resource, usually as JSON.

![REST: resources are nouns in the path; the HTTP method is the verb](../images/concepts/rest-resources.svg)

## Why?

- **Without it:** Each API invents its own names: `/getOrder`, `/fetchOrderById`, `/order_delete`. Each client must learn each API from the start.
- **With it:** All APIs look the same, and all HTTP tools (caches, CDNs, load balancers) understand them.
- **Simple idea:** Give each thing an address, and use the standard HTTP verbs to act on it.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| "Design the API" | Write the main endpoints before the architecture. |
| A public API, or a web or mobile client | REST is the usual default. |
| A list that can be long | "Show the user's feed." Talk about pagination. |

## How to introduce it?

1. **List the resources** as plural nouns: users, orders, items. They come from the [core entities](core-entities.md).
2. **Write each endpoint** with its method: `POST /orders`, `GET /orders/{id}`, `GET /users/{id}/orders`.
3. **Say which calls are safe to retry.** Add an [idempotency key](idempotency.md) to `POST` calls that move money.
4. **Paginate each list with a cursor.**
5. **Name the alternative:** for internal calls between services, [RPC](rpc.md).

## Design rules

| Rule | Good | Bad |
|---|---|---|
| The verb is the method, not the path | `DELETE /orders/981` | `POST /deleteOrder?id=981` |
| Plural nouns | `/orders/981` | `/order/981` |
| `GET` never changes data | `POST /orders/981/cancellation` | `GET /orders/981/cancel` |
| Filters in the query | `/orders?status=open` | `/openOrders` |
| Correct status codes | `201` after a create, `404` if not found | `200` with `{"error": "not found"}` |
| A version for breaking changes | `/v1/orders` | A breaking change with no version |

REST servers are **stateless**: each request carries all the data that the server needs. This is why you can add servers behind a [load balancer](load-balancing.md).

## Pagination

![Pagination: offset reads and drops the skipped rows; a cursor jumps to the last item through an index](../images/concepts/rest-pagination.svg)

| Method | Request | Pros | Cons |
|---|---|---|---|
| Offset | `?offset=40&limit=20` | Simple. Jump to page 50. | Deep pages are slow. A new item moves the rows, so a page can repeat an item. |
| Cursor | `?after=981&limit=20` | Each page is fast (an [index](database-indexes.md) jump). New items do not move it. | No jump to page 50. |

**Use a cursor** for feeds and large lists. Use an offset only for small lists with page numbers.

## Check yourself

<details>
<summary>1. "Design the API to make an order, read it and cancel it."</summary>

`POST /orders` (with an idempotency key) returns `201` and the ID. `GET /orders/{id}` reads it. `POST /orders/{id}/cancellation` cancels it. Do not cancel with a `GET`.
</details>

<details>
<summary>2. "Users see the same post two times when they scroll the feed. Why?"</summary>

The feed uses offset pagination. A new post arrived at the top and moved all posts down. Use a cursor: `?after=<last id>`.
</details>

<details>
<summary>3. "REST or gRPC?"</summary>

REST for the public API and browsers. gRPC between internal services. See [RPC: RPC or REST?](rpc.md#rpc-or-rest).
</details>

## Related

- [API design](api-design.md): how to select a protocol, with a Twitter example.
- [HTTP](http.md), [RPC](rpc.md), [gRPC](../technologies/grpc.md)
- [Idempotency](idempotency.md), [Database indexes](database-indexes.md)

## Sources

- [Roy Fielding: REST (dissertation, chapter 5)](https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
