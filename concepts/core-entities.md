# Core entities

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

**Stage 1 of 9: Method** · [Learning path](../README.md#learning-path) · Part of the [delivery framework](delivery-framework.md)

## What it is

Core entities are the main things in the system, for example User and Tweet. The [API](api-design.md) exchanges them, and the database stores them.

## Why?

- **Without it:** You and the interviewer use different words for the same thing. The [API](api-design.md) and the database then do not agree.
- **With it:** You have a short list of terms. The API and the data model start from it.
- **Simple idea:** Name the main things of the system first. Then build the API and the database around them.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| The [requirements](requirements.md) are complete | "Now I will list the core entities." |
| You start the [API](api-design.md) | The entities become the resources. |
| One word has two meanings | "Is a user a driver or a rider?" |

## How to introduce it?

1. **Write a simple bulleted list.** Three to five names are usually sufficient.
2. **Say that the list can grow.** "I will add entities and relations during the design."
3. **Do not write all the columns yet.** You do not know all the details at this step.
4. **Select clear names.** Good names are difficult to find, and some interviewers look at them.

**The downside:** A full [data model](data-modeling.md) at this step uses time, and you will probably change it later.

## How to find the entities

| Question | Example |
|---|---|
| Who are the actors? | A user who posts tweets |
| Can one person have two roles? | An Uber driver can also be a rider. |
| Which nouns are in the [functional requirements](requirements.md)? | "Users can post **tweets**." |

## Example: Twitter

| Functional requirement | Entity |
|---|---|
| Users can post tweets. | **User**, **Tweet** |
| Users can follow other users. | **Follow** |
| Users can view tweets from the users that they follow. | Uses Tweet and Follow. The feed is not a core entity, because the system can build it again from these two. |

**Follow** comes from a verb, but it is an entity. It is the relation between two users: the follower and the followee. The system must store it.

## Check yourself

<details>
<summary>1. How do you find the core entities of a new problem?</summary>

Look for the actors, and for the nouns in the functional requirements. Then ask if one person can have two roles.
</details>

<details>
<summary>2. Why do you not write the full data model at this step?</summary>

You do not know all the details yet. Start with a list of names, and add entities and relations during the design.
</details>

<details>
<summary>3. In a ride app, one person is a driver in the morning and a rider in the evening. What does this change?</summary>

Driver and rider are two roles of one person, not two different persons. Decide early how your entities show this, and use clear names.
</details>

## Related

- [Requirements](requirements.md): the step before.
- [API design](api-design.md): the step after.
- [REST](rest.md): entities become resources.
- [Data modeling](data-modeling.md): entities become tables.

## Sources

- [Hello Interview: Delivery framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery)

---

← Previous: [Capacity estimation](capacity-estimation.md) · Next: [API design](api-design.md) →
