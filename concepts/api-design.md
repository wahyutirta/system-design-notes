# API design

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 1 of 9: Method** · [Learning path](../README.md#learning-path) · Part of the [delivery framework](delivery-framework.md)

## What it is

The API is the contract between the system and its users. It tells which requests a client can send, and what the system returns. Define it before the [high-level design](high-level-design.md).

## Why?

- **Without it:** You draw servers and databases, but nobody knows which requests they must serve.
- **With it:** Each [functional requirement](requirements.md) has an endpoint, and the high-level design has a clear goal.
- **Simple idea:** Write one endpoint for each thing that a user can do. Then design the system behind it.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| The [core entities](core-entities.md) are complete | "Next, I will define the API." |
| The server must send data without a request | Live notifications |
| Data goes in two directions | A chat |

## How to introduce it?

1. **Ask who calls the API:** a mobile app, a browser or an internal service?
2. **Ask about the direction of the data.** Must the server send data without a request? Does data go in one direction or in two?
3. **Select the protocol.** Use [REST](rest.md) as the default, and say why if you select a different one.
4. **Write one endpoint for each [functional requirement](requirements.md).**
5. **Say how the server knows the user:** from the auth token.

**The downside:** Too many endpoints use interview time. Write 4 or 5 good ones in a few minutes, and continue with the architecture.

## Select a protocol

| Protocol | Use it when |
|---|---|
| [REST](rest.md) | The default choice, for web and mobile clients |
| GraphQL | Different clients need different fields |
| [RPC](rpc.md) (for example, [gRPC](../technologies/grpc.md)) | Internal services call each other |

GraphQL prevents two problems, because the client asks for the exact fields:

- **Over-fetching:** The response has more data than the client needs.
- **Under-fetching:** The response has too little data, so the client must send more requests.

For real-time updates, first ask if [polling](../patterns/06-real-time-updates.md) is sufficient. If it is not, the direction of the data selects the method:

- **Server to client only:** Server-Sent Events (SSE). Example: live notifications.
- **Two directions:** WebSocket. Example: a chat.

## Example: Twitter

Use [REST](rest.md). The [core entities](core-entities.md) become the resources, with plural nouns.

```text
Post a tweet
POST /v1/tweets
Idempotency-Key: <unique ID>
body: { "text": string }

Get one tweet
GET /v1/tweets/{tweet_id} -> Tweet

Follow a user
POST /v1/follows
body: { "followee_id": string }

Get the feed, one page at a time
GET /v1/feed?cursor={cursor}&limit=20 -> { "tweets": Tweet[], "next_cursor": string }
```

- **[Idempotency key](idempotency.md#how-an-idempotency-key-works):** It prevents a duplicate tweet when the app sends the request again.
- **[Cursor](rest.md#pagination):** The feed can be very long, so the server returns it in pages.

## Security: who is the current user?

[Authenticate](requirements.md#security-and-compliance) each request that uses private data or changes data. **Get the current user from the auth token, not from the request body.**

| Data | Where it comes from | Why |
|---|---|---|
| The author of a tweet | The auth token | If the body contains the author ID, a user can post as a different user. |
| `followee_id` | The request body | It is the target of the action, not the current user. |

### Session or JWT?

After the login, each request must show who the user is. There are two usual methods:

| | Session | JWT (JSON Web Token) |
|---|---|---|
| What the client sends | A random session ID | A signed token that contains the user ID and an expiry time |
| How the server checks it | It reads the session from a shared store, for example Redis. | It checks the signature. It does not need a lookup. |
| Cancel it (logout, stolen token) | Easy: delete the session. | Difficult before it expires |
| The cost | The server must store each session. | A stolen token works until it expires. |

**Fix for the JWT:** Use a short expiry time, for example 15 minutes, and a **refresh token**. The client uses the refresh token to get a new JWT. The server stores the refresh token, so it can cancel it. Then the client gets no new JWT.

**Between services:** Use API keys or [mTLS](https.md#where-tls-ends), not a user login.

## Rate limiting

Limit the requests of each user or IP address, to prevent abuse. When a client sends too many, return [`429 Too Many Requests`](http.md#status-codes). One sentence is sufficient in most interviews. The [API gateway](api-gateway.md) usually does this.

## Check yourself

<details>
<summary>1. The body of <code>POST /v1/tweets</code> contains <code>user_id</code>. What is wrong?</summary>

A user can write the ID of a different user, and post as that user. Get the author from the auth token.
</details>

<details>
<summary>2. Why can <code>followee_id</code> be in the body?</summary>

It is the target of the action, not the current user. The follower still comes from the auth token.
</details>

<details>
<summary>3. A mobile app needs 3 fields, but the endpoint returns 40. What is this problem, and which protocol prevents it?</summary>

Over-fetching. With GraphQL, the client asks for the exact fields that it needs.
</details>

<details>
<summary>4. A user logs out, but their JWT is valid for 10 more minutes. What is the problem, and how do you make it smaller?</summary>

A person who stole the JWT can use it for 10 more minutes. Use a short expiry time, and cancel the refresh token at logout. If you must cancel immediately, use a session.
</details>

## Related

- [Core entities](core-entities.md): the step before.
- [High-level design](high-level-design.md): the step after.
- [REST](rest.md), [RPC](rpc.md), [HTTPS](https.md)
- [06. Real-time updates](../patterns/06-real-time-updates.md)
- [Idempotency](idempotency.md)

## Sources

- [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)
- [RFC 7519: JSON Web Token (JWT)](https://www.rfc-editor.org/rfc/rfc7519)
- [RFC 6749: OAuth 2.0 (refresh tokens)](https://www.rfc-editor.org/rfc/rfc6749)
- [RFC 6585: Status code 429](https://www.rfc-editor.org/rfc/rfc6585)

---

← Previous: [Core entities](core-entities.md) · Next: [High-level design](high-level-design.md) →
