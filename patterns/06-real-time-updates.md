# 06. Real-time updates

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

The client must see new data soon after it changes on the server. Examples: chat messages, notifications, live scores, job status.

## Why?

- **Without it:** Users must refresh the page to see new data. Or, clients poll so frequently that they overload the server.
- **With it:** The server sends each change to the user soon after it occurs.
- **Simple idea:** Let the server tell the client about a change, so the client does not need to ask again and again.

## Solution: select a method

| Method | How it works | Use it when |
|---|---|---|
| Polling | The client sends a request every N seconds. | Updates are not frequent, and a delay of some seconds is acceptable. This is the simplest method. |
| Long polling | The server holds the request open until new data comes or a timeout occurs. | You need a shorter delay, but you cannot add new infrastructure. |
| SSE (server-sent events) | The server sends events to the client on one HTTP connection. Data goes in one direction only. The browser reconnects automatically. | Data goes from the server to the client only: feeds, notifications, job status, live scores. |
| WebSocket | One persistent, two-way connection. | Data goes in two directions at high frequency: chat, games, documents that many users edit together. |

## Problem: the update is on a different server

The server that holds the user's connection is frequently not the server that gets the data update.

**Fix: pub/sub** (for example, Redis Pub/Sub or [Kafka](../technologies/kafka.md)).

1. When a user connects, the connection server subscribes to the channel for that user.
2. When the data changes, the service publishes a message to that channel.
3. The connection server gets the message and sends it to the user.

```mermaid
flowchart LR
    SVC[Service that changes data] -->|publish to user channel| PS[(Pub/Sub)]
    PS -->|message| CS[Connection server]
    CS -->|SSE or WebSocket| U[User]
```

## Also know

- **Connections are stateful.** If a connection server stops, its clients must reconnect to a different server. The new server must then subscribe to the channels again.
- **Missed messages.** Pub/sub does not keep messages for a client that is not connected. When the client reconnects, it must get the missed data from the database. SSE can send the last event ID to help with this.
- **[Load balancer](../concepts/load-balancing.md).** The load balancer must support long-lived connections.

## Many users edit the same data

This pattern moves the changes to the users. If many users edit the same document at the same time, you also need a rule to merge their changes: last write wins, OT, CRDT or differential synchronization. See [Real-time collaboration](../concepts/real-time-collaboration.md).

## Interview tip

Start with polling. Then tell the interviewer which requirement makes polling not sufficient.

## Related

- [Real-time collaboration](../concepts/real-time-collaboration.md): merge concurrent edits.
- [05. Manage long-running tasks](05-long-running-tasks.md): send the job status to the client.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [05. Manage long-running tasks](05-long-running-tasks.md) · Next: [07. Multi-step processes](07-multi-step-processes.md) →
