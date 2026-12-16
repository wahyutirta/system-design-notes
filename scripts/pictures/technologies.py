"""Pictures for technologies/. Each function returns one SVG document."""
from common import C, KIND, Box, Timeline, callout, connect, node, page, pill, text
from patterns import Canvas


def _group(x, y, w, h, title, color):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="none" stroke="{color}" stroke-width="2" '
            f'stroke-dasharray="7 5"/>' + text(x + w - 16, y + 24, title, 13, color, 800, "end"))


# ---------- Kafka ----------

def kafka_groups():
    c = Canvas()
    c.extra.append(_group(250, 100, 250, 405, "TOPIC: orders", KIND["queue"]["stroke"]))
    c.extra.append(_group(610, 100, 340, 245, "GROUP: email service", KIND["worker"]["stroke"]))
    c.extra.append(_group(610, 365, 340, 140, "GROUP: analytics", KIND["worker"]["stroke"]))
    c.add("pr", 110, 300, "app", "Producer", "key = user_id", w=150)
    for i, y in enumerate((190, 300, 410)):
        c.add(f"p{i}", 375, y, "queue", f"Partition {i}", w=170, h=74)
    c.add("a1", 780, 180, "worker", "Consumer 1", "reads P0 and P1", w=170)
    c.add("a2", 780, 290, "worker", "Consumer 2", "reads P2", w=170)
    c.add("b1", 780, 448, "worker", "Consumer 1", "reads P0, P1, P2", w=170)
    for i in range(3):
        c.arrow("pr", f"p{i}", "write")
    c.arrow("p0", "a1", "async")
    c.arrow("p1", "a1", "async")
    c.arrow("p2", "a2", "async")
    for i in range(3):
        c.arrow(f"p{i}", "b1", "async", dash=True)
    c.extra.append(text(60, 540, "In one group, each partition goes to one consumer. Each group gets all the messages.",
                        14, C["muted"]))
    return page("Kafka: partitions and consumer groups",
                "One topic, three partitions. Each consumer group reads the full topic.", c.svg(), h=570)


# ---------- RabbitMQ ----------

def rabbitmq_routing():
    c = Canvas()
    c.add("p", 100, 240, "app", "Producer", w=140)
    c.add("x", 400, 240, "exchange", "Topic exchange", w=170)
    c.add("q2", 680, 150, "queue", "Inventory queue", w=170)
    c.add("q1", 680, 330, "queue", "Email queue", w=170)
    c.add("c2", 900, 150, "worker", "Consumer", w=130)
    c.add("c1", 900, 330, "worker", "Consumer", w=130)
    c.add("dlx", 680, 490, "exchange", "Dead letter exchange", stroke=C["bad"], fill="#FEF2F2", w=190)
    c.add("dlq", 910, 490, "queue", "Dead letter queue", stroke=C["bad"], fill="#FEF2F2", w=170)
    c.arrow("p", "x", "write", label="key: order.created")
    c.arrow("x", "q2", "async")
    c.extra.append(text(520, 172, "binding: order.*", 13, C["async"], 700, "middle", halo=True))
    c.arrow("x", "q1", "async")
    c.extra.append(text(520, 322, "binding: order.*", 13, C["async"], 700, "middle", halo=True))
    c.arrow("q2", "c2", "async")
    c.arrow("q1", "c1", "async")
    c.arrow("q1", "dlx", "bad", dash=True)
    c.extra.append(text(520, 418, "rejected, or over", 13, C["bad"], 700, halo=True))
    c.extra.append(text(520, 436, "the delivery limit", 13, C["bad"], 700, halo=True))
    c.arrow("dlx", "dlq", "bad", dash=True)
    return page("RabbitMQ: exchange, bindings and dead lettering",
                "The exchange routes by key. A failed message goes to the dead letter exchange.", c.svg(), h=570)


# ---------- SQS ----------

