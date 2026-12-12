# 04. Handle large blobs

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## Problem

Large files (video, images, backups) that go through your app servers use bandwidth and memory, and block threads.

## Why?

- **Without it:** Each upload goes through your app servers. They use their bandwidth and memory on file data, and become slow for all other requests.
- **With it:** The client sends files directly to object storage, and a CDN serves them. Your servers handle only small metadata requests.
- **Simple idea:** Keep file data away from your servers. Your servers give permission, and the storage moves the data.

## Solution

Let the client send the file directly to object storage (for example, S3). The app server sends only a URL and stores only metadata.

### Upload flow

1. The client asks the API for an upload URL.
2. The API writes a metadata row with `status = pending`.
3. The API returns a presigned URL. The URL expires after a short time and allows one operation on one object.
4. The client uploads the file directly to object storage.
5. Object storage sends an event notification (for example, to [SQS](../technologies/sqs.md), SNS or Lambda) when the upload is complete.
6. A worker sets `status = uploaded` and starts the next processing step.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant DB as Metadata DB
    participant S3 as Object storage
    participant Q as Queue
    participant W as Worker
    C->>A: Request upload URL
    A->>DB: Write row with status pending
    A-->>C: Presigned URL
    C->>S3: Upload file directly
    S3->>Q: Event notification
    Q->>W: Message
    W->>DB: Set status uploaded
```

### Large files: multipart upload

- The client divides the file into parts and sends the parts in parallel.
- If one part fails, the client retries only that part.
- The client can also resume a stopped upload.

### Security

- Give the presigned URL a short expiry time.
- Limit the file size and the file type. For example, an S3 presigned POST policy can set a minimum and maximum size.

### Download flow

- Serve files through a CDN.
- For private files, use signed CDN URLs that expire.

### Lost events

**Problem:** An event notification can be late or lost.
**Fix:** A reconciliation job finds rows that stay `pending` for too long. For each row, it examines object storage and updates the status.

## Interview tip

Do not put blob data in the database. Put the blob in object storage. Put the metadata (owner, size, location, status) in the database.

## Related

- [05. Manage long-running tasks](05-long-running-tasks.md): process the file after the upload.
- [Sample problem: YouTube](../problems/youtube.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [03. Deal with contention](03-contention.md) · Next: [05. Manage long-running tasks](05-long-running-tasks.md) →
