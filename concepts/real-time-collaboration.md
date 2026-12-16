# Real-time collaboration

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

Many users edit the same document at the same time, for example in Google Docs or Figma. Each user sees the changes of the other users after a short time, and all copies of the document must become the same.

Real-time collaboration has two separate problems:

| Problem | Question | Where to read |
|---|---|---|
| Transport | How do the changes get to the other users quickly? | [06. Real-time updates](../patterns/06-real-time-updates.md): WebSocket, pub/sub |
| Merge | Two users change the same place at the same time. What is the result? | This note |

Git-style merges, where a person resolves each conflict by hand, do not work here. The conflicts occur many times each second, so the system must resolve them automatically.

## Why?

- **Without it:** Two users type at the same time. The text of one user disappears, or appears in the wrong place, or the two copies stay different.
- **With it:** All users see the same document, and the edits of each user stay in it.
- **Simple idea:** Send small changes, not the full document. Then use a rule that makes all copies end in the same state.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Many users edit the same data at the same time | Google Docs, Figma, Miro, shared spreadsheets |
| Offline editing | "Users can edit on a plane and synchronize later." |
| The interviewer asks about conflicts | "What if two users edit the same line?" |

## How to introduce it?

1. **Split the problem:** transport and merge.
2. **Transport:** [WebSocket](../patterns/06-real-time-updates.md#websocket), and route all editors of one document to the same server.
3. **Merge:** select the method and tell why. OT for online text with a central server, CRDT for offline or peer-to-peer, last write wins for separate fields.
4. **Storage:** an operation log and regular snapshots.
5. **Presence and cursors:** a separate channel. Do not store them.

## Two approaches that fail

### Last write wins

The client sends the full document. The server keeps the last version that it receives.

![Last write wins: user A and user B send full documents, and the server keeps only the last one](../images/concepts/last-write-wins.svg)

| Step | Result |
|---|---|
| Start | `Hello` |
| User A changes it to `Hello world`. User B changes it to `Hello!` at the same time. | |
| The server gets B last, and keeps it. | `Hello!`. The edit of user A is lost. |

**Problems:** Concurrent edits are lost, and each change sends the full document (a waste of bandwidth).

**Where it is good:** A single value that one user changes at a time, for example a title, a color or a setting. Figma uses last write wins for each property of an object, with the central server as the judge of which write is last.

### Send only the changes, without adjustment

The client sends only the operation, for example "insert `X` at position 0". This solves the bandwidth problem. But a concurrent edit can make the position wrong.

![Without adjustment, user A deletes the wrong character, and the two copies become different](../images/concepts/naive-operations.svg)

| Step | Copy of user A | Copy of user B |
|---|---|---|
| Start | `abc` | `abc` |
| A inserts `X` at position 0. B deletes position 2 (the `c`). | `Xabc` | `ab` |
| Each copy applies the operation of the other user, without a change | Delete position 2: `Xac`. The `b` is deleted, not the `c`. | Insert `X` at 0: `Xab` |
| Result | `Xac` | `Xab`. The copies are different. |

The operation of user B refers to a position that changed. The three solutions below fix this in different ways.

## Solution 1: Operational transformation (OT)

### How it works

1. Each client sends its operations, with the document version that it saw.
2. A central server puts all operations in one order (the canonical order). The server is the source of truth.
3. If an operation was made on an older version, the server transforms it against the operations before it. The transformation adjusts the position.
4. The server sends the transformed operation to all clients. Each client also transforms its own pending operations.

![OT: the server orders the two operations, transforms the delete to position 3, and both copies become Xab](../images/concepts/operational-transformation.svg)

Google Docs uses OT with a central server and a revision log.

### Trade-offs

| Advantage | Disadvantage |
|---|---|
| The most efficient in memory and bandwidth. Operations are small, and characters need no metadata. | Needs a central server for each document. Peer-to-peer OT is very difficult to make correct. |
| Mature. Many products use it. | The transformation functions are difficult to write and to test, because each pair of operation types needs a rule. This makes OT difficult to maintain. |
| | One document is limited by one server. You scale across documents ([shard](sharding.md) by document ID), but not inside one document. |
| | Long offline editing is difficult, because many operations must be transformed when the client reconnects. |

## Solution 2: CRDT (conflict-free replicated data type)

### How it works

1. Each character gets a unique ID that never changes, for example the client ID and a counter.
2. An operation refers to IDs, not to positions: "insert `X` after the character with ID `A1`", "delete the character with ID `A3`".
3. Because the IDs never change, each copy can apply the operations in any order. All copies end in the same state (convergence).
4. A delete does not remove the character. It marks it as deleted (a tombstone), because another copy can still refer to that ID.

![CRDT: characters have IDs, the delete leaves a tombstone, and both copies become Xab](../images/concepts/crdt.svg)

| Step | Copy of user A | Copy of user B |
|---|---|---|
| Start | `a(A1) b(A2) c(A3)` | `a(A1) b(A2) c(A3)` |
| A inserts `X(B1)` at the start. B deletes `A3`. | `X a b c` | `a b (c)` |
| Each copy applies the other operation | `X a b (c)` | `X a b (c)` |
| Result | `Xab` | `Xab`. The copies are the same. |

`(c)` is a tombstone: the character is deleted, but it stays in the structure.

### Trade-offs

| Advantage | Disadvantage |
|---|---|
| No central server is necessary. It works with a server, peer-to-peer and offline. | More memory than OT: metadata for each character, and tombstones for deleted characters. Libraries compress this. |
| Good for offline edits. A client can edit for a long time and merge later. | Deleting data is difficult. Tombstones stay, because other copies can still refer to them. |
| Easier to operate. The merge rule is inside the data structure. | The algorithm is difficult to design. Use a library, for example Yjs or Automerge. |
| | Convergence is not intent. All copies are the same, but the merged result can be different from what the users wanted. Example: two users fix the same typo in different ways, and both fixes appear. |

## Solution 3: Differential synchronization

### How it works

This is a loop of diff and patch:

1. The client and the server each keep the document and a shadow copy (the last version that they synchronized).
2. The client compares its document with its shadow (diff), and sends the difference (patch) to the server. Then it updates its shadow.
3. The server applies the patch to its shadow exactly, and to its document with a fuzzy patch (best effort).
4. The server does the same in the other direction.
5. The loop repeats, for example every few seconds or after each change.

![Differential synchronization: diff against the shadow, send the patch, apply it, and repeat](../images/concepts/differential-sync.svg)

### Trade-offs

| Advantage | Disadvantage |
|---|---|
| The simplest to build and maintain | Lossy. If a fuzzy patch cannot apply, part of an edit can be lost. |
| Works with any data that you can diff and patch (text, JSON). No special data structures. | Less precise than OT or CRDT. It works on changed parts of the text, not on each operation. |
| Fault-tolerant. The copies come back in sync after an error. | Needs a server. |
| More flexible infrastructure than OT (no strict order of operations), but less flexible than CRDT | The server keeps a shadow for each client. Memory increases with the number of connected clients. |

## Comparison

| Property | Last write wins | OT | CRDT | Differential sync |
|---|---|---|---|---|
| Keeps concurrent edits | No | Yes | Yes | Mostly (lossy) |
| Needs a central server | Usually, to decide which write is last | Yes | No | Yes |
| Offline editing | The last write wins | Difficult for a long time | Good | Possible, but lossy |
| Peer-to-peer | Not usual | Very difficult | Yes | No |
| Memory | The lowest | Low | The highest (metadata and tombstones) | Medium (a shadow for each client) |
| Bandwidth | The full value | Small operations | Small operations and IDs | Patches |
| Difficult to build | Very easy | Difficult | Difficult algorithm, easy with a library | Easy |
| Precision | The full value | Each character | Each character | Changed parts of the text |
| Examples | Settings, titles, Figma object properties | Google Docs | Yjs, Automerge | Neil Fraser's algorithm (MobWrite) |

## How to choose

Answer these questions in sequence:

1. **Is each piece of data a small, separate value (a title, a status, a color), and do users rarely change the same value at the same time?** Use last write wins for each field.
2. **Must users edit offline for a long time, or edit peer-to-peer without a server?** Use a CRDT library.
3. **Is it text that many users edit at the same time, always online, with a central server?** Use OT. A CRDT library with a server is also a good modern choice.
4. **Do you need the simplest solution for any data format, and can you accept that a conflicting edit is sometimes lost?** Use differential synchronization.

![How to choose a merge method: four yes/no questions in sequence; the default is a CRDT library](../images/concepts/merge-method-choose.svg)

**You can combine them.** One product can use OT or a CRDT for the text. It can use last write wins for object properties, for example the color of a shape.

## In an interview: design Google Docs

1. **Transport:** Each client keeps a WebSocket connection. All editors of one document connect to the same server. Route them by document ID, for example with [consistent hashing](consistent-hashing.md).
2. **Merge:** The document server orders the operations and transforms them (OT). It gives each operation a revision number.
3. **Storage:** Store the operation log, and save a snapshot of the document regularly. A client that opens the document loads the latest snapshot and the operations after it.
4. **Cursors and presence:** Send them on a separate channel. Do not store them. Last write wins is sufficient.
5. **Alternative:** If offline editing or peer-to-peer is a requirement, use a CRDT instead of OT.

## Check yourself

<details>
<summary>1. Why does last write wins not work for a shared text document?</summary>

Each client sends the full document, and the server keeps the last one. A concurrent edit of another user is lost.
</details>

<details>
<summary>2. User A inserts a character at position 0. User B deletes position 2 at the same time. Why do the copies become different without adjustment?</summary>

The insert of A moves the text. The delete of B still points to position 2, so on the copy of A it deletes the wrong character.
</details>

<details>
<summary>3. When do you select a CRDT, and when OT?</summary>

A CRDT when users edit offline for a long time or peer-to-peer. OT for online text with a central server, for example Google Docs.
</details>

<details>
<summary>4. Why can a CRDT not remove a deleted character immediately?</summary>

Another copy can still refer to its ID. The character stays as a tombstone, so all copies can apply the operations in any order.
</details>

## Related

- [06. Real-time updates](../patterns/06-real-time-updates.md)
- [Replication](replication.md): conflicts in multi-leader replication.
- [CAP and PACELC](cap-and-pacelc.md): eventual consistency.
- [03. Deal with contention](../patterns/03-contention.md): optimistic concurrency for single records.
- [Load balancing](load-balancing.md): route all editors of a document to the same server.

## Sources

- Video: [Real-Time Collaboration Explained - System Design (Hello Interview)](https://www.youtube.com/watch?v=EX5uZV3Tzss)
- [Google Drive blog: What's different about the new Google Docs (2010)](https://drive.googleblog.com/2010/09/whats-different-about-new-google-docs.html)
- [Figma: How Figma's multiplayer technology works (archived copy)](https://madebyevan.com/figma/how-figmas-multiplayer-technology-works/)
- [Neil Fraser: Differential Synchronization (DocEng 2009)](https://research.google/pubs/differential-synchronization/)
- [Yjs internals](https://github.com/yjs/yjs/blob/main/INTERNALS.md)
- [Liveblocks: Why you can't delete Yjs documents](https://liveblocks.io/docs/guides/why-you-cant-delete-yjs-documents)
- [Liveblocks: Understanding sync engines](https://www.liveblocks.io/blog/understanding-sync-engines-how-figma-linear-and-google-docs-work)
