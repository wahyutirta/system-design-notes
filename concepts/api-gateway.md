# API gateway

[Home](../README.md) · [Cheatsheet](../cheatsheet.md) · [Glossary](../glossary.md)

## What it is

An API gateway is the one entry point for all clients. It receives each request, does the common checks, and routes the request to the correct service.

![API gateway: the client sends all requests to the gateway, the gateway selects the service from the path, and a load balancer selects one server of that service](../images/concepts/api-gateway.svg)

## Why?

- **Without it:** Each client must know the address of each service. Each service must do its own authentication, rate limiting and logging.
- **With it:** Clients know one address. The common checks are in one place, and you can change the services behind it.
- **Simple idea:** Put one reception desk in front of all your services. It checks each visitor, and sends them to the correct room.

## When to bring it up?

| Signal in the interview | Example |
|---|---|
| Many services behind one public API | Users, orders and payments are separate services. |
| Checks that each request needs | [Authentication](api-design.md#security-who-is-the-current-user), [rate limiting](api-design.md#rate-limiting), logging |
| The first box after the client in the [high-level design](high-level-design.md) | Client → API gateway → services |

## How to introduce it?

1. **Draw it in most designs,** between the client and the services.
2. **Say one sentence:** "The gateway does the authentication, the rate limiting and the routing."
3. **Continue immediately.** Do not spend much time on it. The interviewer usually wants to hear about the main problem.

**The downside:** It is one more step for each request. If it stops, all services are unreachable, so run many copies of it.

## Gateway or load balancer?

| | API gateway | [Load balancer](load-balancing.md) |
|---|---|---|
| Question that it answers | Which service? | Which server of that service? |
| Example | `/orders` goes to the order service. | The order service has 5 servers. Send this request to server 3. |
| Other work | Authentication, rate limiting, logging | Health checks |

Some tools can do both jobs, for example NGINX. An L7 load balancer can also route by path. If you have only one service, a load balancer is usually sufficient.

**Remember:** The gateway checks who the user is. Each service must still check if that user can read or change the data.

## Tools

AWS API Gateway, Kong, Apigee and NGINX.

## Check yourself

<details>
<summary>1. A request for <code>/orders/42</code> arrives. What does the gateway decide, and what does the load balancer decide?</summary>

The gateway selects the order service from the path. The load balancer selects one server of the order service.
</details>

<details>
<summary>2. The gateway already checks the login. Does the order service still need a check?</summary>

Yes. The gateway knows who the user is. The order service must check that order 42 belongs to that user.
</details>

<details>
<summary>3. How much time do you spend on the gateway in an interview?</summary>

One or two sentences. Draw it, name its jobs, and continue with the main problem.
</details>

## Related

- [Load balancing](load-balancing.md), [HTTPS](https.md)
- [API design](api-design.md): sessions, JWT and rate limiting.

## Sources

- [Hello Interview: Key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies)
- [Microsoft Azure Architecture Center: API gateways](https://learn.microsoft.com/en-us/azure/architecture/microservices/design/gateway)
- [Amazon API Gateway documentation](https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html)