def sqs_visibility():
    t = Timeline([("c1", "Consumer 1", "worker"), ("q", "SQS queue", "queue"), ("c2", "Consumer 2", "worker")], 130, 560)
    t.msg("c1", "q", "ReceiveMessage", "read", 1)
    y0 = t.y - 30
    t.crash("c1", "crash before DeleteMessage")
    t.gap(10)
    y1 = t.y
    t.band("q", y0, y1, "hidden for the\nvisibility timeout", KIND["queue"]["stroke"])
    t.note(["q"], "timeout ends: visible again", C["muted"])
    t.msg("c2", "q", "ReceiveMessage", "read", 2)
    t.note(["c2"], "do the work", KIND["worker"]["stroke"], "#FDF2F8")
    t.msg("c2", "q", "DeleteMessage (the ack)", "good", 3)
    t.note(["q"], "message removed", C["good"], "#F0FDF4")
    body = t.render(t.y - 20) + callout(690, 120, 270, "Set the timeout",
        "Longer than the usual processing time. Too short: two consumers process the same message.", KIND["queue"]["stroke"], 33)
    return page("SQS visibility timeout", "A received message is hidden, not removed. Only a delete removes it.",
                body, h=t.y + 30)


def _lanes(title, idea, sent, received, note, color, h=360):
    out = []
    def row(y, label, items):
        out.append(text(60, y + 28, label, 14, C["ink"], 700))
        for i, (s, col) in enumerate(items):
            fill = {"A": "#EFF6FF", "B": "#FFF7ED"}[s[0]]
            stroke = {"A": C["read"], "B": C["write"]}[s[0]]
            if col:
                stroke = col
            out.append(f'<rect x="{220+i*92}" y="{y}" width="82" height="44" rx="8" fill="{fill}" stroke="{stroke}" '
                       f'stroke-width="{3 if col else 1.8}"/>')
            out.append(text(220 + i * 92 + 41, y + 27, s, 14, C["ink"], 700, "middle"))
    row(140, "Sent", sent)
    out.append(f'<line x1="500" y1="196" x2="500" y2="236" stroke="#94A3B8" stroke-width="2.5" marker-end="url(#arr-reply)"/>')
    row(250, "Received", received)
    out.append(callout(60, 320, 880, "Result", note, color, 120))
    return page(title, idea, "\n".join(out), h=h)


def sqs_standard():
    return _lanes("SQS standard queue", "Very high throughput. Best-effort order. A message can arrive two times.",
                  [("A1", None), ("A2", None), ("B1", None), ("A3", None)],
                  [("A2", C["bad"]), ("A1", None), ("B1", None), ("A3", None), ("A2", C["bad"])],
                  "A2 arrives before A1, and A2 arrives two times. The consumer must be idempotent, and must not need order.",
                  C["bad"], h=410)


def sqs_fifo():
    return _lanes("SQS FIFO queue", "Order in each message group, and deduplication.",
                  [("A1", None), ("A2", None), ("B1", None), ("A3", None)],
                  [("A1", None), ("B1", None), ("A2", None), ("A3", None)],
                  "Group A (MessageGroupId = user A) stays in order: A1, A2, A3. Group B is independent. "
                  "A duplicate send in the 5-minute deduplication interval is removed.", C["good"], h=410)


# ---------- Temporal ----------

def temporal_run():
    t = Timeline([("c", "Client", "user"), ("s", "Temporal Service", "service"), ("w", "Worker", "worker")], 130, 560,
                 card_w=150)
    t.msg("c", "s", "Start the workflow", "write", 1)
    t.note(["s"], "record the event, add a workflow task", KIND["service"]["stroke"], "#F0FDFA")
    t.msg("w", "s", "Poll the task queue", "read", 2)
    t.msg("s", "w", "Workflow task", "async", dash=True)
    t.note(["w"], "run the workflow code until it must wait", KIND["worker"]["stroke"], "#FDF2F8")
    t.msg("w", "s", "Command: schedule activity ChargeCard", "write", 3)
    t.note(["s"], "record the event, add an activity task", KIND["service"]["stroke"], "#F0FDFA")
    t.msg("w", "s", "Poll the task queue", "read", 4)
    t.msg("s", "w", "Activity task", "async", dash=True)
    t.note(["w"], "run the activity", KIND["worker"]["stroke"], "#FDF2F8")
    t.msg("w", "s", "Activity result", "good", 5)
    t.note(["s"], "record the result, add a new workflow task", C["good"], "#F0FDF4")
    body = t.render(t.y - 20) + callout(700, 120, 260, "The history",
        "The service records each step as an event. After a worker crash, another worker replays the history and "
        "continues from the same point.", KIND["service"]["stroke"], 32)
    return page("How a Temporal workflow runs", "The worker polls for tasks. The service records each event in the history.",
                body, h=t.y + 30)



