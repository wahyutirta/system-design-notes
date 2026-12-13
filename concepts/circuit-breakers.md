# Circuit breakers

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

A circuit breaker sits between a caller and a remote service. It counts the failures of the calls. When the failures pass a limit, the breaker "opens": it rejects all calls immediately, without a call to the service. After a wait time, it lets a few test calls go through. If they are successful, it "closes" again.

The name comes from the electrical circuit breaker in a house. It cuts the power when there is a fault, so the fault cannot damage more of the house.

## Why?

- **Without it:** Service B is down. Each call from service A waits for a timeout, for example 5 seconds. Soon all the threads of A wait for B, and A also stops for its own users. The failure spreads up the call chain (a cascading failure). B also gets calls all the time, so it cannot recover.
- **With it:** A gets a fast error, and uses a fallback. Its threads stay free for other work. B gets no traffic for a short time, so it can recover.
- **Simple idea:** When a service fails again and again, stop calling it for a while, and give it time to recover.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| A dependency can be down for minutes | A payment provider, a recommendation service |
| A chain of services | The API calls service A, which calls service B. |
| A slow dependency can use all the threads | "What if the inventory service becomes very slow?" |
| A fallback is possible | Show cached prices, hide the recommendations. |
| The interviewer asks about a long outage | "What if the payment provider is down for 10 minutes?" |

## How to introduce it?

1. **Put one breaker around each remote dependency,** not one breaker for all of them.
2. **Say what counts as a failure:** timeouts and `5xx` errors, also very slow calls. A `4xx` error is usually the fault of the caller, so it does not count. The exception is `429` (too many requests): it means that the service is overloaded.
3. **Say the trip rule:** for example, more than 50% failures in the last 20 calls.
4. **Say the open wait time and the half-open test,** for example 30 seconds, then 3 test calls.
5. **Say the fallback:** cached data, a default value, a queue for later, or a smaller feature.
6. **Connect it to [retries](retries.md):** retries handle short failures. When the breaker is open, the retries stop.

## The three states

| State | What occurs | Next state |
|---|---|---|
| Closed | Requests go to the service. The breaker counts the failures. | Open, when the failures are more than a limit |
| Open | The breaker rejects all requests immediately. It does not call the service. | Half-open, after a wait time |
| Half-open | The breaker lets a small number of test requests go to the service. | Closed, if the tests are successful. Open, if they fail. |

![Circuit breaker states: closed, open and half-open, with the transitions between them](../images/concepts/circuit-breaker.svg)

## One outage, step by step

![Circuit breaker during an outage: failures open the breaker, the caller gets fast fallbacks, and a test call closes it again](../images/concepts/circuit-breaker-timeline.svg)

1. Service B starts to fail. The calls from A time out, and the breaker counts the failures.
2. The failure rate passes the limit. The breaker opens.
3. New calls get an error immediately. A uses its fallback, and does not wait for a timeout.
4. After the wait time, the breaker becomes half-open, and lets one test call go through.
5. The test call is successful, so the breaker closes. Normal traffic continues.

## Settings to decide

These ideas are the same in all tools. The names and default values differ.

| Setting | What it controls | Trade-off |
|---|---|---|
| What is a failure | Timeouts, `5xx` errors, `429`, slow calls | If the other `4xx` errors count, one bad client can open the breaker for all users. |
| Trip rule | A failure count, or a failure rate in a window of recent calls | A rate with a minimum number of calls does not open on 2 failures out of 3 calls. |
| Open wait time | How long the breaker rejects calls before a test | Too short: the service gets traffic before it recovers. Too long: users get the fallback for longer than necessary. |
| Half-open test calls | How many calls test the service | One call is a weak test. Too many calls can overload a service that only partly recovered. |

## Fallbacks

The breaker gives a fast error. The fallback decides what the user sees.

| Fallback | Example | Use it when |
|---|---|---|
| Cached or stale data | Show the product prices from the cache. | Old data is better than no data. |
| Default value | Show the popular items instead of the personal recommendations. | The feature is not important. |
| Queue for later | Accept the order, and charge the card when the provider is back. | The work can be done later. See [Message queues](message-queues.md). |
| Smaller feature | Hide the reviews section. | The page works without that part. |
| Fast error | "Payments are not available. Try again in a few minutes." | No fallback is correct, for example a payment that must be complete now. |

## Related ideas

- **[Bulkhead](threads-and-workers.md#concurrency-problems):** A separate pool of threads or connections for each dependency. One slow dependency cannot use all the threads. A breaker and a bulkhead are frequently used together.
- **Timeouts:** A breaker counts only the failures that it sees. Without a timeout, a slow call never fails. See [Retries: Timeouts](retries.md#timeouts).
- **[Load balancer](load-balancing.md#health-checks) health checks:** A load balancer removes one bad server from the group. A circuit breaker protects the caller from the full service.

## Where to put the breaker

| Location | How it works | Advantage | Disadvantage |
|---|---|---|---|
| In the code of the caller (a library) | Each call goes through the breaker object. | Full control. The fallback can use business logic. | Each service and each language needs the library. |
| In a proxy next to the service (a service mesh) | The proxy watches the calls and stops the traffic. | No code change. The same rules for all services. | The proxy cannot run a business fallback. It only returns an error. |

## How tools do this

| Tool | Circuit breaker |
|---|---|
| Resilience4j (Java), Polly (.NET) | A library with the three states, a failure-rate rule, a wait time and fallbacks |
| Envoy (proxy) | Two separate features. "Circuit breaking" limits the number of connections and pending requests to a group of servers. "Outlier detection" removes a server that returns too many errors. |
| [Message queue](message-queues.md), [Temporal](../technologies/temporal.md), AWS Step Functions | Not built in. Add it in the code of the worker or activity. |

## Check yourself

<details>
<summary>1. Service B is down, and each call waits 5 seconds for a timeout. Why can service A also go down?</summary>

All the threads of A wait for B, so A has no free threads for its other requests. This is a cascading failure. A circuit breaker gives a fast error, so the threads of A stay free.
</details>

<details>
<summary>2. What occurs in the half-open state?</summary>

The breaker lets a small number of test calls go to the service. If they are successful, the breaker closes. If they fail, the breaker opens again, and waits again.
</details>

<details>
<summary>3. Must a 404 error count as a failure for the breaker?</summary>

No. A `404` is the fault of the caller, not of the service. If such errors count, one bad client can open the breaker for all users. Only `429` is different among the `4xx` errors: it means that the service is overloaded.
</details>

<details>
<summary>4. How do a retry and a circuit breaker work together?</summary>

The retry handles a short failure of one request. The breaker handles a long outage of the full service. When the breaker is open, the retry logic must stop, and the caller uses the fallback.
</details>

## Related

- [Retries](retries.md)
- [Threads and workers](threads-and-workers.md): thread pool exhaustion and bulkheads.
- [Load balancing](load-balancing.md): health checks.
- [07. Multi-step processes](../patterns/07-multi-step-processes.md)

## Sources

- [Martin Fowler: CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html)
- [Microsoft Azure Architecture Center: Circuit Breaker pattern](https://learn.microsoft.com/azure/architecture/patterns/circuit-breaker)
- [AWS Prescriptive Guidance: Circuit breaker pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/circuit-breaker.html)
- [Envoy: Circuit breaking](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/circuit_breaking)
- [Envoy: Outlier detection](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/outlier)
