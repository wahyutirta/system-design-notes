# Idempotency

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

An operation is idempotent when two or more runs give the same result as one run.

- `SET balance = 100` is idempotent. Each run gives the same result.
- `balance = balance + 10` is not idempotent. Each run adds 10 again.

## Why?

- **Without it:** A retry charges a card two times, or sends two emails. Each retry becomes dangerous.
- **With it:** You can retry each operation safely, as many times as necessary.
- **Simple idea:** Two runs must give the same result as one run. This is what makes retries safe.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Any retry | Client retries, queue redelivery, workflow retries |
| Money or side effects | Payments, emails, orders, stock changes |
| At-least-once delivery | Most [message queues](message-queues.md) |
| Webhooks | A provider can send the same event two times. |

## How to introduce it?

1. **Find the steps with side effects:** a charge, an email, a write.
2. **Select where the key comes from:** a business ID (`order_id`), or a key that the client makes one time for each operation.
3. **Select the method:** an idempotency key table, a unique constraint or a conditional write.
4. **Tell how long you keep the key,** and what occurs if the same key comes with different parameters.
5. **Mention the crash window:** the work is complete, but the result is not reported.

## Where duplicates come from

Retries are necessary in distributed systems, and retries cause duplicate operations:

- A client sends a request again after a timeout, but the first request was successful.
- A queue delivers a message again after a worker stops. Most queues give "[at-least-once](message-queues.md#delivery-guarantees)" delivery.
- A [workflow engine](../patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended) runs a step again after a crash.

Without idempotency, a retry can charge a card two times or send two emails.

## The crash window

Each system that retries a step has a short time when the side effect is complete, but the system does not know it.

![The crash window: worker 1 charges the card and crashes, so worker 2 charges the card again](../images/concepts/crash-window.svg)

The orchestrator can be a queue, a [workflow engine](../patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended) or an HTTP client that retries. This problem occurs with all of them.

## How to make an operation idempotent

| Method | How it works | Example |
|---|---|---|
| Idempotency key | The client sends a unique key with each request. The server stores the key and the result. If the same key comes again, the server returns the stored result. | Payment APIs |
| Unique constraint | The database rejects a second row with the same key. | `UNIQUE (order_id)` in a `payments` table |
| Conditional write | The write occurs only if the data is in the expected state. | `UPDATE orders SET status = 'paid' WHERE id = 7 AND status = 'pending'` |
| Absolute values | Write the final value, not a change to the value. | `SET count = 42`, not `count = count + 1` |

### How an idempotency key works

![Idempotency key: the server saves the key and the result; the retry with the same key gets the stored result, and the card is charged one time](../images/concepts/idempotency-key.svg)

1. The client makes a key one time for the operation, for example `order-7`, and sends it with the request.
2. The server looks up the key. If the key is new, it saves the key with the status "in progress".
3. The server does the work, and saves the result with the key.
4. A retry with the same key finds the key. The server returns the stored result, and does not do the work again.

**Two requests with the same key at the same time:** The second request finds the key with the status "in progress". It must not start the work. It waits, or it gets an error such as HTTP `409`, and retries later. Save the key with a [conditional write](../patterns/03-contention.md#conditional-write) or a unique constraint, so that only one request can save it.

## Make the key stable

An idempotency key works only if each retry sends the same key.

- Make the key from a business ID, for example `order_id`.
- Do not make a new random key for each attempt. Each retry then looks like a new request.
- Know how long the server keeps a key. If your retries continue after the server removes the key, a retry becomes a new request. Thus, keep the total retry time shorter than the key lifetime.
- Send the same parameters with the same key.

## Example: the rules of one provider (Stripe API v1)

Each provider has its own rules. Read them before you design the retries. Stripe API v1 is one example:

- If you send the same key with different parameters, Stripe returns an error.
- Stripe can remove a key after 24 hours or more. A request with that key after its removal is a new request.
- Stripe saves the first response for a key, also a `500` error. A retry with the same key gets the same error. After a `500`, look up the payment status before you decide the next step.

## How tools apply this

| Tool | What causes the retry | What to use as the key |
|---|---|---|
| [Message queue](message-queues.md) (for example, [Amazon SQS](../technologies/sqs.md)) | The queue delivers the message again after its visibility timeout. | A business ID in the message, for example `order_id` |
| [Workflow engine](../patterns/07-multi-step-processes.md#option-2-a-workflow-engine-recommended) (for example, Temporal) | The engine retries the step after a timeout. | A business ID, or the workflow ID and the step ID. See [Temporal: The payment window](../technologies/temporal.md#the-payment-window-in-temporal). |
| [HTTP](http.md#methods) client | The client sends the request again after a timeout. | A key that the client makes one time for each operation, and sends in a header |

## Check yourself

<details>
<summary>1. Is <code>UPDATE accounts SET balance = balance - 10 WHERE id = 1</code> idempotent? How do you make it safe to retry?</summary>

No. Each run removes 10 again. Add an idempotency key: store a unique transaction ID in the same transaction, and skip the update if the ID already exists.
</details>

<details>
<summary>2. Why must a retry send the same key, and not a new random key?</summary>

The server finds duplicates by the key. A new key for each attempt looks like a new request, so the server does the work again.
</details>

<details>
<summary>3. Two requests with the same key arrive at the same time. What must the server do?</summary>

Only one request can save the key, for example with a unique constraint. The other request sees the status "in progress". It waits or gets an error, and it does not do the work.
</details>

<details>
<summary>4. A worker charged a card, and then crashed before it reported the result. What protects the customer?</summary>

An idempotency key that the payment provider stores, for example the order ID. The retry sends the same key, so the provider returns the first result and does not charge again.
</details>

## Related

- [05. Manage long-running tasks](../patterns/05-long-running-tasks.md)
- [07. Multi-step processes](../patterns/07-multi-step-processes.md)
- [03. Deal with contention](../patterns/03-contention.md): conditional writes.
- [Retries](retries.md)
- [Circuit breakers](circuit-breakers.md)

## Sources

- [Stripe: Idempotent requests](https://docs.stripe.com/api/idempotent_requests)