# ---------- gRPC ----------

def grpc_call_types():
    from concepts import _mini
    out = []
    out.append(_mini(40, "Unary", C["read"], [("req", 170, 180, ""), ("resp", 230, 240, "")],
                     ["1 request, 1 response", "like a function call"]))
    out.append(_mini(290, "Server streaming", C["read"], [
        ("req", 170, 176, ""), ("news", 220, 226, ""), ("news", 270, 276, ""), ("news", 320, 326, ""),
        ("news", 370, 376, "")], ["1 request, many responses", "download a large list"]))
    out.append(_mini(540, "Client streaming", C["read"], [
        ("req", 170, 176, ""), ("req", 220, 226, ""), ("req", 270, 276, ""), ("req", 320, 326, ""),
        ("resp", 380, 386, "")], ["many requests, 1 response", "upload metrics in parts"]))
    out.append(_mini(790, "Bidirectional", C["async"], [
        ("band", 160, 440, ""), ("two", 180, 210, ""), ("two", 260, 290, ""), ("two", 340, 370, "")],
        ["two independent streams", "chat, live sync"]))
    return page("The four gRPC call types", "Each call is one HTTP/2 stream. The stream can carry one message or many.",
                "\n".join(out), h=530)


def grpc_lb_proxy():
    c = Canvas()
    c.add("cl", 110, 250, "app", "Client", "one HTTP/2 connection", w=170)
    c.add("px", 470, 250, "lb", "L7 proxy", "reads each call", w=170)
    for i, y in enumerate((140, 250, 360)):
        c.add(f"s{i}", 800, y, "service", f"Server {i+1}", w=150, h=80)
    c.arrow("cl", "px", "read", label="calls A, B and C")
    for i, lab in enumerate("ABC"):
        c.arrow("px", f"s{i}", "read", label=f"call {lab}")
    return page("gRPC with an L7 proxy", "The proxy reads each call, and sends each call to a different server.",
                c.svg(), h=450)


def grpc_lb_client():
    c = Canvas()
    c.add("ns", 190, 150, "plain", "Service registry", "or lookaside load balancer", w=230, h=70, dashed=True)
    c.add("cl", 190, 360, "app", "Client", "has the server list", w=170)
    for i, y in enumerate((200, 330, 460)):
        c.add(f"s{i}", 840, y, "service", f"Server {i+1}", w=150, h=80)
    c.arrow("cl", "ns", "async", curve=-30)
    c.extra.append(text(138, 262, "which servers?", 13, C["async"], 600, "end"))
    c.arrow("ns", "cl", "reply", dash=True, curve=-30)
    c.extra.append(text(246, 262, "list of servers", 13, C["muted"], 600))
    for i in range(3):
        c.arrow("cl", f"s{i}", "read", label=("call A", "call B", "call C")[i], label_at=0.62)
    return page("gRPC with client-side load balancing", "The client gets the server list, opens a connection to each "
                "server, and selects a server for each call.", c.svg(), h=530)


PICTURES = {
    "kafka-consumer-groups.svg": kafka_groups,
    "rabbitmq-routing.svg": rabbitmq_routing,
    "sqs-visibility-timeout.svg": sqs_visibility,
    "sqs-standard.svg": sqs_standard,
    "sqs-fifo.svg": sqs_fifo,
    "temporal-workflow.svg": temporal_run,
    "grpc-call-types.svg": grpc_call_types,
    "grpc-lb-proxy.svg": grpc_lb_proxy,
    "grpc-lb-client.svg": grpc_lb_client,
}
