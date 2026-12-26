# 04. Handle large blobs

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 6 of 9: Video** · [Learning path](../README.md#learning-path)

## Problem

Large files (video, images, backups) that go through your app servers use bandwidth and memory, and block threads.

## Why?

- **Without it:** Each upload goes through your app servers. They use their bandwidth and memory on file data, and become slow for all other requests.
- **With it:** The client sends files directly to object storage, and a CDN serves them. Your servers handle only small metadata requests.
- **Simple idea:** Keep file data away from your servers. Your servers give permission, and the storage moves the data.

## Solution

Let the client send the file directly to object storage (for example, S3). The app server sends only a URL and stores only metadata.

### Why object storage?

| Reason | What it means |
|---|---|
| Durability | The storage keeps copies on many disks (**replication**). It also uses **erasure coding**: it divides an object into pieces and adds extra pieces. If some pieces are lost, it builds the object again. |
| Scale | You do not plan servers or disks. |
| Cost | Much cheaper than a database. Example in AWS (us-east-1): S3 is approximately $0.023 for each GB each month, and DynamoDB is $0.25. |

**Do not use it as the primary database.** It has no transactions across objects, and no fast queries by field. Keep the metadata in a database, and only the files in object storage.

### Upload flow

1. The client asks the API for an upload URL.
2. The API writes a metadata row with `status = pending`.
3. The API returns a presigned URL. The URL allows one type of operation (for example, upload) on one object, until it expires.
4. The client uploads the file directly to object storage.
5. Object storage sends an event notification (for example, to [SQS](../technologies/sqs.md), SNS or Lambda) when the upload is complete.
6. A worker sets `status = uploaded` and starts the next processing step.

![Upload flow: the client gets a presigned URL from the API and uploads directly to object storage](../images/patterns/upload-flow.svg)

### Large files: multipart upload

![Multipart upload: the client gets one URL for each part, uploads the parts in parallel, retries only the failed part, and then completes the upload](../images/patterns/multipart-upload.svg)

- The client divides the file into parts and sends the parts in parallel.
- If one part fails, the client retries only that part.
- The client can also resume a stopped upload. It asks which parts the storage already has, and sends only the missing parts.
- At the end, the client sends a "complete" request. The storage then joins the parts into one object.
- **Clean up:** An upload that never completes leaves its parts in storage, and you pay for them. Set a rule that deletes incomplete uploads after some days.

### Security

- A presigned URL works like a password: anyone who has it can use it, many times, until it expires. Thus, give it a short expiry time, and send it only to the user who asked for it.
- Limit the file size and the file type. For example, an S3 presigned POST policy can set a minimum and maximum size.

### Download flow

- Serve files through a CDN.
- For private files, use signed CDN URLs that expire.

### Lost events

**Problem:** An event notification can be late or lost.
**Fix:** A reconciliation job finds rows that stay `pending` for too long. For each row, it examines object storage and updates the status.

## Interview tip

1. **Separate the data and the metadata.** The blob goes to object storage. The metadata (owner, size, location, status) goes to the database.
2. **Upload directly to object storage** with a presigned URL. Your servers only give permission.
3. **For large files, use multipart upload,** so a failure retries only one part.
4. **Download through a CDN,** with signed URLs for private files.
5. **Tell how the database learns that the upload is complete:** an event notification, and a reconciliation job for lost events.

**Example answer:** "The client asks my API for an upload URL. I write a row with `status = pending`. For a large video, I start a multipart upload, and return one presigned URL for each part. The URLs expire in 15 minutes. The client uploads the parts directly to S3, in parallel. S3 sends an event, and a worker sets `status = uploaded`. A job each hour fixes rows that stay pending."

## Check yourself

<details>
<summary>1. Why not upload the file through the API servers?</summary>

Each upload then uses the bandwidth, the memory and a thread of an API server for a long time. The API becomes slow for all other requests. Direct uploads to object storage remove this load.
</details>

<details>
<summary>2. Is a presigned URL safe to share in a public chat?</summary>

No. Anyone who has the URL can use it until it expires, also many times. Give it a short expiry time, and send it only to the user who asked for it.
</details>

<details>
<summary>3. The upload is complete, but the row still says <code>pending</code>. What occurred, and what fixes it?</summary>

The event notification was late or lost. A reconciliation job finds rows that stay pending for too long, examines the storage, and updates the status.
</details>

<details>
<summary>4. A 5 GB upload fails at 90%. What does multipart upload change?</summary>

The client retries only the parts that failed, not the full file. After a restart, it sends only the missing parts.
</details>

## Related

- [05. Manage long-running tasks](05-long-running-tasks.md): process the file after the upload.
- [Sample problem: YouTube](../problems/youtube.md)

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)
- [Amazon S3: Download and upload objects with presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html)
- [Amazon S3: Data durability](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DataDurability.html)
- [Andy Warfield: Building and operating a pretty big storage system called S3](https://www.allthingsdistributed.com/2023/07/building-and-operating-a-pretty-big-storage-system.html): replication and erasure coding
- Prices: [Amazon S3](https://aws.amazon.com/s3/pricing/) and [Amazon DynamoDB](https://aws.amazon.com/dynamodb/pricing/)

---

← Previous: [05. Manage long-running tasks](05-long-running-tasks.md) · Next: [07. Multi-step processes](07-multi-step-processes.md) →
