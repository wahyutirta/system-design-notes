# HTTPS

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

HTTPS is [HTTP](http.md) inside an encrypted **TLS** (Transport Layer Security) connection. The requests are the same. TLS puts a protected tunnel around them.

TLS gives three things:

- **Encryption:** nobody on the network can read the messages.
- **Integrity:** nobody can change a message without detection.
- **Authentication:** the server shows a **certificate**, so the client knows that it talks to the real server.

## Why?

- **Without it:** Anybody on the same Wi-Fi or network path can read passwords and login tokens, or change the responses.
- **With it:** Only the client and the real server can read the messages.
- **Simple idea:** Lock each HTTP message in a box that only the real server can open.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Any public API, login or payment | Say "HTTPS for all external traffic" in one line. |
| You draw a load balancer or a CDN | "Where does the TLS end?" |
| Users far from the servers | Each new connection needs extra round trips. End TLS near the user. See [the delay from distance](../patterns/01-scale-reads.md#users-far-from-your-servers). |
| "Encrypt the traffic inside the data center too" | Re-encrypt, or use mTLS between services. |

## How to introduce it?

1. **HTTPS for all external traffic.** Do not spend more time on it, unless the interviewer asks.
2. **End TLS at the load balancer or the CDN.** One place for certificates, and the load balancer can read and route each request.
3. **Internal traffic:** plain HTTP in a private network, or re-encryption or mTLS if compliance needs it.
4. **Name the cost:** the handshake adds a round trip to each new connection. Reuse connections.

## Where TLS ends

![Where TLS ends: termination sends plain HTTP to the server; re-encryption opens a new TLS connection; passthrough sends the same encrypted bytes](../images/concepts/tls-where.svg)

| Option | How it works | Use it when |
|---|---|---|
| Termination (the usual default) | The load balancer decrypts, and sends plain HTTP to the servers. | A web app or an HTTP API in a private network |
| Re-encryption | The load balancer decrypts, reads the request, and encrypts again to the server. | Compliance or zero trust needs encryption on each hop. |
| Passthrough | The load balancer does not decrypt. The server ends the TLS connection. | The load balancer must never see the data. It can work only at L4. See [Load balancing](load-balancing.md#l4-and-l7-load-balancers). |

**mTLS (mutual TLS):** The client also shows a certificate. Use it between internal services, so each service knows which service calls it. A service mesh can add it with no code changes.

## Also know

- **Certificates expire.** An expired certificate stops all traffic. Renew automatically, and alert before expiry.
- **HTTPS does not hide everything.** It hides the path, the headers and the body. The network still sees the IP addresses, and usually the host name.

## Check yourself

<details>
<summary>1. "Where do you terminate TLS, and why?"</summary>

At the load balancer or the CDN. One place holds the certificates, and an L7 load balancer can read and route each request. Re-encrypt to the servers if compliance needs it.
</details>

<details>
<summary>2. "The load balancer must never see the payment data. What do you change?"</summary>

Use TLS passthrough on an L4 load balancer. The servers end TLS. You lose routing by path and the balance for each request.
</details>

<details>
<summary>3. "Users in Asia see slow first requests to servers in the US. Why?"</summary>

The TCP and TLS handshakes need round trips before the first request. End TLS at a CDN edge near the user, and reuse connections.
</details>

## Related

- [HTTP](http.md)
- [Load balancing](load-balancing.md): L4, L7 and TLS.

## Sources

- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (the RFC Editor now lists RFC 9846 as its replacement)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
