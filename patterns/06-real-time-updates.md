# 06. Real-time updates

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

The client must see new data soon after it changes on the server. Examples: chat messages, notifications, live scores, job status.

## Why?

- **Without it:** Users must refresh the page to see new data. Or, clients poll so frequently that they overload the server.
- **With it:** The server sends each change to the user soon after it occurs.
- **Simple idea:** Let the server tell the client about a change, so the client does not need to ask again and again.

## Solution: select a method

![How to choose a real-time method: start with polling; WebSocket for frequent two-way messages; long polling if SSE is not possible; else SSE](../images/patterns/realtime-choose.svg)

### Polling

![Polling: the client asks the server again and again at a fixed interval](../images/patterns/polling.svg)

The client sends a request every N seconds.

| Pros | Cons |
|---|---|
| The simplest method. | The delay is up to N seconds. |
| Works with any server and any client. | Most requests get no news, so the server does work for nothing. |

**Use it when:** Updates are not frequent, and a delay of some seconds is acceptable. This is the simplest method.

### Long polling

![Long polling: the server holds each request open until news comes or a timeout](../images/patterns/long-polling.svg)

The server holds the request open until new data comes or a timeout occurs.

| Pros | Cons |
|---|---|
| A shorter delay than polling. | Each waiting client holds one open request. |
| Plain HTTP. No new infrastructure. | The client must send a new request after each answer. |

**Use it when:** You need a shorter delay, but you cannot add new infrastructure.

### SSE (server-sent events)

![SSE: one open HTTP connection, and the server sends events to the client](../images/patterns/sse.svg)

The server sends events to the client on one HTTP connection. Data goes in one direction only. The browser reconnects automatically.

| Pros | Cons |
|---|---|
| Simple: plain HTTP. | One direction only: server to client. |
| The browser reconnects automatically, and can send the last event ID. | Each client holds one long-lived connection. |

**Use it when:** Data goes from the server to the client only: feeds, notifications, job status, live scores.

### WebSocket

![WebSocket: after an HTTP upgrade, both sides send messages on one connection](../images/patterns/websocket.svg)

One persistent, two-way connection.

| Pros | Cons |
|---|---|
| Two-way. | The connections are stateful, so they are more difficult to scale and to load balance. |
| Very little overhead for each message. | You must handle reconnects yourself. |

**Use it when:** Data goes in two directions at high frequency: chat, games, documents that many users edit together.

## Problem: the update is on a different server

The server that holds the user's connection is frequently not the server that gets the data update.

**Fix: pub/sub** (for example, Redis Pub/Sub).

1. When a user connects, the connection server subscribes to the channel for that user.
2. When the data changes, the service publishes a message to that channel.
3. The connection server gets the message and sends it to the user.

**Why not a durable log, for example [Kafka](../technologies/kafka.md), with one topic for each user?** A system with millions of users needs millions of channels. Pub/sub systems that do not store messages can make a channel cheaply. A durable log is not made for millions of topics. With a log, all connection servers read one shared topic, and each server keeps only the messages for its own users.

![Pub/sub: the service publishes to the user's channel, and the connection server sends the change to the user](../images/patterns/pubsub.svg)

## Also know

- **Connections are stateful.** If a connection server stops, its clients must reconnect to a different server. The new server must then subscribe to the channels again.
- **Missed messages.** Pub/sub does not keep messages for a client that is not connected. When the client reconnects, it must get the missed data from the database. SSE can send the last event ID to help with this.
- **[Load balancer](../concepts/load-balancing.md).** The load balancer must support long-lived connections.

## Many users edit the same data

This pattern moves the changes to the users. If many users edit the same document at the same time, you also need a rule to merge their changes: last write wins, OT, CRDT or differential synchronization. See [Real-time collaboration](../concepts/real-time-collaboration.md).

## Interview tip

1. **Start with polling.** Tell which requirement makes it not sufficient: the delay, or the load of empty requests.
2. **Select SSE or WebSocket** from the direction of the data. Server to client only: SSE. Frequent messages in both directions: WebSocket.
3. **Solve the routing:** the connection server is not the server that gets the update. Use pub/sub with a channel for each user.
4. **Handle reconnects and missed messages:** the client reconnects and loads the missed data from the database.
5. **Say the scale:** many long-lived connections for each server, and a load balancer that supports them.

**Example answer:** "For the job status, polling every 5 seconds is sufficient. For chat, messages go in both directions, so I use WebSocket. Each connection server subscribes to a Redis channel for each connected user. When a message arrives, the chat service publishes it to the channel of the receiver. After a reconnect, the client loads the messages after its last message ID."

## Check yourself

<details>
<summary>1. Users need a notification within 1 second. Why is polling every second a bad idea for 1 million users?</summary>

1 million users × 1 request each second = 1 million requests each second, and most of them get no news. Use SSE or WebSocket, so the server sends only when there is news.
</details>

<details>
<summary>2. When do you select SSE, and when WebSocket?</summary>

SSE when data goes from the server to the client only: notifications, feeds, job status. WebSocket when the client also sends many messages quickly: chat, games, collaborative editing.
</details>

<details>
<summary>3. User A is connected to server 1. The update for user A arrives at server 7. How does it reach user A?</summary>

Pub/sub. Server 1 subscribes to the channel of user A when A connects. Server 7 publishes the update to that channel, and server 1 sends it to user A.
</details>

<details>
<summary>4. A user loses the connection for 30 seconds. How do they get the messages that they missed?</summary>

Pub/sub does not keep messages for disconnected users. After the reconnect, the client asks the database for the messages after its last received ID. SSE can send the last event ID automatically.
</details>

## Related

- [Real-time collaboration](../concepts/real-time-collaboration.md): merge concurrent edits.
- [05. Manage long-running tasks](05-long-running-tasks.md): send the job status to the client.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [05. Manage long-running tasks](05-long-running-tasks.md) · Next: [07. Multi-step processes](07-multi-step-processes.md) →
