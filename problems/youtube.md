# Sample problem: design YouTube

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 9 of 9: Test yourself** · [Learning path](../README.md#learning-path)

## Why?

- **Why interviewers ask it:** It uses 6 of the 8 patterns in one system: large uploads, long processing, many steps, very many reads, counts with many writes, and status updates.
- **What it tests:** Can you keep large files away from your servers? Can you serve many more viewers than uploaders?
- **Simple idea:** Upload one time, process one time, and serve many times from a CDN.

## Requirements

**Functional:**

- A user uploads a video.
- A user watches a video.
- A user sees the processing status of their upload.
- The system shows view counts and likes.

**Non-functional:**

- Video play must start quickly, and it must not stop to load.
- The system must serve many more viewers than uploaders (high read/write ratio).
- Uploads of large files must be reliable and must resume after a failure.
- View counts can be some seconds old (eventual consistency is acceptable).

See [Requirements](../concepts/requirements.md) for how to select and measure them.

Ask the interviewer for the scale: daily active users, uploads each day, average video size.

## Back-of-the-envelope estimate

The numbers below are assumptions for practice, not real YouTube numbers. Round them, and say each step aloud. See [Capacity estimation](../concepts/capacity-estimation.md) for when to calculate.

| Quantity | Assumption | Calculation | Result |
|---|---|---|---|
| Uploads | 500,000 videos each day | 500,000 / 86,400 s | Approximately 6 uploads/s (20/s at the peak) |
| Storage | 500 MB for each upload, and the transcoded copies use the same size again | 500,000 × 500 MB × 2 | 500 TB each day, approximately 180 PB each year |
| Views | 100 million daily users watch 5 videos each | 500 million / 86,400 s | Approximately 6,000 views/s (20,000/s at the peak) |
| Read/write ratio | | 500 million views / 500,000 uploads | 1,000 : 1 |
| Viewers at the same time | Each view lasts 5 minutes | 500 million × 5 min / 1,440 min | Approximately 1.7 million |
| Egress (video data out) | 5 Mbit/s for each stream | 1.7 million × 5 Mbit/s | Approximately 9 Tbit/s |

**What the numbers tell you:**

- **9 Tbit/s of video:** No group of app servers can send this. A CDN must serve the video ([04. Large blobs](../patterns/04-large-blobs.md)).
- **1,000 reads for each write:** Cache the metadata, and use read replicas ([01. Scale reads](../patterns/01-scale-reads.md)).
- **6 uploads/s:** The upload API is small. The work is in the transcoding, so scale the workers, not the API.
- **6,000 view-count writes/s:** Batch them ([02. Scale writes](../patterns/02-scale-writes.md)).
- **180 PB each year:** Object storage only. Move old videos that nobody watches to a cheaper storage class.

## Patterns that this problem uses

| Requirement | Pattern | Design |
|---|---|---|
| Serve many API requests | [Load balancing](../concepts/load-balancing.md) | A load balancer in front of stateless API servers |
| Upload a large video | [04. Large blobs](../patterns/04-large-blobs.md) | Presigned multipart upload directly to S3 |
| Transcode the video to many resolutions | [05. Long-running tasks](../patterns/05-long-running-tasks.md) | S3 event, then a queue, then transcoding workers |
| Upload, transcode, thumbnail, publish | [07. Multi-step processes](../patterns/07-multi-step-processes.md) | [Temporal](../technologies/temporal.md) or AWS Step Functions |
| Watch a video | [01. Scale reads](../patterns/01-scale-reads.md) and [04. Large blobs](../patterns/04-large-blobs.md) | A CDN serves the video segments. A cache and replicas serve the metadata. |
| View counts and likes | [02. Scale writes](../patterns/02-scale-writes.md) | A queue and batched count updates |
| Show the upload and processing status | [06. Real-time updates](../patterns/06-real-time-updates.md) | Polling or SSE |

This design does not use [03. Contention](../patterns/03-contention.md) or [08. Proximity search](../patterns/08-proximity-search.md).

## Architecture

![YouTube architecture: uploads go to S3, a queue and a workflow engine start transcode workers, and viewers watch from the CDN](../images/problems/youtube-architecture.svg)

## Upload and processing flow

1. The client asks the API for an upload URL. The API writes a `videos` row with `status = pending`.
2. The client uploads the video directly to S3 with multipart upload.
3. S3 sends an event to a queue. The queue starts a workflow.
4. The workflow divides the video into segments of a few seconds each.
5. Transcode workers convert the segments in parallel, into many resolutions (for example, 360p, 720p, 1080p).
6. The workflow makes a thumbnail and a manifest file. The manifest lists all segments for each resolution.
7. The workflow sets `status = published`. The client sees the status through polling or SSE.

## Watch flow

1. The player gets the video metadata and the manifest URL from the API. The cache serves most of these requests.
2. The player downloads the segments from the CDN.
3. The player selects the resolution for each segment from the available bandwidth (adaptive bitrate streaming, HLS or DASH).

## Data model

| Table | Columns | [Shard key](../concepts/sharding.md#choose-a-shard-key) |
|---|---|---|
| `videos` | `video_id`, `owner_id`, `title`, `status`, `manifest_url`, `created_at` | `video_id` |
| `video_stats` | `video_id`, `view_count`, `like_count` | `video_id` |

Keep `video_stats` separate from `videos`. The stats change very frequently, but the video metadata changes rarely. Then the cache for `videos` stays valid for longer.

## View counts

- Each view sends an event to a queue.
- Workers add the events in memory and write one count update each few seconds (batching).
- For a very popular video, use a sharded counter: N counter rows, and the read adds them.

## Possible follow-up questions

- How does the client resume an upload after a network failure? (Multipart upload: send only the missing parts.)
- What occurs if a transcode worker stops? (The queue or [workflow engine](../patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended) gives the segment to another worker. Each segment job is [idempotent](../concepts/idempotency.md).)
- How do you serve old videos that nobody watches? (The CDN does not hold them. The CDN gets them from S3 when a user requests them.)
- How do you prevent count fraud? (Remove duplicate views from the same user in a short time.)

## Check yourself

<details>
<summary>1. Why must the video bytes never go through the API servers?</summary>

Uploads are large and slow, and viewing needs terabits each second. The API servers handle only metadata and URLs. Uploads go directly to object storage, and viewers get the video from the CDN.
</details>

<details>
<summary>2. Why divide a video into segments of a few seconds?</summary>

Workers can transcode the segments in parallel, and a failure retries only one segment. The player can also change the resolution at each segment when the bandwidth changes.
</details>

<details>
<summary>3. Why keep <code>video_stats</code> in a table separate from <code>videos</code>?</summary>

The stats change all the time, but the video metadata changes rarely. If they are separate, the cache for `videos` stays valid for longer.
</details>

<details>
<summary>4. A popular video gets 50,000 views each second. How do you count them?</summary>

Send each view to a queue. Workers add the views in memory and write one update each few seconds. For one very hot video, use a sharded counter: N counter rows that a read adds together.
</details>

## Related

- [Cheatsheet](../cheatsheet.md)
- [Message queues](../concepts/message-queues.md): the queue between S3 and the transcode workers.

## Sources

- Video: [8 Patterns to Pass Your System Design Interview](https://www.youtube.com/watch?v=Rd_2oviGqnA)

---

← Previous: [08. Proximity search](../patterns/08-proximity-search.md) · Back to the [Learning path](../README.md#learning-path)
