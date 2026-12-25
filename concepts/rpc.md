# RPC

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

RPC (Remote Procedure Call) lets code call a function on a different server as if it was local: `paymentService.Charge(order)`. The framework sends the call on the network and returns the result.

- One **interface file** describes the functions and the message types.
- A code generator makes the client and server code from it.
- Examples: [gRPC](../technologies/grpc.md), Apache Thrift.

![How an RPC call works: client code calls the client stub, which sends bytes to the server stub, which calls the function; the result comes back the same way](../images/concepts/rpc-stub.svg)

## Why?

- **Without it:** Each service writes HTTP and JSON code by hand. A wrong field name fails only at run time.
- **With it:** One typed contract, generated clients in each language, and small binary messages.
- **Simple idea:** Call a function on a different server as if it was in your code, but remember that the network can fail.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Many internal services call each other | "The order service calls payment and stock." |
| Low latency between services | "Each user request makes 20 internal calls." |
| Services in different languages | One interface file generates all the clients. |

## How to introduce it?

1. **REST outside, RPC inside.** Say why: speed, typed contracts, generated clients.
2. **Set a deadline on each call.** A remote call can hang.
3. **Retry only temporary errors,** with [backoff](retries.md), and only [idempotent](idempotency.md) calls.
4. **Plan the load balancing.** RPC keeps long-lived connections, so use an L7 proxy or client-side load balancing.

## A remote call is not a local call

This is the main interview point about RPC.

| A remote call can... | So you must... |
|---|---|
| Hang | Set a deadline (timeout) |
| Time out after the server did the work | Make it idempotent before you retry |
| Fail because the server is down | Retry with backoff, and use a [circuit breaker](circuit-breakers.md) |
| Take milliseconds, not nanoseconds | Not call it in a loop. Send one batch. |

## RPC or REST?

![REST and RPC: the same action as a resource with a method, and as a function of a service](../images/concepts/rest-vs-rpc.svg)

| | [REST](rest.md) | RPC (for example, gRPC) |
|---|---|---|
| The client thinks in | Resources and HTTP methods | Functions of a service |
| Message format | JSON text: easy to read | Binary: small and fast |
| Contract | Optional (for example, OpenAPI) | Required, with generated code |
| Browser support | Yes | Needs an extra layer (gRPC-Web) |
| Use it for | Public APIs, web and mobile clients | Calls between internal services |

**GraphQL** is a third option: the client sends one query that names the exact fields it needs. Use it when many different clients need different data from many resources. See [API design](api-design.md#select-a-protocol).

## Check yourself

<details>
<summary>1. "Why gRPC between your services, and not REST?"</summary>

Smaller binary messages, one reused connection, a typed contract and generated clients. These are important when each user request makes many internal calls.
</details>

<details>
<summary>2. "<code>payments.Charge()</code> times out. Do you retry?"</summary>

Only if the call is idempotent, for example with an idempotency key. The timeout does not tell if the charge occurred.
</details>

## Related

- [API design](api-design.md): how to select a protocol.
- [gRPC](../technologies/grpc.md), [REST](rest.md), [HTTP](http.md)
- [Retries](retries.md), [Idempotency](idempotency.md), [Circuit breakers](circuit-breakers.md)

## Sources

- [gRPC: Introduction](https://grpc.io/docs/what-is-grpc/introduction/)
- [gRPC: Core concepts](https://grpc.io/docs/what-is-grpc/core-concepts/)
