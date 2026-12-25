# Progress

[Home](README.md) · [Cheatsheet](cheatsheet.md) · [Glossary](glossary.md)

Last update: 2026-12-25  
Current topic: [Delivery Framework](concepts/delivery-framework.md), with Twitter as the example

## Steps
- [x] [Functional requirements](concepts/requirements.md#functional-or-non-functional)
- [x] [Non-functional requirements](concepts/requirements.md#non-functional-checklist)
- [x] [Capacity estimation](concepts/capacity-estimation.md)
- [x] [Core entities](concepts/core-entities.md)
- [x] [API or system interface](concepts/api-design.md)
- [x] [High-level design: the method](concepts/high-level-design.md)
- [x] [Deep dives: the method](concepts/high-level-design.md#deep-dives)
- [ ] [Draw the full Twitter design](problems/twitter.md#high-level-design) (next)
- [ ] [Do the Twitter deep dives](problems/twitter.md#deep-dives)

## What I learned
- Functional = what a user can do. Non-functional = how well the system does it.
- Select availability or consistency for each feature, not for the full system.
- Redundancy = extra copies. Idempotency = two runs give the same result as one.
- A retry with the same idempotency key does not make a duplicate tweet.
- Calculate only when the result can change the design.
- FIFO = queue. LIFO = stack.
- Get the current user from the auth token, not from the request body.
- First make a simple design that works. Then make it better in the deep dives.
- Fan-out on write saves the tweet one time, and adds only its ID to the feed list of each follower.
- A user with 10 million followers: use fan-out on read with a cache. A user with 200 followers: use fan-out on write.

## Open questions
- Is the feed a core entity, or can we build it from User, Tweet and Follow?
- Do we add a Video entity, or put a video_url in Tweet?
- With fan-out on write, which component changes the feeds after the user sees "Posted"?
