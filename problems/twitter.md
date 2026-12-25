# Sample problem: design Twitter

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Status: in progress.** This is a worksheet. Write your own answer in each section before you open the notes.

## Requirements

Use the example in [Requirements](../concepts/requirements.md#example-design-a-tweet-app). Write the final list here.

- **Functional (top 3):**
- **Non-functional (with numbers):**

## Core entities and API

- **Entities:** Start from [Core entities](../concepts/core-entities.md#example-twitter).
- **Endpoints:** Start from [API design](../concepts/api-design.md#example-twitter). How does a user add a video to a tweet?

## High-level design

Draw the path of each endpoint. Follow the steps in [High-level design](../concepts/high-level-design.md#how-to-introduce-it).

- [ ] Post a tweet
- [ ] Follow a user
- [ ] Get the feed

## Deep dives

Write the problem, your solution and its cost. Then read the note, and correct your answer.

| Stage | Problem | My solution | Its cost | Note to compare |
|---|---|---|---|---|
| 3 | The feed must load in less than 200 ms. | | | [01. Scale reads](../patterns/01-scale-reads.md) |
| 4 | A user with 10 million followers posts a tweet. | | | [Fan-out](../concepts/fan-out.md), [02. Scale writes](../patterns/02-scale-writes.md) |
| 5 | The user sees "Posted" immediately. The feeds must change after that. | | | [05. Long-running tasks](../patterns/05-long-running-tasks.md) |
| 6 | Users upload 10 TB of video each day. | | | [04. Large blobs](../patterns/04-large-blobs.md), [07. Multi-step processes](../patterns/07-multi-step-processes.md) |
| 7 | A user must see a new notification immediately. | | | [06. Real-time updates](../patterns/06-real-time-updates.md) |

## My open questions

See [Progress](../PROGRESS.md#open-questions).
