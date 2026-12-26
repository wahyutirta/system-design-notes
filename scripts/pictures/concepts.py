"""Pictures for concepts/. Each function returns one SVG document."""
import math

from common import (C, KIND, Box, Timeline, callout, connect, decision, key, legend, lines, node, num_badge,
                    page, pill, text)
from patterns import Canvas


def _two_timelines(title, idea, left, right, h_min=360):
    """Two small timelines side by side. left/right: (label, actors, build)."""
    parts, ys = [], []
    for (label, actors, build), (x0, x1) in zip((left, right), ((90, 400), (590, 900))):
        t = Timeline(actors, x0, x1, top=130, card_w=118)
        build(t)
        parts.append(t)
        ys.append(t.y)
    end = max(ys)
    body = []
    for (label, _, _), t, xm in zip((left, right), parts, (245, 745)):
        body.append(text(xm, 112, label, 15, C["muted"], 800, "middle"))
        body.append(t.render(end - 20))
    body.append(f'<line x1="500" y1="100" x2="500" y2="{end}" stroke="{C["line"]}" stroke-width="2"/>')
    return page(title, idea, "\n".join(body), h=max(end + 30, h_min))


# ---------- cache ----------

def cache_hit_miss():
    actors = [("a", "App", "app"), ("c", "Cache", "cache"), ("d", "Database", "db")]

    def hit(t):
        t.msg("a", "c", "Get user 42", "read", 1)
        t.msg("c", "a", "Value", "good", dash=True)
        t.note(["c"], "fast: no database read", C["good"], "#F0FDF4")

    def miss(t):
        t.msg("a", "c", "Get user 42", "read", 1)
        t.msg("c", "a", "Not found", "bad", dash=True)
        t.msg("a", "d", "Read user 42", "read", 2)
        t.msg("d", "a", "Value", "reply", dash=True)
        t.msg("a", "c", "Set user 42 with a TTL", "write", 3)
    return _two_timelines("Cache hit and cache miss", "A hit comes from memory. A miss reads the database and fills the cache.",
                          ("CACHE HIT", actors, hit), ("CACHE MISS", actors, miss))


def cache_layers():
    c = Canvas()
    stops = [("u", "user", "Client", "browser, app"), ("cdn", "cdn", "CDN", "near the user"),
             ("app", "app", "App server", "local cache"), ("dc", "cache", "Distributed cache", "Redis, Memcached"),
             ("db", "db", "Database", "buffer cache")]
    for i, (k, kind, label, sub) in enumerate(stops):
        c.add(k, 105 + i * 197, 230, kind, label, sub, w=160)
    for a, b in zip(stops, stops[1:]):
        c.arrow(a[0], b[0], "read", label="miss", label_dy=-12)
    for i in range(5):
        x = 105 + i * 197
        c.extra.append(pill(x, 305, "hit: stop here", C["good"], 11))
    c.extra.append(f'<line x1="60" y1="370" x2="940" y2="370" stroke="#94A3B8" stroke-width="2.5" '
                   f'marker-end="url(#arr-reply)" marker-start="url(#arr-reply)"/>')
    c.extra.append(text(60, 395, "Faster, closer to the user, but small and harder to control", 13, C["muted"], 600))
    c.extra.append(text(940, 395, "Shared by all users, larger, but each read is farther away", 13, C["muted"], 600, "end"))
    c.extra.append(text(60, 440, "A request goes from left to right. The first layer that has the data answers, "
                                 "and the layers after it get no work.", 14))
    return page("Where caches are", "A request can pass through many cache layers. Each hit stops it early.",
                c.svg(), h=480)


def stampede_lock():
    t = Timeline([("r1", "Request 1", "user"), ("r2", "Request 2", "user"), ("c", "Cache", "cache"),
                  ("d", "Database", "db")], 110, 820, card_w=130)
    t.msg("r1", "c", "Get post 42: miss", "read", 1)
    t.msg("r1", "c", "Get the lock: success", "write", 2)
    t.msg("r2", "c", "Get post 42: miss", "read")
    t.msg("r2", "c", "Get the lock: failed", "bad")
    t.note(["r2"], "wait a short time", C["muted"])
    t.msg("r1", "d", "Read post 42 (only one database read)", "read", 3)
    t.msg("r1", "c", "Set post 42, release the lock", "write", 4)
    t.msg("r2", "c", "Get post 42: hit", "good")
    return page("Cache stampede: request coalescing with a lock",
                "Only the request that gets the lock reads the database. The others wait, then read the cache.",
                t.render(t.y - 20), h=t.y + 20)


# ---------- CAP and PACELC ----------

def pacelc():
    out = []
    def card(cx, cy, w, h, title, body, color, fill):
        out.append(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{color}" '
                   f'stroke-width="2.5" filter="url(#shadow)"/>')
        out.append(text(cx, cy - h / 2 + 26, title, 16, color, 800, "middle"))
        for i, line in enumerate(body):
            out.append(text(cx, cy - h / 2 + 50 + 18 * i, line, 13, C["ink"], 400, "middle"))
        return Box(cx, cy, w, h)
    root = card(500, 140, 330, 64, "Is there a network partition?", [], "#475569", "#F8FAFC")
    p = card(270, 255, 250, 60, "Yes: select A or C", ["(CAP)"], "#475569", "#F8FAFC")
    e = card(730, 255, 250, 60, "No (Else): select L or C", ["(the E in PACELC)"], "#475569", "#F8FAFC")
    a = card(150, 400, 210, 110, "Availability", ["Answer every request.", "The data can be stale."], C["read"], "#EFF6FF")
    c1 = card(390, 400, 210, 110, "Consistency", ["Give an error,", "never stale data."], C["async"], "#F5F3FF")
    l = card(610, 400, 210, 110, "Latency", ["Asynchronous replicas.", "Fast, maybe stale."], C["read"], "#EFF6FF")
    c2 = card(850, 400, 210, 110, "Consistency", ["Synchronous replicas.", "No stale reads,", "slower writes."],
              C["async"], "#F5F3FF")
    arrows = [connect(root, p, "reply", label="yes"), connect(root, e, "reply", label="no"),
              connect(p, a, "reply"), connect(p, c1, "reply"), connect(e, l, "reply"), connect(e, c2, "reply")]
    out.append(text(270, 500, "Rare: only during a network failure", 13, C["muted"], 600, "middle"))
    out.append(text(730, 500, "All the time: replicas are always a little behind", 13, C["muted"], 600, "middle"))
    return page("PACELC", "During a partition, select A or C (CAP). Else, select latency or consistency.",
                "\n".join(arrows + out), h=530)


# ---------- replication ----------

def _repl(title, idea, build, note):
    t = Timeline([("c", "Client", "user"), ("p", "Primary", "db"), ("r1", "Replica 1", "db"), ("r2", "Replica 2", "db")],
                 110, 640, card_w=125)
    build(t)
    body = t.render(t.y - 20) + note
    return page(title, idea, body, h=max(t.y + 30, 340))


def repl_sync():
    def b(t):
        t.msg("c", "p", "Write x = 5", "write", 1)
        y = t.y - 30
        t.msg("p", "r1", "Copy x = 5", "async", 2)
        t.msg("p", "r2", "Copy x = 5", "async")
        t.msg("r1", "p", "Done", "reply", dash=True)
        t.msg("r2", "p", "Done", "reply", dash=True)
        t.msg("p", "c", "OK", "good", 3, dash=True)
        t.band("c", y, t.y - 50, "the client\nwaits", C["write"])
    return _repl("Synchronous replication", "The primary answers only after every replica has the write.", b,
                 callout(720, 120, 250, "Result", "No replica has stale data. Each write waits for the slowest replica.",
                         C["async"], 31))


def repl_async():
    def b(t):
        t.msg("c", "p", "Write x = 5", "write", 1)
        t.msg("p", "c", "OK, immediately", "good", 2, dash=True)
        y = t.y - 30
        t.gap(20)
        t.msg("p", "r1", "Copy x = 5, later", "async", 3)
        t.msg("p", "r2", "Copy x = 5, later", "async")
        t.band("r2", y, t.y - 50, "lag: still\nx = 4", C["bad"])
    return _repl("Asynchronous replication", "The primary answers immediately. The replicas get the write later.", b,
                 callout(720, 120, 250, "Result", "Fast writes. A read from a replica can be stale. If the primary fails "
                         "before the copy, the write is lost.", C["read"], 31))


def repl_semi():
    def b(t):
        t.msg("c", "p", "Write x = 5", "write", 1)
        t.msg("p", "r1", "Copy x = 5", "async", 2)
        t.msg("p", "r2", "Copy x = 5", "async")
        t.msg("r1", "p", "Done", "reply", dash=True)
        t.msg("p", "c", "OK", "good", 3, dash=True)
        t.msg("r2", "p", "Done, later", "reply", dash=True)
    return _repl("Semi-synchronous replication", "The primary waits for one replica only, not all of them.", b,
                 callout(720, 120, 250, "Result", "The write is on two servers before the client gets OK, but the client "
                         "does not wait for the slowest replica.", C["write"], 31))


def single_leader():
    c = Canvas()
    c.add("app", 130, 330, "app", "Clients")
    c.add("p", 450, 170, "db", "Primary", "accepts writes")
    for i, y in enumerate((130, 250, 370)):
        c.add(f"r{i}", 800, y, "db", f"Replica {i+1}", "serves reads")
    c.arrow("app", "p", "write", label="all writes")
    for i in range(3):
        c.arrow("p", f"r{i}", "async", dash=True, label="copy" if i == 0 else None)
    c.arrow("app", "r2", "read", label="reads", label_at=0.45)
    return page("Single leader", "One primary gets all writes. Replicas copy it and serve reads.", c.svg(), h=460)


def multi_leader():
    c = Canvas()
    c.add("ua", 120, 250, "user", "Users in Europe", w=160)
    c.add("la", 380, 250, "db", "Leader EU", "accepts writes")
    c.add("lb", 640, 250, "db", "Leader Asia", "accepts writes")
    c.add("ub", 890, 250, "user", "Users in Asia", w=150)
    c.arrow("ua", "la", "write", label="write")
    c.arrow("ub", "lb", "write", label="write")
    c.arrow("la", "lb", "async", curve=40, dash=True, label="send writes")
    c.arrow("lb", "la", "async", curve=40, dash=True, label="send writes")
    c.extra.append(callout(330, 360, 360, "Conflict",
                           "Both leaders change the same row at the same time. The system must merge or select one.",
                           C["bad"], 46))
    return page("Multi-leader", "Many nodes accept writes, and send their writes to each other.", c.svg(), h=480)


def leaderless():
    c = Canvas()
    c.add("w", 140, 180, "app", "Client: write")
    c.add("r", 140, 380, "app", "Client: read")
    for i, y in enumerate((150, 280, 410)):
        c.add(f"n{i}", 560, y, "db", f"Node {i+1}", "has the new value" if i < 2 else "old value",
              stroke=None if i < 2 else "#94A3B8", fill=None if i < 2 else "#F8FAFC")
    c.arrow("w", "n0", "write")
    c.arrow("w", "n1", "write", label="W = 2", label_at=0.5)
    c.arrow("r", "n1", "read", label="R = 2", label_at=0.5)
    c.arrow("r", "n2", "read")
    c.extra.append(legend(720, 130, [
        (1, "write", "N = 3 copies. A write goes to W = 2 nodes."),
        (2, "read", "A read asks R = 2 nodes."),
        (3, "good", "W + R = 4 > N = 3, so each read reaches at least one node with the latest write (node 2)."),
    ], width=28, divider_bottom=470))
    return page("Leaderless (quorum)", "The client writes to many nodes and reads from many nodes.", c.svg())


def replication_lag():
    t = Timeline([("u", "User", "user"), ("p", "Primary", "db"), ("r", "Replica", "db")], 130, 560)
    t.msg("u", "p", "Write: name = Ann", "write", 1)
    t.msg("p", "u", "OK", "reply", dash=True)
    y = t.y - 30
    t.msg("u", "r", "Read the name", "read", 2)
    t.msg("r", "u", "name = Bob (old, stale)", "bad", dash=True)
    t.msg("p", "r", "Copy: name = Ann", "async", 3)
    t.band("r", y, t.y - 50, "replication\nlag", C["bad"])
    t.note(["r"], "Now the replica has name = Ann", C["good"], "#F0FDF4")
    body = t.render(t.y - 20) + callout(690, 120, 270, "Fix: read-your-writes",
        "After a user writes, send the reads from that user to the primary for a short time.", C["good"], 33)
    return page("Replication lag", "With asynchronous replication, a read can reach a replica before the write.",
                body, h=t.y + 30)


# ---------- retries and circuit breakers ----------

def circuit_breaker():
    out = []
    states = {"closed": (210, 260, C["good"], "#F0FDF4", "CLOSED", ["Requests go to the service.", "Count the failures."]),
              "open": (790, 260, C["bad"], "#FEF2F2", "OPEN", ["Reject all requests at once.", "Do not call the service."]),
              "half": (500, 450, "#D97706", "#FFFBEB", "HALF-OPEN", ["Let a few test", "requests go through."])}
    boxes = {}
    for k, (cx, cy, col, fill, title, body) in states.items():
        out.append(f'<rect x="{cx-125}" y="{cy-55}" width="250" height="110" rx="55" fill="{fill}" stroke="{col}" '
                   f'stroke-width="3" filter="url(#shadow)"/>')
        out.append(text(cx, cy - 14, title, 18, col, 800, "middle"))
        for i, line in enumerate(body):
            out.append(text(cx, cy + 10 + 18 * i, line, 13, C["ink"], 400, "middle"))
        boxes[k] = Box(cx, cy, 250, 110)
    arrows = [
        connect(boxes["closed"], boxes["open"], "bad", label="failures more than the limit", curve=-60),
        connect(boxes["open"], boxes["half"], "reply", label="after a wait time", curve=-20, label_dy=-10),
        connect(boxes["half"], boxes["closed"], "good", label="tests successful", curve=-20, label_dy=-10),
        connect(boxes["half"], boxes["open"], "bad", label="a test fails", curve=-60, label_dy=18),
    ]
    out.append(f'<circle cx="60" cy="260" r="8" fill="{C["ink"]}"/>'
               f'<line x1="68" y1="260" x2="80" y2="260" stroke="{C["ink"]}" stroke-width="3" marker-end="url(#arr-ink)"/>')
    return page("Circuit breaker", "Three states. Stop calling a service that fails again and again, then test it again.",
                "\n".join(arrows + out), h=540)


def backoff():
    out = []
    base_x, base_y, unit = 120, 440, 15
    waits = [1, 2, 4, 8, 16]
    x = base_x
    out.append(f'<line x1="{base_x}" y1="{base_y}" x2="940" y2="{base_y}" stroke="#94A3B8" stroke-width="2"/>')
    for i, w in enumerate(waits):
        h = min(w, 12) * unit
        bw = 110
        out.append(f'<rect x="{x}" y="{base_y-h}" width="{bw}" height="{h}" rx="6" fill="{C["read"]}" opacity="0.85"/>')
        jit = h * 0.5
        out.append(f'<rect x="{x}" y="{base_y-h-jit}" width="{bw}" height="{jit}" rx="6" fill="{C["read"]}" opacity="0.18" '
                   f'stroke="{C["read"]}" stroke-dasharray="4 4"/>')
        out.append(text(x + bw / 2, base_y - h - jit - 10, f"{w} s" if w <= 12 else "16 s: capped at 12 s", 15 if w <= 12 else 13, C["ink"], 800, "middle"))
        out.append(text(x + bw / 2, base_y + 22, f"retry {i+1}", 13, C["muted"], 600, "middle"))
        x += bw + 50
    out.append(f'<line x1="{base_x-10}" y1="{base_y-12*unit}" x2="940" y2="{base_y-12*unit}" stroke="{C["bad"]}" '
               f'stroke-width="2" stroke-dasharray="7 5"/>')
    out.append(text(base_x, base_y - 12 * unit - 8, "maximum interval: 12 s", 13, C["bad"], 700))
    out.append(f'<rect x="120" y="482" width="16" height="14" fill="{C["read"]}" opacity="0.85"/>'
               + text(144, 494, "wait: doubles each time", 13, C["muted"]))
    out.append(f'<rect x="340" y="482" width="16" height="14" fill="{C["read"]}" opacity="0.18" stroke="{C["read"]}" '
               f'stroke-dasharray="4 4"/>' + text(364, 494, "jitter: a random extra part, different for each client", 13,
                                                 C["muted"]))
    return page("Exponential backoff with jitter",
                "Wait longer after each failure, and add a random part, so clients do not retry at the same time.",
                "\n".join(out), h=520)


# ---------- message queues ----------

def mq_overview():
    c = Canvas()
    c.add("cl", 100, 260, "user", "Client", w=120)
    c.add("api", 300, 260, "app", "API server")
    c.add("q", 510, 260, "queue", "Message queue")
    for i, y in enumerate((140, 260, 380)):
        c.add(f"w{i}", 720, y, "worker", f"Worker {i+1}")
    c.add("db", 910, 260, "db", "Database", w=130)
    c.arrow("cl", "api", "read", curve=25, label="request")
    c.arrow("api", "cl", "reply", curve=25, dash=True, label="respond now")
    c.arrow("api", "q", "write", label="message")
    for i in range(3):
        c.arrow("q", f"w{i}", "async")
        c.arrow(f"w{i}", "db", "write")
    return page("Message queue", "The API only writes a message. Workers do the slow work at their own speed.",
                c.svg(), h=470)


def mq_ack():
    t = Timeline([("p", "Producer", "app"), ("q", "Queue", "queue"), ("c1", "Consumer 1", "worker"),
                  ("c2", "Consumer 2", "worker")], 110, 820, card_w=130)
    t.msg("p", "q", "Send message", "write", 1)
    t.msg("q", "c1", "Deliver", "async", 2)
    t.crash("c1", "crash before the ack")
    t.note(["q"], "no ack: timeout or closed connection", C["muted"])
    t.msg("q", "c2", "Deliver again", "async", 3)
    t.note(["c2"], "do the work", KIND["worker"]["stroke"], "#FDF2F8")
    t.msg("c2", "q", "Ack", "good", 4)
    t.note(["q"], "remove the message", C["good"], "#F0FDF4")
    return page("Acknowledgement (ack)",
                "The broker removes a message only after the ack. Without an ack, another consumer gets it.",
                t.render(t.y - 20), h=t.y + 20)


def _guarantee(title, idea, build, note, color):
    t = Timeline([("q", "Queue", "queue"), ("c", "Consumer", "worker"), ("d", "Database", "db")], 130, 560)
    build(t)
    return page(title, idea, t.render(t.y - 20) + callout(690, 120, 270, "Result", note, color, 33), h=max(t.y + 30, 330))


def at_most_once():
    def b(t):
        t.msg("q", "c", "Deliver message", "async", 1)
        t.msg("c", "q", "Ack first", "good", 2)
        t.note(["q"], "message removed", C["muted"])
        t.crash("c", "crash during the work")
    return _guarantee("At-most-once", "Ack before the work.", b,
                      "The message arrives 0 or 1 time. After a crash, it is lost.", C["bad"])


def at_least_once():
    def b(t):
        t.msg("q", "c", "Deliver message", "async", 1)
        t.msg("c", "d", "Do the work", "write", 2)
        t.crash("c", "crash before the ack")
        t.msg("q", "c", "Deliver again", "async", 3)
        t.msg("c", "d", "Do the work again: duplicate", "bad", 4)
        t.msg("c", "q", "Ack", "good", 5)
    return _guarantee("At-least-once", "Ack after the work.", b,
                      "Nothing is lost, but duplicates can occur. The consumer must be idempotent.", C["write"])


def exactly_once():
    def b(t):
        t.msg("q", "c", "Deliver: order 7", "async", 1)
        t.msg("c", "d", "Key order 7: new, do the work", "write", 2)
        t.crash("c", "crash before the ack")
        t.msg("q", "c", "Deliver again: order 7", "async", 3)
        t.msg("c", "d", "Key order 7: already done, skip", "good", 4)
        t.msg("c", "q", "Ack", "good", 5)
    return _guarantee("Exactly-once processing", "At-least-once delivery plus an idempotent consumer.", b,
                      "The message can arrive two times, but it has its effect one time only.", C["good"])


def competing_consumers():
    c = Canvas()
    c.add("p", 120, 260, "app", "Producer")
    c.add("q", 400, 260, "queue", "Queue", "m1 m2 m3")
    for i, y in enumerate((140, 260, 380)):
        c.add(f"w{i}", 720, y, "worker", f"Worker {i+1}")
        c.arrow("q", f"w{i}", "async", label=f"m{i+1}")
    c.arrow("p", "q", "write", label="m1, m2, m3")
    c.extra.append(text(860, 265, "each message goes", 13, C["muted"], 600))
    c.extra.append(text(860, 283, "to one worker", 13, C["muted"], 600))
    return page("Competing consumers (work queue)", "Many workers share one queue. Each message goes to one worker.",
                c.svg(), h=460)


def pub_sub_model():
    c = Canvas()
    c.add("p", 120, 260, "app", "Order service")
    c.add("t", 400, 260, "queue", "Topic", "order placed")
    for i, (y, name) in enumerate(((140, "Email"), (260, "Analytics"), (380, "Inventory"))):
        c.add(f"s{i}", 720, y, "worker", name, "subscriber group")
        c.arrow("t", f"s{i}", "async", label="copy")
    c.arrow("p", "t", "write", label="order placed")
    c.extra.append(text(860, 265, "each group gets", 13, C["muted"], 600))
    c.extra.append(text(860, 283, "its own copy", 13, C["muted"], 600))
    return page("Publish/subscribe (pub/sub)", "One event, one copy for each subscriber group.", c.svg(), h=460)


def partition_key():
    out = []
    rows = [("Partition 0", ["u7", "u3", "u7", "u9"]), ("Partition 1", ["u42 +100", "u5", "u42 -50", "u8"]),
            ("Partition 2", ["u1", "u6", "u1", "u2"])]
    x0 = 330
    for r, (name, cells) in enumerate(rows):
        y = 150 + r * 95
        out.append(text(x0 - 20, y + 28, name, 14, C["ink"], 700, "end"))
        for i, cl in enumerate(cells):
            hot = cl.startswith("u42")
            fill, stroke = ("#FEF3C7", "#D97706") if hot else ("#F5F3FF", "#A78BFA")
            out.append(f'<rect x="{x0+i*118}" y="{y}" width="108" height="44" rx="8" fill="{fill}" stroke="{stroke}" '
                       f'stroke-width="{2.5 if hot else 1.5}"/>')
            out.append(text(x0 + i * 118 + 54, y + 27, cl, 14, C["ink"], 700 if hot else 500, "middle"))
        out.append(f'<line x1="{x0+4*118}" y1="{y+22}" x2="{x0+4*118+60}" y2="{y+22}" stroke="{C["async"]}" '
                   f'stroke-width="3" marker-end="url(#arr-async)"/>')
        out.append(text(x0 + 4 * 118 + 70, y + 27, "one consumer", 13, C["muted"], 600))
    out.append(f'<line x1="{x0}" y1="125" x2="{x0+4*118-10}" y2="125" stroke="#94A3B8" stroke-width="2" '
               f'marker-end="url(#arr-reply)"/>')
    out.append(text(x0, 117, "order in the partition: oldest first", 12, C["muted"], 600))
    out.append(text(60, 455, "partition = hash(user_id) mod 3. Both messages of user 42 (deposit +100, then withdraw -50)", 14))
    out.append(text(60, 476, "go to partition 1, and one consumer processes them in sequence.", 14))
    return page("Partition key keeps order", "Messages with the same key go to the same partition, so they stay in order.",
                "\n".join(out), h=510)


def dlq_flow():
    c = Canvas()
    c.add("p", 110, 220, "app", "Producer")
    c.add("q", 340, 220, "queue", "Main queue")
    c.add("c", 590, 220, "worker", "Consumer")
    c.add("dlq", 590, 400, "queue", "Dead-letter queue", stroke=C["bad"], fill="#FEF2F2", w=170)
    c.add("ops", 870, 400, "user", "On-call engineer", w=160)
    c.arrow("p", "q", "write")
    c.arrow("q", "c", "async")
    c.arrow("c", "dlq", "bad", label="after N failed attempts", label_dy=0, label_at=0.5)
    c.arrow("dlq", "ops", "bad", dash=True, label="alert")
    c.arrow("dlq", "q", "reply", dash=True, curve=-40, label="redrive after the fix", label_at=0.5)
    return page("Dead-letter queue (DLQ)", "A poison message moves aside, so it does not block the messages behind it.",
                c.svg(), h=490)


def queue_vs_log():
    out = []
    def row(y, title, cells, removed):
        out.append(text(60, y - 18, title, 15, C["ink"], 800))
        for i, cl in enumerate(cells):
            gone = i < removed
            out.append(f'<rect x="{60+i*92}" y="{y}" width="82" height="44" rx="8" fill="{"#F1F5F9" if gone else "#F5F3FF"}" '
                       f'stroke="{"#CBD5E1" if gone else "#A78BFA"}" stroke-width="1.5"'
                       f'{" stroke-dasharray=\"4 4\"" if gone else ""}/>')
            out.append(text(60 + i * 92 + 41, y + 27, cl, 14, "#94A3B8" if gone else C["ink"], 600, "middle"))
    row(150, "Queue: the broker removes each message after the ack", [f"m{i}" for i in range(1, 9)], 4)
    out.append(text(60, 222, "m1 to m4 are acked and gone. No replay.", 13, C["muted"]))
    row(300, "Log: messages stay until the retention time ends", [f"offset {i}" for i in range(8)], 0)
    for name, at, col, dy in (("Consumer group A", 6, C["read"], -1), ("Consumer group B", 2, C["async"], 1)):
        x = 60 + at * 92 + 41
        y = 300 - 8 if dy < 0 else 352
        tip = 300 - 2 if dy < 0 else 346
        out.append(f'<path d="M{x-8},{y + (0 if dy > 0 else -10)} L{x+8},{y + (0 if dy > 0 else -10)} L{x},{tip}" fill="{col}"/>'
                   if dy < 0 else f'<path d="M{x-8},{y+10} L{x+8},{y+10} L{x},{tip}" fill="{col}"/>')
        out.append(text(x, (y - 16) if dy < 0 else (y + 30), name, 13, col, 700, "middle"))
    out.append(text(60, 420, "Each group keeps its own position (offset). A group can move back and read old messages "
                             "again (replay).", 13, C["muted"]))
    return page("Retention: queue or log", "A queue deletes acked messages. A log keeps them, so consumers can replay.",
                "\n".join(out), h=460)


# ---------- idempotency ----------

def crash_window():
    t = Timeline([("o", "Orchestrator", "service"), ("w1", "Worker 1", "worker"), ("w2", "Worker 2", "worker"),
                  ("p", "Payment provider", "cdn")], 150, 820, card_w=150)
    t.msg("o", "w1", "Job: ChargeCard", "async", 1)
    t.msg("w1", "p", "Charge the card", "write", 2)
    t.msg("p", "w1", "Charge successful", "good", dash=True)
    t.crash("w1", "crash before it reports the result")
    t.note(["o"], "timeout without a result", C["muted"])
    t.msg("o", "w2", "Give the job to another worker", "async", 3)
    t.msg("w2", "p", "Charge the card again", "bad", 4)
    t.note(["p"], "no idempotency key: pays two times", C["bad"], "#FEF2F2")
    return page("The crash window", "The side effect is complete, but the system does not know it, so it retries.",
                t.render(t.y - 20), h=t.y + 20)


# ---------- load balancing ----------

def lb_overview():
    c = Canvas()
    for i, y in enumerate((150, 260, 370)):
        c.add(f"u{i}", 100, y, "user", "User", w=110, h=76)
    c.add("lb", 340, 260, "lb", "Load balancer")
    c.add("a1", 600, 150, "app", "App server 1")
    c.add("a2", 600, 260, "app", "App server 2")
    c.add("a3", 600, 370, "app", "App server 3", "health check failed", stroke=C["bad"], fill="#FEF2F2", dashed=True)
    c.add("db", 870, 205, "db", "Database", w=130)
    for i in range(3):
        c.arrow(f"u{i}", "lb", "read")
    c.arrow("lb", "a1", "read")
    c.arrow("lb", "a2", "read")
    c.arrow("lb", "a3", "bad", dash=True, label="no traffic", label_at=0.55)
    c.arrow("a1", "db", "read")
    c.arrow("a2", "db", "read")
    return page("Load balancer", "One address for the clients. Many identical servers behind it. Only healthy servers get traffic.",
                c.svg(), h=470)


def l4_l7():
    out = []
    def envelope(x, y, open_):
        out.append(f'<rect x="{x}" y="{y}" width="300" height="170" rx="10" fill="#FFFBEB" stroke="#D97706" stroke-width="2.5"/>')
        if not open_:
            out.append(f'<path d="M{x},{y} L{x+150},{y+85} L{x+300},{y}" fill="none" stroke="#D97706" stroke-width="2"/>')
        out.append(f'<rect x="{x+150}" y="{y+108}" width="138" height="48" rx="6" fill="white" stroke="#94A3B8"/>')
        out.append(text(x + 160, y + 128, "to 10.0.0.5", 13, C["ink"], 700))
        out.append(text(x + 160, y + 146, "port 443", 13, C["ink"], 700))
    envelope(80, 150, False)
    out.append(text(230, 130, "L4 load balancer", 17, C["read"], 800, "middle"))
    out.append(text(80, 350, "Reads only the envelope: IP address and port.", 14))
    out.append(text(80, 370, "Does not open it. Selects a server for the connection.", 14))
    envelope(560, 150, True)
    out.append(f'<rect x="600" y="100" width="220" height="130" rx="8" fill="white" stroke="#64748B" stroke-width="2" '
               f'filter="url(#shadow)"/>')
    for i, line in enumerate(["GET /api/orders", "Host: shop.example", "Cookie: session=...", "Authorization: ..."]):
        out.append(text(615, 128 + i * 24, line, 13, C["ink"], 600 if i == 0 else 400))
    out.append(text(710, 90, "L7 load balancer", 17, C["async"], 800, "middle"))
    out.append(text(560, 350, "Opens the envelope and reads the letter: path,", 14))
    out.append(text(560, 370, "headers, cookies. Selects a server for each request.", 14))
    return page("L4 and L7: a letter in an envelope", "L4 reads the address. L7 opens the envelope and reads the request.",
                "\n".join(out), h=410)


def lb_choose():
    svg, h = decision([
        ("Is the traffic HTTP, gRPC or WebSocket?", "No", "L4", "read"),
        ("Routing by path, header or cookie, or a feature for each request?", "Yes", "L7", "async"),
        ("HTTP/2 or gRPC?", "Yes", "L7", "async"),
        ("Must TLS stay encrypted until the server?", "Yes", "L4 with TLS passthrough", "read"),
        ("Extreme throughput and only simple spreading?", "Yes", "L4", "read"),
    ], ("L7, the usual default", "async"))
    return page("How to choose L4 or L7", "Answer the questions in sequence. The first match decides.", svg, h=h + 20)


def l4_plus_l7():
    c = Canvas()
    c.add("cl", 100, 260, "user", "Clients", w=120)
    c.add("l4", 300, 260, "lb", "L4 load balancer", "fast entry point", w=170)
    c.add("p1", 540, 180, "lb", "L7 proxy 1")
    c.add("p2", 540, 340, "lb", "L7 proxy 2")
    c.add("api", 830, 180, "app", "API servers")
    c.add("img", 830, 340, "app", "Image servers")
    c.arrow("cl", "l4", "read")
    c.arrow("l4", "p1", "read", label="connections")
    c.arrow("l4", "p2", "read")
    for p in ("p1", "p2"):
        c.arrow(p, "api", "async", label="/api" if p == "p1" else None, label_at=0.3)
        c.arrow(p, "img", "async", label="/images" if p == "p2" else None, label_at=0.3)
    return page("Use L4 and L7 together", "The L4 load balancer spreads connections. The L7 proxies route each request.",
                c.svg(), h=450)


def consistent_hashing():
    cx, cy, r = 300, 300, 170
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#CBD5E1" stroke-width="10"/>']
    def pos(deg, rr=r):
        a = math.radians(deg - 90)
        return cx + rr * math.cos(a), cy + rr * math.sin(a)
    servers = [("A", 20, C["read"]), ("B", 140, C["good"]), ("C", 250, "#D97706")]
    new = ("D", 80, C["async"])
    keys = [(35, "A"), (60, "A"), (100, "B"), (125, "B"), (170, "C"), (210, "C"), (300, "A"), (340, "A")]
    # keys between A (20) and D (80) move to D
    owner_after = {35: "D", 60: "D"}
    colors = {s[0]: s[2] for s in servers + [new]}
    # arcs that belong to D
    x1, y1 = pos(20)
    x2, y2 = pos(80)
    out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{C["async"]}" '
               f'stroke-width="10" opacity="0.35"/>')
    for deg, owner in keys:
        x, y = pos(deg)
        col = colors[owner_after.get(deg, owner)]
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="white" stroke="{col}" stroke-width="3"/>')
    for name, deg, col in servers + [new]:
        x, y = pos(deg)
        dashed = ' stroke-dasharray="5 4"' if name == "D" else ""
        out.append(f'<rect x="{x-24:.1f}" y="{y-18:.1f}" width="48" height="36" rx="10" fill="{col}"{dashed} '
                   f'stroke="white" stroke-width="3" filter="url(#shadow)"/>')
        out.append(text(x, y + 6, name, 16, "white", 800, "middle"))
    ax, ay = pos(55, r + 52)
    out.append(text(ax, ay, "keys that move to D", 13, C["async"], 700, "middle", halo=True))
    out.append(f'<path d="M{cx-30},{cy} A30,30 0 1 1 {cx+30},{cy}" fill="none" stroke="#94A3B8" stroke-width="2.5" '
               f'marker-end="url(#arr-reply)"/>')
    out.append(text(cx, cy + 30, "clockwise", 13, C["muted"], 600, "middle"))
    out.append(legend(560, 120, [
        (1, "read", "Put each server on a ring at hash(server)."),
        (2, "read", "Put each key on the ring at hash(key). The key belongs to the next server clockwise."),
        (3, "async", "Add server D: it takes only the keys between A and D. About 1/N of the keys move."),
        (4, "good", "Virtual nodes: put each server on the ring many times, to spread the keys more equally."),
    ], width=40, divider_bottom=520))
    return page("Consistent hashing", "Adding or removing a server moves only a small part of the keys.",
                "\n".join(out), h=540)


# ---------- real-time collaboration ----------

def lww():
    t = Timeline([("a", "User A", "user"), ("s", "Server", "app"), ("b", "User B", "user")], 130, 560)
    t.note(["s"], "document: Hello", C["muted"])
    t.msg("a", "s", "Full document: Hello world", "write", 1)
    t.msg("b", "s", "Full document: Hello!", "write", 2)
    t.note(["s"], "keeps the last one: Hello!", C["bad"], "#FEF2F2")
    t.msg("s", "a", "Hello!  (your \"world\" is lost)", "bad", dash=True)
    body = t.render(t.y - 20) + callout(690, 120, 270, "Good for",
        "A single value that one user changes at a time: a title, a color, a setting.", C["good"], 33)
    return page("Last write wins", "The server keeps the last version it receives. Concurrent edits are lost.",
                body, h=t.y + 30)


def _doc(x, y, chars, label, color="#94A3B8", ids=None, dead=()):
    out = [text(x, y - 12, label, 13, C["muted"], 700)]
    for i, ch in enumerate(chars):
        gone = i in dead
        out.append(f'<rect x="{x+i*46}" y="{y}" width="40" height="44" rx="8" fill="{"#F1F5F9" if gone else "white"}" '
                   f'stroke="{color}" stroke-width="2"{" stroke-dasharray=\"4 3\"" if gone else ""}/>')
        out.append(text(x + i * 46 + 20, y + 26, ch, 17, "#94A3B8" if gone else C["ink"], 700, "middle"))
        if ids:
            out.append(text(x + i * 46 + 20, y + 60, ids[i], 11, C["muted"], 600, "middle"))
    return "\n".join(out)


def naive_ops():
    out = []
    out.append(text(250, 115, "User A", 16, C["read"], 800, "middle"))
    out.append(text(720, 115, "User B", 16, C["write"], 800, "middle"))
    out.append(_doc(160, 150, "abc", "start"))
    out.append(_doc(630, 150, "abc", "start"))
    out.append(_doc(160, 250, "Xabc", "A inserts X at 0", C["read"]))
    out.append(_doc(630, 250, "ab", "B deletes position 2 (the c)", C["write"]))
    out.append(_doc(160, 350, "Xac", "applies B's delete at 2: removes b!", C["bad"]))
    out.append(_doc(630, 350, "Xab", "applies A's insert at 0", C["good"]))
    out.append(pill(500, 372, "different!", C["bad"], 13, filled=True))
    out.append(text(60, 450, "B's operation points to position 2, but A's insert moved the text. "
                             "OT, CRDT and differential sync fix this in different ways.", 14))
    return page("Send only the changes, without adjustment", "A position becomes wrong when another edit happens first.",
                "\n".join(out), h=480)


def ot():
    t = Timeline([("a", "User A", "user"), ("s", "Server", "app"), ("b", "User B", "user")], 130, 560)
    t.msg("a", "s", "Insert X at 0 (version 1)", "write", 1)
    t.msg("b", "s", "Delete at 2 (version 1)", "write", 2)
    t.note(["s"], "order: A first, then B", C["muted"])
    t.note(["s"], "transform B: delete at 3", C["async"], "#F5F3FF")
    t.msg("s", "b", "Insert X at 0", "async", 3)
    t.msg("s", "a", "Delete at 3", "async", 4)
    t.note(["a", "s", "b"], "both copies: Xab", C["good"], "#F0FDF4", bold=True)
    body = t.render(t.y - 20) + callout(690, 120, 270, "How it works",
        "A central server puts all operations in one order, and adjusts the positions of the operations that were made on an older version.",
        C["async"], 33)
    return page("Operational transformation (OT)", "The server orders the operations and transforms the positions.",
                body, h=t.y + 30)


def crdt():
    out = []
    out.append(text(250, 115, "User A", 16, C["read"], 800, "middle"))
    out.append(text(720, 115, "User B", 16, C["write"], 800, "middle"))
    out.append(_doc(160, 150, "abc", "start", ids=["A1", "A2", "A3"]))
    out.append(_doc(630, 150, "abc", "start", ids=["A1", "A2", "A3"]))
    out.append(_doc(160, 265, "Xabc", "insert X(B1) before A1", C["read"], ids=["B1", "A1", "A2", "A3"]))
    out.append(_doc(630, 265, "abc", "delete A3: tombstone", C["write"], ids=["A1", "A2", "A3"], dead=(2,)))
    out.append(_doc(160, 380, "Xabc", "apply: delete A3", C["good"], ids=["B1", "A1", "A2", "A3"], dead=(3,)))
    out.append(_doc(630, 380, "Xabc", "apply: insert B1 before A1", C["good"], ids=["B1", "A1", "A2", "A3"], dead=(3,)))
    out.append(pill(500, 402, "same: Xab", C["good"], 13, filled=True))
    out.append(text(60, 490, "Operations point to IDs that never change, not to positions. "
                             "Each copy can apply them in any order.", 14))
    return page("CRDT", "Each character has a unique ID. A delete leaves a tombstone.", "\n".join(out), h=520)


def diff_sync():
    c = Canvas()
    c.add("cd", 130, 200, "app", "Client document")
    c.add("cs", 130, 400, "plain", "Client shadow", "last synchronized")
    c.add("ss", 640, 400, "plain", "Server shadow", "last synchronized")
    c.add("sd", 640, 200, "app", "Server document")
    c.arrow("cd", "cs", "read", num=1, label="diff", label_at=0.5)
    c.arrow("cs", "ss", "write", num=2, label="send the patch")
    c.arrow("ss", "sd", "async", num=3, label="fuzzy patch", label_at=0.5)
    c.arrow("sd", "cd", "reply", num=4, dash=True, curve=-50, label="same loop in the other direction")
    c.extra.append(legend(780, 130, [
        (1, "read", "Compare the document with its shadow."),
        (2, "write", "Send the difference (a patch)."),
        (3, "async", "Apply it exactly to the shadow, and best effort to the document."),
        (4, "reply", "Repeat, in both directions."),
    ], width=22, divider_bottom=470))
    return page("Differential synchronization", "A loop of diff and patch, with a shadow copy on each side.", c.svg())


def rtc_choose():
    svg, h = decision([
        ("Small separate values, and rare conflicts?", "Yes", "Last write wins for each field", "write"),
        ("Long offline editing, or peer-to-peer?", "Yes", "CRDT library", "good"),
        ("Text, always online, with a central server?", "Yes", "OT, or a CRDT library with a server", "async"),
        ("Simplest, any format, some loss acceptable?", "Yes", "Differential synchronization", "read"),
    ], ("CRDT library", "good"))
    return page("How to choose a merge method", "Answer the questions in sequence. The first yes decides.", svg, h=h + 20)


# ---------- threads and workers ----------

def worker_pool():
    out = []
    out.append(f'<rect x="60" y="200" width="200" height="90" rx="12" fill="#F5F3FF" stroke="#7C3AED" stroke-width="2.5" '
               f'filter="url(#shadow)"/>')
    for i in range(6):
        out.append(f'<rect x="{78+i*28}" y="220" width="22" height="34" rx="4" fill="#7C3AED" opacity="{0.4+i*0.1:.2f}"/>')
    out.append(text(160, 276, "Queue: jobs waiting", 14, C["ink"], 700, "middle"))
    boxes = []
    for w, y in enumerate((130, 290, 450)):
        out.append(f'<rect x="420" y="{y-60}" width="300" height="120" rx="14" fill="#FDF2F8" stroke="#DB2777" '
                   f'stroke-width="2.5" filter="url(#shadow)"/>')
        out.append(text(440, y - 32, f"Worker process {w+1}", 15, C["ink"], 700))
        busy = (3, 4, 2)[w]
        for s in range(4):
            full = s < busy
            out.append(f'<rect x="{440+s*68}" y="{y-14}" width="58" height="48" rx="8" fill="{"#DB2777" if full else "white"}" '
                       f'stroke="#DB2777" stroke-width="2"{"" if full else " stroke-dasharray=\"4 3\""}/>')
            out.append(text(440 + s * 68 + 29, y + 15, "busy" if full else "free", 12, "white" if full else "#DB2777", 700,
                            "middle"))
        boxes.append(Box(570, y, 300, 120))
    qb = Box(160, 245, 200, 90)
    arrows = [connect(boxes[w], qb, "async", label="pull: I have a free slot" if w == 1 else None, label_dy=-10)
              for w in (1, 2)]
    out.append(legend(770, 130, [
        (1, "async", "A worker takes a new job only when it has a free slot (pull, not push)."),
        (2, "async", "Total capacity = workers × slots."),
        (3, "read", "Scale on the queue depth: a longer queue means more workers."),
    ], width=24, divider_bottom=520))
    return page("Worker pool", "Each worker has N slots. Workers pull jobs when they have a free slot.",
                "\n".join(arrows + out), h=540)


def retry_amplification():
    c = Canvas()
    xs = {"u": 90, "api": 290, "a": 490, "b": 690, "db": 890}
    def row(y, prefix, counts, roles, widths):
        c.add(prefix + "u", xs["u"], y, "user", "User", w=110, h=76)
        c.add(prefix + "api", xs["api"], y, "app", "API", w=130, h=76)
        c.add(prefix + "a", xs["a"], y, "service", "Service A", w=130, h=76)
        c.add(prefix + "b", xs["b"], y, "service", "Service B", w=130, h=76)
        c.add(prefix + "db", xs["db"], y, "db", "Database", w=130, h=76)
        names = ["u", "api", "a", "b", "db"]
        for (k1, k2), n, role, wd in zip(zip(names, names[1:]), counts, roles, widths):
            c.arrow(prefix + k1, prefix + k2, role, width=wd)
            mx = (xs[k1] + xs[k2]) / 2
            c.extra.append(pill(mx, y + 34, n, C[role] if role != "read" else C["read"], 12, filled=role == "bad"))
    c.extra.append(text(40, 125, "EACH LAYER RETRIES 3 TIMES", 13, C["bad"], 800))
    row(190, "x", ["1 request", "3 calls", "9 calls", "27 calls"], ["read", "read", "write", "bad"], [3, 3, 5, 8])
    c.extra.append(f'<line x1="40" y1="285" x2="960" y2="285" stroke="{C["line"]}" stroke-width="2"/>')
    c.extra.append(text(40, 320, "FIX: ONLY SERVICE B (THE LAYER ABOVE THE DATABASE) RETRIES. THE OTHER LAYERS FAIL FAST.", 13, C["good"], 800))
    row(385, "y", ["1 request", "1 call", "1 call", "3 calls"], ["read", "read", "read", "read"], [3, 3, 3, 3])
    c.extra.append(text(40, 470, "3 × 3 × 3 = 27. The database gets 27 times more load exactly when it is slow.", 14))
    c.extra.append(text(40, 492, "Also use backoff with jitter, a retry budget and a circuit breaker.", 14, C["muted"]))
    return page("Retry amplification", "When each layer retries, one user request can become many calls at the bottom.",
                c.svg(), h=520)


def circuit_breaker_timeline():
    t = Timeline([("a", "Service A (caller)", "app"), ("br", "Circuit breaker", "lb"), ("b", "Service B", "service")],
                 130, 560, card_w=170)
    t.note(["br"], "CLOSED: count the failures", C["good"], "#F0FDF4")
    t.msg("a", "br", "Call", "read", 1, gap=36)
    t.msg("br", "b", "Call", "read", gap=36)
    t.msg("b", "br", "Timeout, 5xx", "bad", dash=True)
    t.note(["br"], "too many failures: OPEN", C["bad"], "#FEF2F2", bold=True)
    t.msg("a", "br", "Call", "read", 2, gap=36)
    t.msg("br", "a", "Error now: use the fallback", "bad", dash=True)
    t.note(["b"], "no traffic: time to recover", C["muted"])
    t.note(["br"], "after the wait time: HALF-OPEN", "#D97706", "#FFFBEB", bold=True)
    t.msg("br", "b", "One test call", "read", 3, gap=36)
    t.msg("b", "br", "OK", "good", dash=True)
    t.note(["br"], "test successful: CLOSED", C["good"], "#F0FDF4", bold=True)
    t.msg("a", "br", "Call", "read", 4, gap=36)
    t.msg("br", "b", "Call", "read")
    body = t.render(t.y - 20) + callout(690, 120, 270, "Why it helps",
        "While the breaker is open, A gets an error in microseconds, not after a 5-second timeout. "
        "The threads of A stay free, and B gets time to recover.", C["good"], 33)
    return page("Circuit breaker during an outage",
                "Failures open the breaker. Calls fail fast. A test call closes it again.", body, h=t.y + 20)


def cap_partition():
    actors = [("c", "Client", "user"), ("r", "Replica", "db"), ("p", "Primary", "db")]

    def common(t):
        t.note(["p"], "x = 5 (new)", C["write"], "#FFF7ED")
        t.note(["r"], "x = 4 (old)", C["muted"])
        t.note(["r", "p"], "network partition", C["bad"], "#FEF2F2", bold=True)
        t.msg("c", "r", "Read x", "read", 1)

    def cp(t):
        common(t)
        t.msg("r", "c", "Error: try later", "bad", 2, dash=True)
        t.note(["r"], "correct, but not available", C["async"], "#F5F3FF")

    def ap(t):
        common(t)
        t.msg("r", "c", "x = 4 (stale)", "write", 2, dash=True)
        t.note(["r"], "available, but stale", C["read"], "#EFF6FF")
    return _two_timelines("CAP during a network partition",
                          "The replica cannot reach the primary. It must give an error (CP) or old data (AP).",
                          ("CP: SELECT CONSISTENCY", actors, cp), ("AP: SELECT AVAILABILITY", actors, ap), h_min=420)


def idempotency_key():
    t = Timeline([("c", "Client", "user"), ("api", "API server", "app"), ("k", "Key store", "db"),
                  ("p", "Payment provider", "service")], 110, 840, card_w=150)
    t.msg("c", "api", "Pay, key = order-7", "write", 1)
    t.msg("api", "k", "order-7: new, save it", "write", 2)
    t.msg("api", "p", "Charge the card", "write", 3)
    t.msg("api", "k", "Save the result for order-7", "write", 4)
    t.msg("api", "c", "OK (lost in the network)", "bad", dash=True)
    t.note(["c"], "timeout: retry", C["muted"])
    t.msg("c", "api", "Retry: pay, key = order-7", "write", 5)
    t.msg("api", "k", "order-7: found", "read", 6)
    t.msg("k", "api", "Stored result", "reply", dash=True)
    t.msg("api", "c", "OK, no second charge", "good", 7, dash=True)
    return page("Idempotency key", "The server stores the key and the result. A retry with the same key gets the stored result.",
                t.render(t.y - 20), h=t.y + 20)


def failover_lease():
    t = Timeline([("o", "Old primary", "db"), ("l", "Lock service", "service"), ("r", "Replica", "db")], 200, 590,
                 card_w=140)
    t.note(["o"], "primary, lease until 10:00:10", C["good"], "#F0FDF4")
    t.msg("o", "l", "Renew the lease", "async", 1)
    t.note(["o", "l"], "network partition", C["bad"], "#FEF2F2", bold=True)
    t.note(["o"], "cannot renew: stops writes at 10:00:10", C["bad"], "#FEF2F2")
    t.msg("r", "l", "Lease expired? Elect me", "async", 2)
    t.msg("l", "r", "You are the primary: term 2", "good", 3, dash=True)
    t.note(["r"], "new primary: accepts writes", C["good"], "#F0FDF4", bold=True)
    body = t.render(t.y - 20) + callout(710, 120, 260, "Why wait for the lease",
        "Without the wait, the old primary and the new primary can accept writes at the same time (split brain). "
        "A fencing token (the term) also lets the storage reject late writes from term 1.", C["async"], 33)
    return page("Failover without split brain",
                "The new primary starts only after the lease of the old primary ends.", body, h=max(t.y + 30, 440))


def cpu_vs_io():
    out = []
    work, wait = C["async"], "#CBD5E1"
    out.append(text(40, 120, "CPU-BOUND: 4 CORES", 14, C["ink"], 800))
    for i in range(4):
        y = 145 + i * 44
        out.append(text(40, y + 21, f"Thread {i+1}", 13, C["muted"], 600))
        out.append(f'<rect x="120" y="{y}" width="330" height="30" rx="6" fill="{work}" opacity="0.85"/>')
        out.append(text(285, y + 20, f"computes on core {i+1}", 12, "white", 700, "middle"))
    y = 145 + 4 * 44
    out.append(text(40, y + 21, "Thread 5", 13, C["muted"], 600))
    out.append(f'<rect x="120" y="{y}" width="330" height="30" rx="6" fill="white" stroke="{C["bad"]}" '
               f'stroke-dasharray="5 4" stroke-width="1.5"/>')
    out.append(text(285, y + 20, "waits for a free core", 12, C["bad"], 700, "middle"))
    out.append(text(40, 400, "All cores are busy all the time.", 14))
    out.append(text(40, 420, "Threads ≈ cores. A 5th thread only waits,", 14))
    out.append(text(40, 440, "and adds context switches.", 14))
    out.append(f'<line x1="500" y1="105" x2="500" y2="470" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(540, 120, "I/O-BOUND: 1 CORE, 10 MS COMPUTE + 90 MS WAIT", 14, C["ink"], 800))
    x0, px = 610, 3.3
    for i in range(10):
        y = 140 + i * 24
        out.append(text(x0 - 12, y + 14, f"T{i+1}", 12, C["muted"], 600, "end"))
        out.append(f'<rect x="{x0}" y="{y}" width="{100*px}" height="17" rx="4" fill="{wait}" opacity="0.6"/>')
        out.append(f'<rect x="{x0+i*10*px}" y="{y}" width="{10*px}" height="17" rx="4" fill="{work}"/>')
    out.append(f'<line x1="{x0}" y1="385" x2="{x0+100*px}" y2="385" stroke="#94A3B8" stroke-width="2" marker-end="url(#arr-reply)"/>')
    out.append(text(x0, 402, "0 ms", 12, C["muted"], 600, "middle"))
    out.append(text(x0 + 100 * px, 402, "100 ms", 12, C["muted"], 600, "middle"))
    out.append(text(540, 430, "Each thread waits most of the time. 10 threads in turn", 14))
    out.append(text(540, 450, "keep the core busy: 1 × (1 + 90 / 10) = 10 threads.", 14))
    out.append(f'<rect x="40" y="478" width="16" height="14" rx="3" fill="{work}"/>' + text(64, 490, "computes (uses a core)", 13, C["muted"]))
    out.append(f'<rect x="260" y="478" width="16" height="14" rx="3" fill="{wait}"/>' + text(284, 490, "waits (I/O)", 13, C["muted"]))
    return page("CPU-bound and I/O-bound threads", "Work that computes needs about one thread for each core. Work that waits needs many threads.",
                "\n".join(out), h=515)


# ---------- sharding ----------

def hash_sharding():
    c = Canvas()
    c.add("app", 110, 280, "app", "App servers")
    c.add("r", 340, 280, "lb", "Router", "hash(user_id) mod 3", w=175)
    c.add("s0", 600, 150, "db", "Shard 0", "users 3, 6, 9 ...")
    c.add("s1", 600, 280, "db", "Shard 1", "users 1, 4, 7 ...")
    c.add("s2", 600, 410, "db", "Shard 2", "users 2, 5, 8 ...")
    c.arrow("app", "r", "write", num=1)
    for s, u in (("s0", "user 6"), ("s1", "user 7"), ("s2", "user 8")):
        c.arrow("r", s, "write", label=u, label_at=0.55)
    c.extra.append(legend(735, 120, [
        (1, "write", "The router hashes the shard key."),
        (2, "write", "The result selects one shard. The same user always goes to the same shard."),
        (3, "write", "Neighbor IDs go to different shards, so the writes spread equally."),
    ], width=30, divider_bottom=470))
    return page("Hash sharding", "shard = hash(key) mod N. The data spreads equally across the shards.", c.svg())


def range_sharding():
    c = Canvas()
    c.add("app", 110, 280, "app", "App servers")
    c.add("r", 340, 280, "lb", "Router", "find the range", w=160)
    c.add("s0", 600, 150, "db", "Shard 0", "IDs 1 to 1,000,000", w=180)
    c.add("s1", 600, 280, "db", "Shard 1", "IDs 1,000,001 to 2M", w=180)
    c.add("s2", 600, 410, "db", "Shard 2", "IDs above 2M", w=180, stroke=C["bad"], fill="#FEF2F2")
    c.arrow("app", "r", "write", num=1)
    c.arrow("r", "s0", "reply", dash=True, label="old users", label_at=0.55)
    c.arrow("r", "s1", "reply", dash=True, label="old users", label_at=0.55)
    c.arrow("r", "s2", "write", num=2, label="all new sign-ups", label_at=0.55)
    c.extra.append(pill(600, 470, "hot shard", C["bad"], 12, filled=True))
    c.extra.append(legend(735, 120, [
        (1, "write", "The router finds the range that holds the key."),
        (2, "write", "New IDs are always the largest, so all new data goes to the last shard."),
        (3, "read", "A range query, for example IDs 10 to 500, goes to one shard only."),
    ], width=30, divider_bottom=470))
    return page("Range sharding", "Each shard holds one range of keys. Range queries are cheap, but new data can make one shard hot.",
                c.svg())


def when_to_shard():
    svg, h = decision([
        ("Can indexes, a bigger server or archiving old data fix it?", "Yes", "Do that first", "good"),
        ("Is the data too large for one server?", "Yes", "Shard", "write"),
        ("Are the writes more than one primary can take?", "Yes", "Shard", "write"),
        ("Are the reads more than one server can serve?", "Yes", "Read replicas and a cache first", "read"),
    ], ("Do not shard yet", "good"))
    return page("When to shard", "Sharding is the last step, not the first. Justify it with a number.", svg, h=h + 20)


def directory_sharding():
    c = Canvas()
    c.add("app", 110, 250, "app", "App server", "caches the table", w=160)
    c.add("dir", 420, 140, "plain", "Directory", "key → shard", w=170, stroke=C["async"], fill="#F5F3FF")
    for i, (y, sub) in enumerate(((120, None), (240, None), (360, None))):
        c.add(f"s{i}", 860, y, "db", f"Shard {i}", w=140, h=80)
    c.add("s3", 860, 490, "db", "Shard 3", "one celebrity", w=150, h=80, stroke=C["write"], fill="#FFF7ED")
    c.arrow("app", "dir", "read", num=1, label="Where is user 42?", label_at=0.62)
    c.arrow("dir", "app", "reply", dash=True, curve=55, label="shard 2", label_at=0.5)
    c.arrow("app", "s2", "write", num=2, label="read or write", label_at=0.55)
    rows = [("user 1", "shard 0"), ("user 9", "shard 1"), ("user 42", "shard 2"), ("user 7 (celebrity)", "shard 3")]
    x0, y0 = 40, 380
    c.extra.append(text(x0, y0 - 14, "THE DIRECTORY (A LOOKUP TABLE)", 12, C["muted"], 700))
    for i, (k, v) in enumerate(rows):
        y = y0 + i * 34
        hot = "celebrity" in k
        c.extra.append(f'<rect x="{x0}" y="{y}" width="300" height="30" rx="6" fill="{"#FFF7ED" if hot else "#F8FAFC"}" '
                       f'stroke="{C["write"] if hot else "#CBD5E1"}" stroke-width="1.5"/>')
        c.extra.append(text(x0 + 14, y + 20, k, 13, C["ink"], 600))
        c.extra.append(text(x0 + 286, y + 20, v, 13, C["ink"], 700, "end"))
    c.extra.append(text(400, 520, "Each request asks the directory first.", 14))
    c.extra.append(text(400, 540, "You can move any key: change its row.", 14))
    return page("Directory-based sharding", "A lookup table says which shard holds each key. Any mapping is possible.",
                c.svg(), h=570)


def hot_key_hybrid():
    c = Canvas()
    c.add("app", 100, 270, "app", "App server", w=140)
    c.add("r", 300, 270, "lb", "Router", w=140)
    c.add("dir", 560, 140, "plain", "Hot-key directory", "a few entries", w=190, stroke=C["async"], fill="#F5F3FF")
    c.add("ring", 560, 400, "plain", "Consistent hashing", "all other keys", w=190, stroke=C["read"], fill="#EFF6FF")
    c.add("cel", 860, 140, "db", "Celebrity shard", "bigger server", w=170, stroke=C["write"], fill="#FFF7ED")
    c.add("s0", 860, 330, "db", "Shard 0", w=150, h=76)
    c.add("s1", 860, 460, "db", "Shard 1", w=150, h=76)
    c.arrow("app", "r", "read")
    c.arrow("r", "dir", "read", num=1, label="Hot key?", label_at=0.5)
    c.arrow("dir", "cel", "write", label="yes: user 7", label_at=0.5)
    c.arrow("r", "ring", "read", num=2, label="no", label_at=0.5)
    c.arrow("ring", "s0", "read", label="user 42", label_at=0.55)
    c.arrow("ring", "s1", "read")
    return page("Hot keys: a directory for a few keys, hashing for the rest",
                "Look up the few hot keys first. Send all other keys by consistent hashing.", c.svg(), h=530)


def scatter_gather():
    c = Canvas()
    c.extra.append(text(40, 118, "QUERY WITH THE SHARD KEY: POSTS OF USER 42", 13, C["good"], 800))
    c.add("a1", 100, 195, "app", "App", w=110, h=76)
    c.add("r1", 290, 195, "lb", "Router", w=130, h=76)
    for i, x in enumerate((560, 730, 900)):
        hit = i == 0
        c.add(f"t{i}", x, 195, "db", f"Shard {i}", w=140, h=76,
              stroke=None if hit else "#CBD5E1", fill=None if hit else "#F8FAFC")
    c.arrow("a1", "r1", "read")
    c.arrow("r1", "t0", "read", label="hash(42) → shard 0", label_at=0.5)
    c.extra.append(f'<line x1="40" y1="275" x2="960" y2="275" stroke="{C["line"]}" stroke-width="2"/>')
    c.extra.append(text(40, 310, "QUERY WITHOUT THE SHARD KEY: POSTS WITH TAG #CATS (SCATTER-GATHER)", 13, C["bad"], 800))
    c.add("a2", 100, 400, "app", "App", w=110, h=76)
    c.add("r2", 290, 400, "lb", "Router", "merge, sort, top 10", w=170, h=86)
    for i, x in enumerate((560, 730, 900)):
        c.add(f"b{i}", x, 400, "db", f"Shard {i}", w=140, h=76)
    c.arrow("a2", "r2", "read")
    c.arrow("r2", "b0", "read")
    c.arrow("r2", "b1", "read", curve=55)
    c.arrow("r2", "b2", "read", curve=72)
    c.extra.append(text(40, 515, "Scatter-gather asks every shard and waits for the slowest one. More shards make it slower.", 14))
    return page("Cross-shard query: one shard or all shards",
                "A query with the shard key goes to one shard. A query without it must ask every shard.", c.svg(), h=540)


def bank_transfer():
    actors = [("co", "Coordinator", "service"), ("a", "Shard A: Bob", "db"), ("b", "Shard B: Alice", "db")]

    def tpc(t):
        t.msg("co", "a", "Prepare: Bob -5", "write", 1, gap=36)
        t.msg("co", "b", "Prepare: Alice +5", "write")
        t.msg("a", "co", "Ready", "good", 2, dash=True, gap=36)
        t.msg("b", "co", "Ready", "good", dash=True)
        t.crash("co", "crash")
        t.note(["a"], "both rows locked: wait", C["bad"], "#FEF2F2", bold=True)

    def saga(t):
        t.msg("co", "a", "Bob -5", "write", 1, gap=36)
        t.msg("a", "co", "OK", "good", dash=True)
        t.msg("co", "b", "Alice +5", "write", 2, gap=36)
        t.msg("b", "co", "Failed", "bad", dash=True)
        t.msg("co", "a", "Compensate: Bob +5", "async", 3)
        t.note(["a"], "Bob is back to the start", C["good"], "#F0FDF4")
    return _two_timelines("Transfer $5 from Bob to Alice across two shards",
                          "2PC locks both rows and blocks if the coordinator fails. A saga undoes the done step.",
                          ("2PC (TWO-PHASE COMMIT)", actors, tpc), ("SAGA WITH COMPENSATION", actors, saga), h_min=420)



# ---------- consistent hashing ----------

DBC = {"DB1": "#2563EB", "DB2": "#15803D", "DB3": "#D97706", "DB4": "#7C3AED"}


def _ring(cx, cy, r, nodes, keys=(), arcs=(), box_w=56):
    """A hash ring. nodes: (name, deg, style) with style solid, new or removed. keys: (deg, owner).
    arcs: (from_deg, to_deg, color), clockwise."""
    def pos(deg, rr=r):
        a = math.radians(deg - 90)
        return cx + rr * math.cos(a), cy + rr * math.sin(a)
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#E2E8F0" stroke-width="12"/>']
    for d1, d2, col in arcs:
        x1, y1 = pos(d1)
        x2, y2 = pos(d2)
        large = 1 if (d2 - d1) % 360 > 180 else 0
        out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" '
                   f'stroke-width="12" opacity="0.35"/>')
    for deg, owner in keys:
        x, y = pos(deg)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="white" stroke="{DBC[owner]}" stroke-width="3"/>')
    for name, deg, style in nodes:
        x, y = pos(deg)
        base = name.split("-")[0]
        col = DBC[base]
        if style == "removed":
            out.append(f'<rect x="{x-box_w/2:.1f}" y="{y-15:.1f}" width="{box_w}" height="30" rx="9" fill="#FEF2F2" '
                       f'stroke="{C["bad"]}" stroke-width="2" stroke-dasharray="5 4"/>')
            out.append(text(x, y + 5, base, 13, C["bad"], 800, "middle"))
            out.append(f'<path d="M{x-box_w/2+4:.1f},{y-11:.1f} L{x+box_w/2-4:.1f},{y+11:.1f}" stroke="{C["bad"]}" stroke-width="2"/>')
        else:
            dash = ' stroke-dasharray="5 4"' if style == "new" else ""
            out.append(f'<rect x="{x-box_w/2:.1f}" y="{y-15:.1f}" width="{box_w}" height="30" rx="9" fill="{col}" '
                       f'stroke="white" stroke-width="3"{dash} filter="url(#shadow)"/>')
            out.append(text(x, y + 5, base, 13, "white", 800, "middle"))
    return out, pos


def ch_mod_n():
    out = []
    hashes = list(range(12))
    x0, y0, cw = 230, 150, 58
    labels = [("hash(key)", None), ("mod 3: 3 servers", 3), ("mod 4: add 1 server", 4)]
    for r, (label, n) in enumerate(labels):
        y = y0 + r * 62
        out.append(text(x0 - 16, y + 27, label, 14, C["ink"], 700, "end"))
        for i, h in enumerate(hashes):
            x = x0 + i * cw
            if n is None:
                fill, stroke, val, tc = "#F8FAFC", "#CBD5E1", str(h), C["ink"]
            else:
                val = f"S{h % n}"
                moved = n == 4 and (h % 4) != (h % 3)
                fill, stroke, tc = (("#FEF2F2", C["bad"], C["bad"]) if moved else ("#F0FDF4", C["good"], C["ink"]))
            out.append(f'<rect x="{x}" y="{y}" width="{cw-8}" height="42" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>')
            out.append(text(x + (cw - 8) / 2, y + 26, val, 14, tc, 700, "middle"))
    out.append(f'<rect x="230" y="355" width="16" height="16" rx="4" fill="#FEF2F2" stroke="{C["bad"]}" stroke-width="1.8"/>'
               + text(254, 368, "the key moves to a different server", 13, C["muted"]))
    out.append(f'<rect x="530" y="355" width="16" height="16" rx="4" fill="#F0FDF4" stroke="{C["good"]}" stroke-width="1.8"/>'
               + text(554, 368, "the key stays", 13, C["muted"]))
    out.append(text(40, 420, "9 of the 12 keys move when you add one server. If you remove a server, the same occurs.", 15))
    out.append(text(40, 444, "For a cache, almost all reads become misses. For a database, almost all data must move.", 15, C["muted"]))
    return page("The problem with hash(key) mod N", "When N changes, almost every key gets a different server.",
                "\n".join(out), h=480)


def ch_ring():
    nodes = [("DB1", 30, "solid"), ("DB2", 150, "solid"), ("DB3", 260, "solid")]
    keys = [(70, "DB2"), (110, "DB2"), (190, "DB3"), (230, "DB3"), (300, "DB1"), (340, "DB1")]
    out, pos = _ring(280, 310, 170, nodes, keys)
    # event 42 at 70 -> DB2 at 150, clockwise arrow outside the ring
    r2 = 205
    x1, y1 = pos(74, r2)
    x2, y2 = pos(144, r2)
    out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r2},{r2} 0 0 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{C["ink"]}" '
               f'stroke-width="2.5" marker-end="url(#arr-ink)"/>')
    lx, ly = pos(70, 238)
    out.append(text(lx, ly, "event 42", 13, C["ink"], 700, "middle", halo=True))
    x1, y1 = pos(304, r2)
    x2, y2 = pos(24, r2)
    out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r2},{r2} 0 0 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{C["ink"]}" '
               f'stroke-width="2.5" marker-end="url(#arr-ink)"/>')
    lx, ly = pos(300, 240)
    out.append(text(lx, ly, "event 7", 13, C["ink"], 700, "middle", halo=True))
    out.append(text(280, 315, "hash space", 13, C["muted"], 600, "middle"))
    out.append(text(280, 333, "0 → max, then 0 again", 12, C["muted"], 400, "middle"))
    out.append(legend(560, 130, [
        (1, "read", "Make a ring of all hash values. After the largest value, the ring starts at 0 again."),
        (2, "read", "Put each database on the ring at hash(database name)."),
        (3, "read", "Put each event on the ring at hash(event ID)."),
        (4, "read", "Go clockwise from the event. The first database that you meet stores it."),
    ], width=40, divider_bottom=520))
    out.append(text(560, 470, "Each circle is a key. Its color is the database that owns it.", 13, C["muted"]))
    return page("Consistent hashing: the hash ring", "Each key belongs to the next database clockwise on the ring.",
                "\n".join(out), h=540)


def _two_rings(title, idea, left, right, cap_l, cap_r, h=560):
    out = []
    for (label, nodes, keys, arcs), cx, cap in ((left, 250, cap_l), (right, 750, cap_r)):
        out.append(text(cx, 118, label, 15, C["muted"], 800, "middle"))
        o, _ = _ring(cx, 305, 150, nodes, keys, arcs)
        out += o
        for i, line in enumerate(cap):
            out.append(text(cx, 500 + 20 * i, line, 14, C["ink"] if i == 0 else C["muted"], 600 if i == 0 else 400, "middle"))
    out.append(f'<line x1="500" y1="100" x2="500" y2="{h-30}" stroke="{C["line"]}" stroke-width="2"/>')
    return page(title, idea, "\n".join(out), h=h)


def ch_add_node():
    before = [("DB1", 30, "solid"), ("DB2", 150, "solid"), ("DB3", 260, "solid")]
    after = before[:1] + [("DB4", 90, "new")] + before[1:]
    keys_b = [(55, "DB2"), (75, "DB2"), (115, "DB2"), (190, "DB3"), (230, "DB3"), (300, "DB1"), (340, "DB1")]
    keys_a = [(55, "DB4"), (75, "DB4")] + keys_b[2:]
    return _two_rings("Add a database", "The new database takes keys from one neighbor only. All other keys stay.",
                      ("BEFORE: 3 DATABASES", before, keys_b, []),
                      ("AFTER: ADD DB4", after, keys_a, [(30, 90, DBC["DB4"])]),
                      ["DB2 owns all keys from DB1 to DB2."], ["DB4 takes only the keys between DB1 and DB4.",
                                                                "Approximately 1/N of the keys move."])


def ch_remove_node():
    before = [("DB1", 30, "solid"), ("DB2", 150, "solid"), ("DB3", 260, "solid")]
    after = [("DB1", 30, "solid"), ("DB2", 150, "removed"), ("DB3", 260, "solid")]
    keys_b = [(70, "DB2"), (110, "DB2"), (190, "DB3"), (230, "DB3"), (300, "DB1"), (340, "DB1")]
    keys_a = [(70, "DB3"), (110, "DB3")] + keys_b[2:]
    return _two_rings("Remove a database", "The keys of the removed database go to the next database clockwise.",
                      ("BEFORE: 3 DATABASES", before, keys_b, []),
                      ("AFTER: DB2 FAILS", after, keys_a, [(30, 150, DBC["DB3"])]),
                      ["Each database owns one arc of the ring."], ["Only the keys of DB2 move, all to DB3.",
                                                                    "Problem: DB3 now has 2 times more load."])


def ch_virtual_nodes():
    order = ["DB1", "DB2", "DB3", "DB2", "DB1", "DB3", "DB2", "DB1", "DB3"]
    degs = [i * 40 + 10 for i in range(9)]
    before = [(n, d, "solid") for n, d in zip(order, degs)]
    after = [(n, d, "removed" if n == "DB2" else "solid") for n, d in zip(order, degs)]
    keys_b = [((d - 20) % 360, n) for n, d in zip(order, degs)]
    owner_after = {}
    for i, (n, d) in enumerate(zip(order, degs)):
        if n == "DB2":
            j = (i + 1) % 9
            while order[j] == "DB2":
                j = (j + 1) % 9
            owner_after[d] = order[j]
    keys_a = [((d - 20) % 360, owner_after.get(d, n)) for n, d in zip(order, degs)]
    arcs = [((d - 40) % 360, d, DBC[owner_after[d]]) for n, d in zip(order, degs) if n == "DB2"]
    return _two_rings("Virtual nodes", "Put each database on the ring many times. Its keys then spread to many neighbors.",
                      ("3 DATABASES, 3 POSITIONS EACH", before, keys_b, []),
                      ("DB2 FAILS", after, keys_a, arcs),
                      ["The positions of DB1, DB2 and DB3 alternate."], ["The keys of DB2 go to DB3 and to DB1,",
                                                                         "so the extra load is shared."])


# ---------- database indexes ----------

def _cell(x, y, w, h, label, fill="#F8FAFC", stroke="#CBD5E1", tc=C["ink"], size=13, weight=700, rx=6, dash=False):
    d = ' stroke-dasharray="5 4"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{d}/>'
            + text(x + w / 2, y + h / 2 + size * 0.36, label, size, tc, weight, "middle"))


def _line(x1, y1, x2, y2, role="read", width=2.5, dash=False):
    d = ' stroke-dasharray="6 5"' if dash else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{C[role]}" stroke-width="{width}"{d} '
            f'stroke-linecap="round" marker-end="url(#arr-{role})"/>')


def _steps(x0, y0, steps, width=40):
    """steps: (number, color, text). Returns (svg, y after the last step)."""
    out, y = [], y0
    for n, color, s in steps:
        out.append(num_badge(x0 + 11, y - 5, n, color, r=11))
        svg, k = lines(x0 + 32, y, s, width)
        out.append(svg)
        y += 18 * k + 14
    return "\n".join(out), y


def idx_full_scan():
    out = []
    cw, ch, gx, gy = 52, 34, 10, 10
    target = 9
    def grid(x0, y0, read_all):
        g = []
        for i in range(20):
            r, c = divmod(i, 4)
            x, y = x0 + c * (cw + gx), y0 + r * (ch + gy)
            if i + 1 == target:
                g.append(_cell(x, y, cw, ch, f"p{i+1}", "#F0FDF4", C["good"], C["good"]))
            elif read_all:
                g.append(_cell(x, y, cw, ch, f"p{i+1}", "#EFF6FF", C["read"], C["read"]))
            else:
                g.append(_cell(x, y, cw, ch, f"p{i+1}", "white", "#E2E8F0", "#94A3B8", weight=400))
        return "\n".join(g)
    out.append(text(255, 112, "WITHOUT AN INDEX: FULL TABLE SCAN", 14, C["muted"], 800, "middle"))
    out.append(grid(136, 140, True))
    out.append(text(255, 420, "Read all 20 data pages from disk.", 15, C["ink"], 700, "middle"))
    out.append(text(255, 442, "The row is on page 9 only.", 14, C["muted"], 400, "middle"))
    out.append(f'<line x1="500" y1="100" x2="500" y2="460" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(745, 112, "WITH AN INDEX", 14, C["muted"], 800, "middle"))
    for i, lab in enumerate(("root page", "inner page", "leaf page")):
        y = 150 + i * 70
        out.append(_cell(545, y, 120, 40, lab, "#EFF6FF", C["read"], C["read"], 13))
        if i < 2:
            out.append(_line(605, y + 42, 605, y + 66))
            out.append(num_badge(626, y + 55, i + 1, C["read"], r=11))
    out.append(text(605, 135, "INDEX", 12, C["muted"], 700, "middle"))
    out.append(grid(720, 140, False))
    out.append(_line(667, 310, 716, 237))
    out.append(num_badge(690, 285, 3, C["read"], r=11))
    out.append(text(745, 420, "Read 3 index pages and 1 data page.", 15, C["ink"], 700, "middle"))
    out.append(text(745, 442, "The index says where the row is.", 14, C["muted"], 400, "middle"))
    out.append(text(500, 500, "Each page that the database reads from disk adds latency. An index reads a few pages, not all of them.",
                    14, C["muted"], 400, "middle"))
    return page("Why an index?", "Find a row without reading every page of the table.", "\n".join(out), h=530)


def idx_btree():
    out = []
    blue_fill = "#EFF6FF"
    out.append(text(40, 112, "ROOT PAGE", 12, C["muted"], 700))
    out.append(f'<rect x="200" y="120" width="220" height="46" rx="8" fill="{blue_fill}" stroke="{C["read"]}" stroke-width="2"/>')
    for x in (222, 310, 398):
        out.append(f'<circle cx="{x}" cy="143" r="4.5" fill="{C["muted"]}"/>')
    out.append(text(266, 149, "30", 15, C["ink"], 700, "middle"))
    out.append(text(354, 149, "60", 15, C["ink"], 700, "middle"))
    leaves = [(30, ("5", "12", "21")), (230, ("33", "42", "51")), (430, ("64", "77", "90"))]
    out.append(text(40, 268, "LEAF PAGES", 12, C["muted"], 700))
    for i, (x0, keys) in enumerate(leaves):
        hit = i == 1
        out.append(f'<rect x="{x0}" y="280" width="160" height="46" rx="8" fill="{blue_fill if hit else "#F8FAFC"}" '
                   f'stroke="{C["read"] if hit else "#CBD5E1"}" stroke-width="2"/>')
        for j, k in enumerate(keys):
            kx = x0 + 30 + j * 50
            if hit and k == "42":
                out.append(f'<rect x="{kx-19}" y="289" width="38" height="28" rx="6" fill="{C["read"]}"/>')
                out.append(text(kx, 308, k, 15, "white", 700, "middle"))
            else:
                out.append(text(kx, 308, k, 15, C["ink"], 600, "middle"))
    out.append(_line(222, 166, 118, 276, "reply", 2))
    out.append(_line(310, 166, 310, 276, "read", 3))
    out.append(_line(398, 166, 502, 276, "reply", 2))
    out.append(num_badge(310, 218, 1, C["read"]))
    out.append(_line(192, 303, 226, 303, "reply", 2, dash=True))
    out.append(_line(392, 303, 426, 303, "reply", 2, dash=True))
    out.append(text(30, 350, "The leaves are linked in key order.", 13, C["muted"]))
    out.append(text(40, 398, "TABLE: DATA PAGES", 12, C["muted"], 700))
    for i, lab in enumerate(("page 2", "page 5", "page 7", "page 8", "page 11")):
        x = 40 + i * 112
        hit = lab == "page 7"
        out.append(_cell(x, 410, 100, 44, lab, "#F0FDF4" if hit else "#F8FAFC", C["good"] if hit else "#CBD5E1",
                         C["good"] if hit else C["muted"], 13, 700 if hit else 400))
    out.append(_line(310, 326, 310, 406, "read", 3))
    out.append(num_badge(310, 368, 2, C["read"]))
    out.append(text(314, 474, "row 42", 13, C["good"], 700, "middle"))
    steps, y = _steps(660, 140, [
        (1, C["read"], "Read the root page. 42 is between 30 and 60, so follow the middle pointer."),
        (2, C["read"], "Read the leaf page. Find 42 in its sorted keys. Follow its pointer to the row on data page 7."),
        (3, C["good"], "Range query, for example BETWEEN 40 AND 70: find 40, then read the next leaves in order."),
    ], width=36)
    out.append(f'<line x1="635" y1="110" x2="635" y2="500" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(660, 112, "STEPS", 12, C["muted"], 700))
    out.append(steps)
    svg, _ = lines(660, y + 14, "A real page holds hundreds of keys. With 500 keys in each page, 3 levels hold 125 million keys.",
                   40, 14, C["muted"])
    out.append(svg)
    return page("B-tree index", "A shallow, sorted tree of pages. Each page holds many keys.", "\n".join(out), h=530)


def idx_hash():
    out = []
    keys = [("bo@x.com", 0, "page 4"), ("ana@x.com", 3, "page 9"), ("cy@x.com", 4, "page 2")]
    out.append(text(110, 118, "KEYS", 12, C["muted"], 700, "middle"))
    out.append(text(435, 118, "BUCKETS", 12, C["muted"], 700, "middle"))
    for i, (k, b, _) in enumerate(keys):
        y = 150 + i * 100
        out.append(_cell(35, y, 150, 40, k, "white", C["read"], C["ink"], 14))
        by = 130 + b * 50 + 19
        out.append(_line(189, y + 20, 336, by, "read", 2.5))
    out.append(text(262, 140, "hash(email)", 13, C["read"], 700, "middle", halo=True))
    owner = {b: (k, pg) for k, b, pg in keys}
    for b in range(6):
        y = 130 + b * 50
        if b in owner:
            k, pg = owner[b]
            out.append(_cell(340, y, 190, 38, f"{b}:  {k.split('@')[0]} → {pg}", "#EFF6FF", C["read"], C["ink"], 13))
        else:
            out.append(_cell(340, y, 190, 38, f"{b}:  empty", "white", "#E2E8F0", "#94A3B8", 13, 400))
    out.append(f'<line x1="580" y1="110" x2="580" y2="420" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(605, 140, "WHERE email = 'ana@x.com'", 14, C["good"], 800))
    svg, _ = lines(605, 164, "Hash the value, and read one bucket. This is O(1): faster than a B-tree.", 44, 14)
    out.append(svg)
    out.append(text(605, 260, "WHERE email > 'b'   or   ORDER BY email", 14, C["bad"], 800))
    svg, _ = lines(605, 284, "Not possible. The hash puts near values in random buckets, so the buckets have no order. "
                   "The database must read all the rows.", 44, 14)
    out.append(svg)
    out.append(text(500, 470, "Equality only. A B-tree does equality, ranges and sorting, so it is the usual default.",
                    14, C["muted"], 400, "middle"))
    return page("Hash index", "hash(key) gives the bucket. The bucket points to the row.", "\n".join(out), h=500)


def idx_2d():
    import random
    rnd = random.Random(7)
    x0, y0, size = 60, 110, 380
    lat = (270, 320)
    lng = (225, 275)
    pts = [(rnd.uniform(x0 + 8, x0 + size - 8), rnd.uniform(y0 + 8, y0 + size - 8)) for _ in range(80)]
    pts += [(238, 284), (262, 306), (250, 292)]
    teal, purple = "#0891B2", "#7C3AED"
    out = [f'<rect x="{x0}" y="{y0}" width="{size}" height="{size}" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.6"/>',
           f'<rect x="{x0}" y="{lat[0]}" width="{size}" height="{lat[1]-lat[0]}" fill="{teal}" fill-opacity="0.12"/>',
           f'<rect x="{lng[0]}" y="{y0}" width="{lng[1]-lng[0]}" height="{size}" fill="{purple}" fill-opacity="0.12"/>',
           f'<rect x="{lng[0]}" y="{lat[0]}" width="{lng[1]-lng[0]}" height="{lat[1]-lat[0]}" fill="none" '
           f'stroke="{C["good"]}" stroke-width="2.5"/>']
    n_lat = n_lng = n_both = 0
    for x, y in pts:
        a = lat[0] <= y <= lat[1]
        b = lng[0] <= x <= lng[1]
        n_lat += a; n_lng += b; n_both += a and b
        col = C["good"] if a and b else teal if a else purple if b else "#94A3B8"
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{col}"/>')
    out.append(text(x0 + 8, lat[0] - 6, "latitude band", 12, teal, 700, halo=True))
    out.append(text(lng[1] + 6, y0 + 20, "longitude band", 12, purple, 700, halo=True))
    out.append(text(x0 + size / 2, y0 + size + 26, "Search: points near the center of the map", 13, C["muted"], 400, "middle"))
    out.append(f'<line x1="485" y1="110" x2="485" y2="500" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(510, 112, "WITH TWO NORMAL INDEXES", 12, C["muted"], 700))
    steps, y = _steps(510, 140, [
        (1, teal, f"The index on latitude finds all points in the horizontal band: {n_lat} points."),
        (2, purple, f"The index on longitude finds all points in the vertical band: {n_lng} points."),
        (3, C["good"], f"The database merges the two lists. Only {n_both} points are in both."),
    ], width=50)
    out.append(steps)
    svg, k = lines(510, y + 10, "Each B-tree sorts one dimension only. Two points that are near on the map can be far apart in the index.",
                   54, 14, C["muted"])
    out.append(svg)
    svg, _ = lines(510, y + 10 + 18 * k + 14, "A geospatial index keeps near points together in 2D. It reads only the near cells.",
                   54, 14, C["ink"], 700)
    out.append(svg)
    return page("Why a normal index is slow for \"near me\"", "Location has 2 dimensions. A B-tree sorts by one value.",
                "\n".join(out), h=540)


def idx_inverted():
    out = []
    docs = [("doc 1", "red shoes for running"), ("doc 2", "blue running jacket"), ("doc 3", "red jacket")]
    out.append(text(40, 112, "DOCUMENTS", 12, C["muted"], 700))
    for i, (d, t) in enumerate(docs):
        y = 125 + i * 64
        out.append(f'<rect x="40" y="{y}" width="250" height="50" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.6"/>')
        out.append(text(54, y + 20, d, 12, C["muted"], 700))
        out.append(text(54, y + 39, t, 14, C["ink"], 600))
    out.append(_line(300, 200, 360, 200, "async", 3))
    out.append(text(330, 186, "split", 12, C["async"], 700, "middle"))
    out.append(text(330, 226, "into words", 12, C["async"], 700, "middle"))
    rows = [("blue", "2"), ("for", "1"), ("jacket", "2, 3"), ("red", "1, 3"), ("running", "1, 2"), ("shoes", "1")]
    out.append(text(380, 112, "INVERTED INDEX: WORD → DOCUMENTS", 12, C["muted"], 700))
    for i, (w, ids) in enumerate(rows):
        y = 125 + i * 40
        hit = w in ("red", "jacket")
        fill, st = ("#EFF6FF", C["read"]) if hit else ("white", "#CBD5E1")
        out.append(f'<rect x="380" y="{y}" width="260" height="34" rx="6" fill="{fill}" stroke="{st}" stroke-width="1.6"/>')
        out.append(text(396, y + 22, w, 14, C["ink"], 700))
        out.append(text(624, y + 22, ids, 14, C["read"] if hit else C["muted"], 700, "end"))
    out.append(f'<line x1="680" y1="110" x2="680" y2="380" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(705, 112, "SEARCH: \"red jacket\"", 12, C["muted"], 700))
    steps, _ = _steps(705, 145, [
        (1, C["read"], "red → docs 1, 3"),
        (2, C["read"], "jacket → docs 2, 3"),
        (3, C["good"], "Both words → doc 3"),
    ], width=26)
    out.append(steps)
    out.append(text(500, 430, "Like the index at the back of a book: each word points to the pages that contain it.",
                    14, C["ink"], 400, "middle"))
    out.append(text(500, 452, "It finds whole words fast. It does not find any part of a word.", 14, C["muted"], 400, "middle"))
    return page("Inverted index", "Map each word to the documents that contain it.", "\n".join(out), h=480)


def _trigrams(word):
    s = "__" + word + "_"
    return [s[i:i + 3] for i in range(len(s) - 2)]


def idx_trigram():
    out = []
    a, b = _trigrams("jonathan"), _trigrams("jonatan")
    shared = set(a) & set(b)
    out.append(text(40, 112, "1. SPLIT EACH WORD INTO TRIGRAMS (3 CHARACTERS)", 12, C["muted"], 700))
    for r, (word, tg) in enumerate((("jonathan", a), ("jonatan (typo)", b))):
        y = 128 + r * 52
        out.append(text(40, y + 25, word, 14, C["ink"], 700))
        for i, t in enumerate(tg):
            hit = t in shared
            out.append(_cell(170 + i * 64, y, 56, 36, t, "#F0FDF4" if hit else "white", C["good"] if hit else "#CBD5E1",
                             C["good"] if hit else C["muted"], 14))
    out.append(text(770, 150, f"{len(shared)} shared trigrams:", 14, C["good"], 700))
    out.append(text(770, 170, "the words are similar.", 14, C["good"], 700))
    out.append(text(770, 200, "_ = a space. Each word gets", 13, C["muted"]))
    out.append(text(770, 218, "2 spaces before and 1 after.", 13, C["muted"]))
    out.append(f'<line x1="40" y1="250" x2="960" y2="250" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(40, 280, "2. SEARCH ANY PART OF A WORD:  name ILIKE '%nath%'", 12, C["muted"], 700))
    out.append(text(40, 312, "TABLE", 12, C["muted"], 700))
    names = [("1", "Jonathan"), ("2", "Joan"), ("3", "Nathalie"), ("4", "Jon")]
    for i, (rid, n) in enumerate(names):
        y = 322 + i * 40
        hit = rid in ("1", "3")
        out.append(f'<rect x="40" y="{y}" width="200" height="34" rx="6" fill="{"#F0FDF4" if hit else "white"}" '
                   f'stroke="{C["good"] if hit else "#CBD5E1"}" stroke-width="1.6"/>')
        out.append(text(56, y + 22, rid, 13, C["muted"], 700))
        out.append(text(84, y + 22, n, 14, C["ink"], 600))
    out.append(text(300, 312, "TRIGRAM INDEX (PART)", 12, C["muted"], 700))
    idx = [("nat", "1, 3"), ("ath", "1, 3"), ("jon", "1, 4"), ("joa", "2")]
    for i, (t, ids) in enumerate(idx):
        y = 322 + i * 40
        hit = t in ("nat", "ath")
        out.append(f'<rect x="300" y="{y}" width="220" height="34" rx="6" fill="{"#EFF6FF" if hit else "white"}" '
                   f'stroke="{C["read"] if hit else "#CBD5E1"}" stroke-width="1.6"/>')
        out.append(text(316, y + 22, t, 14, C["ink"], 700))
        out.append(text(504, y + 22, "rows " + ids, 14, C["read"] if hit else C["muted"], 700, "end"))
    steps, _ = _steps(580, 330, [
        (1, C["read"], "Split the search text: 'nath' → nat, ath."),
        (2, C["read"], "Look up each trigram in the index. Rows with both: 1, 3."),
        (3, C["good"], "Check only rows 1 and 3: Jonathan and Nathalie match."),
    ], width=44)
    out.append(steps)
    return page("Trigram index", "Split the text into pieces of 3 characters. Index each piece.", "\n".join(out), h=520)



def idx_geohash_btree():
    out = []
    out.append(text(40, 112, "1. EACH CHARACTER MAKES THE CELL SMALLER", 12, C["muted"], 700))
    sq = [(40, 130, 300, "9", "#F8FAFC"), (110, 175, 190, "9q", "#EFF6FF"), (170, 220, 100, "9q3", "#DBEAFE")]
    for x, y, w, lab, fill in sq:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{w}" rx="6" fill="{fill}" stroke="{C["read"]}" stroke-width="1.8"/>')
        out.append(text(x + 10, y + 22, f"cell {lab}", 13, C["read"], 700))
    out.append(f'<circle cx="215" cy="285" r="5" fill="{C["good"]}"/><circle cx="240" cy="270" r="5" fill="{C["good"]}"/>'
               f'<circle cx="198" cy="262" r="5" fill="{C["good"]}"/>')
    svg, _ = lines(40, 460, "Each extra character divides the cell into 32 smaller cells.", 46, 13, C["muted"])
    out.append(svg)
    out.append(f'<line x1="370" y1="100" x2="370" y2="490" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(395, 112, "2. B-TREE INDEX ON THE GEOHASH COLUMN (SORTED)", 12, C["muted"], 700))
    rows = [("9q2x", "cafe"), ("9q3a", "bakery"), ("9q3f", "park"), ("9q3k", "school"), ("9q3z", "gym"),
            ("9q6b", "shop"), ("9q8m", "hotel"), ("9qc4", "museum")]
    for i, (g, place) in enumerate(rows):
        y = 128 + i * 40
        hit = g.startswith("9q3")
        out.append(f'<rect x="395" y="{y}" width="230" height="34" rx="6" fill="{"#F0FDF4" if hit else "white"}" '
                   f'stroke="{C["good"] if hit else "#CBD5E1"}" stroke-width="1.6"/>')
        out.append(text(411, y + 22, g, 14, C["ink"], 700))
        out.append(text(609, y + 22, place, 14, C["good"] if hit else C["muted"], 600, "end"))
    out.append(f'<path d="M640,168 h14 v154 h-14" fill="none" stroke="{C["good"]}" stroke-width="2.5"/>')
    out.append(text(664, 250, "one range", 13, C["good"], 700))
    steps, _ = _steps(740, 150, [
        (1, C["read"], "Store the geohash of each place in a column with a usual B-tree index."),
        (2, C["read"], "Search the cell 9q3: geohash LIKE '9q3%'."),
        (3, C["good"], "The rows with the same prefix are next to each other. The B-tree reads one range."),
    ], width=26)
    out.append(steps)
    return page("Geohash in a B-tree", "Near places share a prefix, so a prefix search is a range query.", "\n".join(out), h=510)


QT_PTS = [(0.1, 0.1), (0.35, 0.15), (0.2, 0.3), (0.15, 0.4), (0.4, 0.4), (0.3, 0.35), (0.7, 0.2), (0.2, 0.8), (0.75, 0.7)]


def idx_quadtree_split():
    out = []
    size = 210
    stages = [(55, "1 cell: 9 points", "9 > k: divide it", 0), (395, "4 cells", "NW has 6 > k: divide it", 1),
              (735, "7 cells", "each cell has 4 or fewer", 2)]
    for x0, head, sub, level in stages:
        y0 = 140
        out.append(text(x0 + size / 2, 118, head, 14, C["ink"], 800, "middle"))
        if level >= 1:
            out.append(f'<rect x="{x0}" y="{y0}" width="{size/2}" height="{size/2}" fill="#DBEAFE" '
                       f'fill-opacity="{0.9 if level == 1 else 0.4}"/>')
        out.append(f'<rect x="{x0}" y="{y0}" width="{size}" height="{size}" rx="4" fill="none" stroke="#475569" stroke-width="2"/>')
        if level >= 1:
            out.append(f'<path d="M{x0+size/2},{y0} V{y0+size} M{x0},{y0+size/2} H{x0+size}" stroke="#475569" stroke-width="2"/>')
        if level >= 2:
            out.append(f'<path d="M{x0+size/4},{y0} V{y0+size/2} M{x0},{y0+size/4} H{x0+size/2}" stroke="#475569" stroke-width="1.5"/>')
        for px, py in QT_PTS:
            out.append(f'<circle cx="{x0+px*size:.1f}" cy="{y0+py*size:.1f}" r="5" fill="#059669"/>')
        out.append(text(x0 + size / 2, y0 + size + 26, sub, 13, C["read"] if level < 2 else C["good"], 700, "middle"))
    for xa in (280, 620):
        out.append(_line(xa, 245, xa + 95, 245, "read", 3))
    out.append(f'<line x1="40" y1="410" x2="960" y2="410" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(40, 438, "THE SAME DATA AS A TREE (k = 4)", 12, C["muted"], 700))
    def box(cx, y, lab, hot=False):
        return _cell(cx - 45, y, 90, 30, lab, "#DBEAFE" if hot else "white", C["read"] if hot else "#94A3B8", C["ink"], 12)
    out.append(box(500, 450, "map: 9", True))
    kids = [(320, "NW: 6", True), (440, "NE: 1", False), (560, "SW: 1", False), (680, "SE: 1", False)]
    for cx, lab, hot in kids:
        out.append(f'<line x1="500" y1="480" x2="{cx}" y2="500" stroke="#94A3B8" stroke-width="1.5"/>')
        out.append(box(cx, 500, lab, hot))
    for i, lab in enumerate(("1", "1", "2", "2")):
        cx = 245 + i * 50
        out.append(f'<line x1="320" y1="530" x2="{cx}" y2="545" stroke="#94A3B8" stroke-width="1.5"/>')
        out.append(_cell(cx - 20, 545, 40, 26, lab, "white", "#94A3B8", C["ink"], 12))
    out.append(text(740, 470, "Each node has 4 children.", 13, C["muted"]))
    out.append(text(740, 490, "A leaf is a cell with k or fewer points.", 13, C["muted"]))
    return page("Quadtree: divide a cell when it has more than k points", "Here k = 4. Dense areas get small cells.",
                "\n".join(out), h=600)


def idx_composite():
    out = []
    rows = [(3, "Jan 02"), (3, "Mar 09"), (7, "Jan 05"), (7, "Feb 01"), (7, "Apr 03"), (9, "Jan 01"), (9, "Feb 20"),
            (12, "Mar 03")]
    months = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4}
    def after_feb15(d):
        m, day = d.split()
        return (months[m], int(day)) > (2, 15)
    panels = [(60, "WHERE user_id = 7", lambda u, d: u == 7, C["good"], "#F0FDF4",
               "The rows are next to each other: read one range."),
              (540, "WHERE created_at > 'Feb 15'", lambda u, d: after_feb15(d), C["bad"], "#FEF2F2",
               "The rows are spread out: the index cannot find them in one range.")]
    for x0, q, match, col, fill, note in panels:
        out.append(text(x0, 115, q, 15, col, 800))
        out.append(text(x0, 150, "user_id", 12, C["muted"], 700))
        out.append(text(x0 + 120, 150, "created_at", 12, C["muted"], 700))
        for i, (u, d) in enumerate(rows):
            y = 160 + i * 36
            hit = match(u, d)
            out.append(f'<rect x="{x0}" y="{y}" width="260" height="30" rx="6" fill="{fill if hit else "white"}" '
                       f'stroke="{col if hit else "#CBD5E1"}" stroke-width="1.6"/>')
            out.append(text(x0 + 16, y + 20, str(u), 14, C["ink"], 700))
            out.append(text(x0 + 120, y + 20, d, 14, C["ink"] if hit else C["muted"], 600))
        svg, _ = lines(x0, 470, note, 50, 14, col, 700)
        out.append(svg)
    out.append(f'<line x1="480" y1="100" x2="480" y2="500" stroke="{C["line"]}" stroke-width="2"/>')
    return page("Composite index on (user_id, created_at)",
                "The index sorts by user_id first, and by created_at only inside each user_id.", "\n".join(out), h=520)



def idx_write_cost():
    out = []
    out.append(text(40, 112, "1. INSERT ONE ROW", 12, C["muted"], 700))
    out.append(_cell(40, 230, 150, 50, "INSERT user", "#FFF7ED", C["write"], C["ink"], 14))
    targets = ["table: the row", "index: email", "index: name", "index: created_at"]
    for i, t in enumerate(targets):
        y = 130 + i * 72
        out.append(_cell(270, y, 180, 46, t, "#FFF7ED", C["write"], C["ink"], 13))
        out.append(_line(194, 255, 266, y + 23, "write", 2.5))
    svg, _ = lines(40, 450, "1 row = 4 writes: the table, and 1 entry in each of the 3 indexes. "
                   "A delete also removes the entry from each index.", 52, 14)
    out.append(svg)
    out.append(f'<line x1="490" y1="100" x2="490" y2="500" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(515, 112, "2. UPDATE AN INDEXED COLUMN", 12, C["muted"], 700))
    out.append(text(515, 140, "UPDATE users SET email = 'zoe@x.com' WHERE id = 7", 13, C["ink"], 700))
    out.append(text(515, 172, "INDEX ON EMAIL: 2 LEAF PAGES", 12, C["muted"], 700))
    leaves = [(515, ("ana", "bo", "cy")), (745, ("max", "tom", "zoe"))]
    for x0, keys in leaves:
        out.append(f'<rect x="{x0}" y="184" width="200" height="46" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>')
        for j, k in enumerate(keys):
            kx = x0 + 38 + j * 62
            if k == "bo":
                out.append(text(kx, 213, k, 15, C["delete"], 700, "middle"))
                out.append(f'<line x1="{kx-18}" y1="208" x2="{kx+18}" y2="208" stroke="{C["delete"]}" stroke-width="2.5"/>')
            elif k == "zoe":
                out.append(f'<rect x="{kx-24}" y="192" width="48" height="30" rx="6" fill="{C["write"]}"/>')
                out.append(text(kx, 212, k, 15, "white", 700, "middle"))
            else:
                out.append(text(kx, 213, k, 15, C["ink"], 600, "middle"))
    out.append(num_badge(577, 252, 1, C["delete"], r=11))
    out.append(num_badge(907, 252, 2, C["write"], r=11))
    steps, y = _steps(515, 300, [
        (1, C["delete"], "Delete the old entry 'bo' from its leaf page."),
        (2, C["write"], "Insert the new entry 'zoe' at its sorted place. This is often a different page."),
        (3, C["write"], "If that page is full, the database splits it into 2 pages: more writes."),
    ], width=50)
    out.append(steps)
    out.append(text(500, 520, "Each index makes reads faster and writes slower. It also uses disk and memory.",
                    14, C["muted"], 400, "middle"))
    return page("The cost of an index: slower writes", "Each insert, update and delete must also change each index.",
                "\n".join(out), h=550)



# ---------- HTTP ----------

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def _mono(x, y, s, color=C["ink"], weight=400, size=14):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'font-family="{MONO}">{s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</text>')


def _message_card(x, y, w, title, color, rows):
    """A raw HTTP message. rows: (part label, text, part color). Empty text = blank line."""
    h = 46 + 24 * len(rows)
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="white" stroke="{color}" stroke-width="2.5" '
           f'filter="url(#shadow)"/>',
           text(x + 16, y + 26, title, 13, color, 800)]
    yy = y + 54
    last = None
    for label, s, pc in rows:
        if s:
            out.append(_mono(x + 16, yy, s, C["ink"], 700 if label in ("METHOD + PATH", "STATUS") else 400, 13))
        if label and label != last:
            out.append(f'<rect x="{x+w+12}" y="{yy-15}" width="6" height="20" rx="3" fill="{pc}"/>')
            out.append(text(x + w + 26, yy, label, 12, pc, 800))
        last = label or last
        yy += 24
    return "\n".join(out), h


def http_request_response():
    out = []
    req, h1 = _message_card(40, 110, 400, "REQUEST: CLIENT TO SERVER", C["read"], [
        ("METHOD + PATH", "POST /orders HTTP/1.1", C["read"]),
        ("HEADERS", "Host: api.example.com", C["async"]),
        ("", "Content-Type: application/json", C["async"]),
        ("", "Authorization: Bearer eyJhbG...", C["async"]),
        ("", "Idempotency-Key: 7f3c2a", C["async"]),
        ("", "", None),
        ("BODY", '{"item_id": 42, "qty": 1}', C["write"]),
    ])
    out.append(req)
    res, h2 = _message_card(40, 160 + h1, 400, "RESPONSE: SERVER TO CLIENT", C["reply"], [
        ("STATUS", "HTTP/1.1 201 Created", C["good"]),
        ("HEADERS", "Content-Type: application/json", C["async"]),
        ("", "", None),
        ("BODY", '{"order_id": 981}', C["write"]),
    ])
    out.append(res)
    # client and server on the right
    cs, cb = node(740, 190, "user", "Client", "browser, app, service", w=170)
    ss, sb = node(740, 470, "app", "Server", "API", w=170)
    out.append(cs)
    out.append(ss)
    out.append(f'<line x1="715" y1="240" x2="715" y2="418" stroke="{C["read"]}" stroke-width="3" marker-end="url(#arr-read)"/>')
    out.append(text(700, 320, "1 request", 13, C["read"], 700, "end"))
    out.append(f'<line x1="765" y1="418" x2="765" y2="240" stroke="{C["reply"]}" stroke-width="3" stroke-dasharray="7 6" '
               f'marker-end="url(#arr-reply)"/>')
    out.append(text(780, 320, "1 response", 13, C["muted"], 700))
    out.append(text(740, 560, "The client always starts.", 14, C["ink"], 700, "middle"))
    out.append(text(740, 580, "The server only answers.", 14, C["muted"], 400, "middle"))
    end = 160 + h1 + h2 + 30
    return page("An HTTP request and its response", "Each request has a method, a path, headers and a body. "
                "Each response has a status code.", "\n".join(out), h=max(end, 610))













def _mini(x, title, color, items, foot):
    """One mini timeline column. items: (kind, y0, y1, label) with kind req/resp/hold/push/two."""
    out = [text(x + 80, 112, title, 14, color, 800, "middle")]
    cx, sx = x + 20, x + 140
    out.append(text(cx, 140, "Client", 12, C["muted"], 700, "middle"))
    out.append(text(sx, 140, "Server", 12, C["muted"], 700, "middle"))
    for xx in (cx, sx):
        out.append(f'<line x1="{xx}" y1="150" x2="{xx}" y2="450" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="4 6"/>')
    for kind, y0, y1, lab in items:
        if kind == "req":
            out.append(f'<line x1="{cx+4}" y1="{y0}" x2="{sx-8}" y2="{y1}" stroke="{C["read"]}" stroke-width="2.5" '
                       f'marker-end="url(#arr-read)"/>')
        elif kind in ("resp", "news"):
            role = "good" if kind == "news" else "reply"
            out.append(f'<line x1="{sx-4}" y1="{y0}" x2="{cx+8}" y2="{y1}" stroke="{C[role]}" stroke-width="2.5" '
                       f'stroke-dasharray="6 5" marker-end="url(#arr-{role})"/>')
        elif kind == "hold":
            out.append(f'<rect x="{sx-6}" y="{y0}" width="12" height="{y1-y0}" rx="5" fill="{C["read"]}" opacity="0.25"/>')
        elif kind == "two":
            out.append(f'<line x1="{cx+4}" y1="{y0}" x2="{sx-8}" y2="{y0+8}" stroke="{C["async"]}" stroke-width="2.5" '
                       f'marker-end="url(#arr-async)"/>')
            out.append(f'<line x1="{sx-4}" y1="{y1}" x2="{cx+8}" y2="{y1+8}" stroke="{C["async"]}" stroke-width="2.5" '
                       f'marker-end="url(#arr-async)"/>')
        elif kind == "band":
            out.append(f'<rect x="{x+4}" y="{y0}" width="152" height="{y1-y0}" rx="8" fill="{color}" opacity="0.08" '
                       f'stroke="{color}" stroke-width="1.2"/>')
        if lab:
            out.append(text(x + 80, (y0 + y1) / 2 - 6, lab, 11, C["muted"], 600, "middle", halo=True))
    for i, s in enumerate(foot):
        out.append(text(x + 80, 478 + 18 * i, s, 12, C["ink"] if i == 0 else C["muted"], 700 if i == 0 else 400, "middle"))
    return "\n".join(out)


def http_realtime_overview():
    out = []
    out.append(_mini(20, "Request", C["read"], [("req", 170, 180, ""), ("resp", 210, 220, "")],
                     ["Ask one time", "one answer"]))
    out.append(_mini(210, "Polling", C["read"], [
        ("req", 170, 176, ""), ("resp", 186, 192, "no"), ("req", 240, 246, ""), ("resp", 256, 262, "no"),
        ("req", 310, 316, ""), ("news", 326, 332, "news"), ("req", 380, 386, ""), ("resp", 396, 402, "no")],
        ["Ask every N seconds", "most answers: no news"]))
    out.append(_mini(400, "Long polling", C["read"], [
        ("req", 170, 176, ""), ("hold", 176, 270, ""), ("news", 270, 276, "waits"), ("req", 284, 290, ""),
        ("hold", 290, 380, ""), ("news", 380, 386, "waits"), ("req", 394, 400, "")],
        ["Server waits for news", "then the client asks again"]))
    out.append(_mini(590, "SSE", C["good"], [
        ("req", 170, 176, ""), ("band", 186, 440, ""), ("news", 210, 216, ""), ("news", 270, 276, ""),
        ("news", 320, 326, ""), ("news", 390, 396, "")],
        ["One open response", "server to client only"]))
    out.append(_mini(780, "WebSocket", C["async"], [
        ("req", 170, 176, "upgrade"), ("band", 192, 440, ""), ("two", 210, 240, ""), ("two", 290, 320, ""),
        ("two", 370, 400, "")],
        ["One two-way connection", "both sides send any time"]))
    return page("From one request to real-time", "Plain HTTP: the client asks. The other methods let the server "
                "send news when it occurs.", "\n".join(out), h=530)


# ---------- HTTPS ----------





def tls_where():
    out = []
    rows = [("Termination", ("good", "HTTPS"), ("write", "HTTP (plain)"), "decrypts, routes", "no TLS work"),
            ("Re-encryption", ("good", "HTTPS"), ("good", "HTTPS (new TLS)"), "decrypts, routes, encrypts", "decrypts again"),
            ("Passthrough", ("good", "HTTPS"), ("good", "same HTTPS bytes"), "cannot read it (L4)", "decrypts")]
    for i, (name, front, back, lb_note, s_note) in enumerate(rows):
        y = 150 + i * 120
        c = Canvas()
        c.add("u", 250, y, "user", "Client", w=120, h=84)
        c.add("lb", 530, y, "plain", "Load balancer", lb_note, w=200, h=62)
        c.add("s", 840, y, "plain", "Server", s_note, w=160, h=62)
        c.arrow("u", "lb", front[0], label=front[1])
        c.arrow("lb", "s", back[0], label=back[1])
        out.append(text(40, y + 5, name, 16, C["ink"], 800))
        out.append(c.svg())
        if i:
            out.append(f'<line x1="40" y1="{y-60}" x2="960" y2="{y-60}" stroke="{C["line"]}" stroke-width="2"/>')
    return page("Where TLS ends", "Which component decrypts the traffic? Green: encrypted. Orange: plain HTTP.",
                "\n".join(out), h=450)



# ---------- REST ----------

def rest_resources():
    out = []
    out.append(text(40, 112, "RESOURCES (NOUNS IN THE PATH)", 12, C["muted"], 700))
    tree = [(0, "/users", "all users"), (1, "/users/42", "one user"), (2, "/users/42/orders", "the orders of user 42"),
            (0, "/orders", "all orders"), (1, "/orders/981", "one order")]
    y = 150
    for depth, path, sub in tree:
        x = 50 + depth * 34
        if depth:
            out.append(f'<path d="M{x-20},{y-30} L{x-20},{y} L{x-4},{y}" fill="none" stroke="#CBD5E1" stroke-width="2"/>')
        out.append(_mono(x, y + 5, path, C["ink"], 700, 14))
        out.append(text(x + 9 * len(path) + 14, y + 5, sub, 12, C["muted"]))
        y += 46
    out.append(f'<line x1="400" y1="100" x2="400" y2="420" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(440, 112, "ACTIONS (THE METHOD IS THE VERB)", 12, C["muted"], 700))
    rows = [("GET", "/users/42/orders", "list the orders of user 42", "read"),
            ("POST", "/orders", "make an order: the server gives the ID", "write"),
            ("GET", "/orders/981", "read order 981", "read"),
            ("PUT", "/orders/981", "replace order 981", "write"),
            ("PATCH", "/orders/981", "change some fields of order 981", "write"),
            ("DELETE", "/orders/981", "remove order 981", "delete")]
    y = 150
    for m, path, what, role in rows:
        out.append(f'<rect x="440" y="{y-14}" width="70" height="26" rx="6" fill="{C[role]}"/>')
        out.append(text(475, y + 4, m, 12, "white", 800, "middle"))
        out.append(_mono(524, y + 5, path, C["ink"], 700, 14))
        out.append(text(700, y + 5, what, 13, C["muted"]))
        y += 46
    out.append(text(500, 440, "Not REST: POST /getOrder, POST /deleteOrder?id=981. The verb is in the path, not in the method.",
                    14, C["bad"], 700, "middle"))
    return page("REST: resources and methods", "The path names a thing. The HTTP method tells what to do with it.",
                "\n".join(out), h=475)


# ---------- RPC ----------

def rpc_stub():
    c = Canvas()
    c.add("cc", 110, 250, "app", "Client code", "getUser(42)", w=150)
    c.add("cs", 340, 250, "service", "Client stub", "serialize", w=150)
    c.add("ss", 640, 250, "service", "Server stub", "deserialize", w=150)
    c.add("sf", 880, 250, "app", "Function", "getUser(id)", w=150)
    c.arrow("cc", "cs", "read", num=1, curve=-30, label="call")
    c.arrow("cs", "ss", "read", num=2, curve=-30, label="bytes on the network")
    c.arrow("ss", "sf", "read", num=3, curve=-30, label="call")
    c.arrow("sf", "ss", "reply", num=4, curve=-30, dash=True, label="return User")
    c.arrow("ss", "cs", "reply", num=5, curve=-30, dash=True, label="bytes back")
    c.arrow("cs", "cc", "reply", num=6, curve=-30, dash=True, label="return User")
    out = [c.svg()]
    out.append(f'<rect x="30" y="110" width="400" height="290" rx="16" fill="none" stroke="#94A3B8" stroke-width="2" stroke-dasharray="7 5"/>')
    out.append(text(50, 132, "CLIENT PROCESS", 12, C["muted"], 800))
    out.append(f'<rect x="555" y="110" width="415" height="290" rx="16" fill="none" stroke="#94A3B8" stroke-width="2" stroke-dasharray="7 5"/>')
    out.append(text(575, 132, "SERVER PROCESS", 12, C["muted"], 800))
    out.append(text(500, 440, "The code generator makes both stubs from one interface file. The caller writes only getUser(42).",
                    14, C["ink"], 600, "middle"))
    return page("How an RPC call works", "The call looks local. The stubs turn it into network messages and back.",
                "\n".join(out), h=475)


def rest_vs_rpc():
    out = []
    out.append(text(40, 112, "THE SAME ACTION: CANCEL ORDER 981", 13, C["muted"], 800))
    card, h = _message_card(40, 130, 380, "REST: A RESOURCE AND A METHOD", C["read"], [
        ("", "POST /orders/981/cancellation", None),
        ("", "Content-Type: application/json", None),
        ("", "", None),
        ("", '{"reason": "late"}', None),
    ])
    out.append(card)
    card2, _ = _message_card(540, 130, 400, "RPC: A FUNCTION OF A SERVICE", C["async"], [
        ("", "OrderService.CancelOrder(", None),
        ("", "\u00a0\u00a0order_id: 981,", None),
        ("", '\u00a0\u00a0reason: "late"', None),
        ("", ")", None),
    ])
    out.append(card2)
    y = 130 + h + 40
    for x, items in ((40, ["The client thinks in resources and HTTP methods.",
                           "Any HTTP tool can read, cache and retry it.",
                           "Good for public APIs."]),
                     (540, ["The client thinks in functions with typed arguments.",
                            "A code generator makes the client.",
                            "Good for calls between internal services."])):
        for i, s in enumerate(items):
            out.append(text(x, y + 22 * i, "• " + s, 14, C["ink"]))
    return page("REST and RPC", "REST names things and uses HTTP methods. RPC names actions and calls them like functions.",
                "\n".join(out), h=y + 90)



def rest_pagination():
    out = []
    for x0, title, req, color in ((40, "OFFSET PAGINATION", "GET /orders?offset=40&limit=20", C["write"]),
                                  (520, "CURSOR PAGINATION", "GET /orders?after=981&limit=20", C["read"])):
        out.append(text(x0, 112, title, 13, C["muted"], 800))
        out.append(_mono(x0, 142, req, C["ink"], 700, 14))
    # offset: the database reads and drops 40 rows, then returns 20
    for i in range(12):
        y = 165 + i * 22
        skip = i < 8
        out.append(_cell(60, y, 160, 18, f"row {i*5+1}-{i*5+5}" if skip else f"row {i*5+1}-{i*5+5}",
                         "#F1F5F9" if skip else "#FFF7ED", "#CBD5E1" if skip else C["write"],
                         "#94A3B8" if skip else C["write"], 11, 600, 4))
    out.append(f'<path d="M232,167 L242,167 L242,339 L232,339" fill="none" stroke="{C["muted"]}" stroke-width="2"/>')
    out.append(text(252, 250, "read, then dropped", 13, C["muted"], 700))
    out.append(text(252, 268, "(40 rows)", 13, C["muted"]))
    out.append(f'<path d="M232,343 L242,343 L242,427 L232,427" fill="none" stroke="{C["write"]}" stroke-width="2"/>')
    out.append(text(252, 390, "returned (20 rows)", 13, C["write"], 700))
    out.append(text(40, 462, "Page 1000 reads 20,000 rows to return 20.", 14, C["ink"], 600))
    out.append(text(40, 482, "A new row moves all rows: the next page repeats one.", 14, C["bad"], 600))
    out.append(f'<line x1="500" y1="100" x2="500" y2="490" stroke="{C["line"]}" stroke-width="2"/>')
    # cursor: index jumps to id 981
    out.append(_cell(560, 180, 150, 40, "index on id", "#EFF6FF", C["read"], C["read"], 13))
    out.append(_line(635, 222, 635, 262))
    out.append(text(648, 248, "jump to id > 981", 13, C["read"], 700))
    for i in range(4):
        y = 268 + i * 22
        out.append(_cell(560, y, 150, 18, f"id {982+i*5}-{986+i*5}", "#EFF6FF", C["read"], C["read"], 11, 600, 4))
    out.append(f'<path d="M722,270 L732,270 L732,352 L722,352" fill="none" stroke="{C["read"]}" stroke-width="2"/>')
    out.append(text(742, 316, "returned (20 rows)", 13, C["read"], 700))
    out.append(text(560, 400, 'Response: { "items": [...], "next": "after=1001" }', 13, C["muted"], 600))
    out.append(text(520, 462, "Each page costs the same: no rows to skip.", 14, C["ink"], 600))
    out.append(text(520, 482, "New rows do not move the cursor.", 14, C["good"], 600))
    return page("Pagination: offset or cursor", "Offset counts rows to skip. A cursor remembers the last item "
                "and starts after it.", "\n".join(out), h=510)


def order_structures():
    out = []
    cols = ((40, "QUEUE: FIRST IN, FIRST OUT", C["async"], "#F5F3FF"),
            (360, "STACK: LAST IN, FIRST OUT", C["write"], "#FFF7ED"),
            (680, "MIN-HEAP: SMALLEST FIRST", C["read"], "#EFF6FF"))
    for x, title, color, _ in cols:
        out.append(text(x, 112, title, 13, color, 800))
    for x in (335, 655):
        out.append(f'<line x1="{x}" y1="100" x2="{x}" y2="420" stroke="{C["line"]}" stroke-width="2"/>')
    # queue: 1 arrived first and leaves first
    color, fill = cols[0][2], cols[0][3]
    for i, n in enumerate((3, 2, 1)):
        out.append(_cell(100 + i * 46, 210, 42, 42, str(n), fill, color, color, 16))
    out.append(_line(50, 231, 94, 231, "async"))
    out.append(_line(240, 231, 290, 231, "good"))
    out.append(text(70, 196, "in", 13, C["muted"], 700, "middle"))
    out.append(text(266, 196, "out: 1", 13, C["good"], 700, "middle"))
    # stack: 3 arrived last and leaves first
    color, fill = cols[1][2], cols[1][3]
    for i, n in enumerate((3, 2, 1)):
        out.append(_cell(450, 194 + i * 46, 90, 42, str(n), fill, color, color, 16))
    out.append(_line(400, 150, 468, 188, "write"))
    out.append(_line(522, 188, 590, 150, "good"))
    out.append(text(392, 142, "in", 13, C["muted"], 700, "middle"))
    out.append(text(596, 142, "out: 3", 13, C["good"], 700, "middle"))
    # min-heap: the smallest count is at the top
    color, fill = cols[2][2], cols[2][3]
    for x2 in (765, 875):
        out.append(f'<line x1="820" y1="215" x2="{x2}" y2="280" stroke="{color}" stroke-width="2"/>')
    for x, y, n in ((820, 210, 40), (765, 285, 75), (875, 285, 90)):
        out.append(_cell(x - 27, y - 21, 54, 42, str(n), fill, color, color, 16))
    out.append(_line(852, 210, 905, 210, "good"))
    out.append(text(912, 215, "out: 40", 13, C["good"], 700))
    for x, a, b in ((40, "1 came first, so 1 leaves first.", "Example: notifications in order"),
                    (360, "3 came last, so 3 leaves first.", 'Example: "undo" in an editor'),
                    (680, "40 is the smallest count.", "Example: keep the top trending topics")):
        out.append(text(x, 372, a, 14, C["ink"], 600))
        out.append(text(x, 394, b, 13, C["muted"]))
    return page("Queue, stack and min-heap", "Which item must come out first? The answer selects the data structure.",
                "\n".join(out), h=430)


def _flow(x1, y1, x2, y2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{C["muted"]}" stroke-width="3" '
            f'stroke-linecap="round" marker-end="url(#arr-muted)"/>')


def learning_path():
    """The 9 stages of the README. Large text, because GitHub shows the picture smaller."""
    groups = {"m": ("#4F46E5", "#EEF2FF"), "t": ("#0891B2", "#ECFEFF"), "o": ("#64748B", "#F8FAFC"),
              "g": (C["good"], "#F0FDF4")}
    stages = (("Method", "Where do I start?", "m"), ("Simple design", "Make it work", "m"),
              ("Fast feed", "01 Scale reads", "t"), ("Many writes", "Fan-out, 02", "t"),
              ("Background work", "05 Long tasks", "t"), ("Video", "04 Blobs, 07 Steps", "t"),
              ("Live updates", "06 Real-time", "t"), ("Other problems", "03 Contention, 08 Near me", "o"),
              ("Test yourself", "Design YouTube", "g"))
    out = []
    for i, (name, sub, grp) in enumerate(stages):
        x, y = 40 + (i % 3) * 320, 112 + (i // 3) * 138
        stroke, fill = groups[grp]
        out.append(f'<rect x="{x}" y="{y}" width="280" height="96" rx="16" fill="{fill}" stroke="{stroke}" '
                   f'stroke-width="2.5"/>')
        out.append(f'<circle cx="{x+36}" cy="{y+48}" r="20" fill="{stroke}"/>')
        out.append(text(x + 36, y + 55, str(i + 1), 20, "white", 800, "middle"))
        out.append(text(x + 68, y + 43, name, 22, C["ink"], 800))
        out.append(text(x + 68, y + 69, sub, 16, C["muted"], 500))
        if i % 3 < 2:
            out.append(_flow(x + 285, y + 48, x + 313, y + 48))
        elif i < 8:
            ym = y + 117
            out.append(f'<path d="M{x+140},{y+101} L{x+140},{ym} L180,{ym} L180,{y+132}" fill="none" '
                       f'stroke="{C["muted"]}" stroke-width="3" stroke-linejoin="round" marker-end="url(#arr-muted)"/>')
    return page("Learning path", "Learn the method, build a simple Twitter, then solve one new problem in each stage.",
                "\n".join(out), h=516)


def delivery_framework():
    out = []
    steps = (("Requirements", "what and how well"), ("Core entities", "the main things"),
             ("API", "the contract"), ("High-level design", "make it work"), ("Deep dives", "make it better"))
    for i, (name, sub) in enumerate(steps):
        x = 30 + i * 192
        stroke, fill = (("#4F46E5", "#EEF2FF") if i < 3 else (("#0891B2", "#ECFEFF") if i == 3 else (C["good"], "#F0FDF4")))
        out.append(f'<rect x="{x}" y="120" width="168" height="96" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
        out.append(num_badge(x + 84, 120, i + 1, stroke, r=15))
        out.append(text(x + 84, 170, name, 17, C["ink"], 700, "middle"))
        out.append(text(x + 84, 194, sub, 14, C["muted"], 400, "middle"))
        if i < 4:
            out.append(_flow(x + 171, 168, x + 188, 168))
    out.append(f'<rect x="222" y="262" width="744" height="56" rx="14" fill="#F8FAFC" stroke="{C["muted"]}" '
               f'stroke-width="2" stroke-dasharray="6 5"/>')
    out.append(text(594, 296, "Capacity estimation: only when a result can change the design", 16, C["ink"], 600, "middle"))
    return page("Delivery framework", "Agree on the problem, make a simple design that works, and then make it better.",
                "\n".join(out), h=350)


def twitter_simple():
    c = Canvas()
    c.add("u", 100, 230, "user", "Client", w=120)
    c.add("lb", 310, 230, "lb", "Load balancer")
    c.add("api", 530, 230, "app", "API server")
    c.add("db", 740, 230, "db", "Database", w=130)
    c.arrow("u", "lb", "read")
    c.arrow("lb", "api", "read")
    c.arrow("api", "db", "read")
    for y, title, fields in ((125, "Tweet", ("id, author_id,", "text, created_at")), (245, "Follow", ("follower_id,", "followee_id"))):
        c.extra.append(f'<rect x="830" y="{y}" width="145" height="92" rx="12" fill="#ECFDF5" stroke="#059669" stroke-width="1.8"/>')
        c.extra.append(text(844, y + 26, title, 15, C["ink"], 700))
        for i, f in enumerate(fields):
            c.extra.append(text(844, y + 50 + 20 * i, f, 13, C["muted"]))
    for i, (a, b) in enumerate((("Post a tweet:", "save one Tweet."), ("Follow a user:", "save one Follow."),
                                ("Get the feed:", "read who the user follows, read their newest tweets, sort by time."))):
        c.extra.append(text(40, 385 + i * 26, a, 15, C["ink"], 700))
        c.extra.append(text(150, 385 + i * 26, b, 15, C["ink"]))
    return page("Twitter: the simple design", "One path makes all three endpoints work. No cache, no queue and no shards yet.",
                c.svg(), h=465)


def fan_out_read():
    c = Canvas()
    c.add("ani", 100, 260, "user", "Ani", "opens the feed", w=140)
    c.add("api", 390, 260, "app", "API server", "sort by time", w=160)
    for i, (y, n) in enumerate(((150, "Tweets of user 1"), (260, "Tweets of user 2"), (370, "Tweets of user 200"))):
        c.add(f"t{i}", 780, y, "db", n, w=190, h=80)
        c.arrow("api", f"t{i}", "read", label="200 lookups" if i == 0 else None, label_at=0.45, label_dy=-22)
    c.arrow("ani", "api", "read", label="get feed")
    c.extra.append(text(780, 322, "...", 20, C["muted"], 700, "middle"))
    c.extra.append(text(40, 450, "Ani waits while the system does all the lookups.", 15, C["bad"], 600))
    return page("Fan-out on read", "Build the feed when the user opens it. A new tweet needs only one write.", c.svg(), h=480)


def fan_out_write():
    c = Canvas()
    c.add("author", 95, 240, "user", "Author", "posts a tweet", w=130)
    c.add("sys", 330, 240, "app", "The system", w=150)
    c.add("db", 330, 400, "db", "Tweets", "full tweet", w=150)
    for i, (y, n) in enumerate(((140, "Feed list: Ani"), (240, "Feed list: follower 2"), (340, "Feed list: follower 200"))):
        c.add(f"f{i}", 650, y, "plain", n, "tweet IDs", w=200, h=66, stroke=C["write"], fill="#FFF7ED")
        c.arrow("sys", f"f{i}", "write", label="add the ID" if i == 0 else None, label_at=0.45, label_dy=-20)
    c.add("ani", 910, 140, "user", "Ani", "opens the feed", w=130)
    c.arrow("author", "sys", "write")
    c.arrow("sys", "db", "write", label="save one time", label_at=0.5, label_dy=5)
    c.arrow("ani", "f0", "read")
    c.extra.append(text(650, 296, "...", 20, C["muted"], 700, "middle"))
    c.extra.append(text(845, 215, "One list read: fast.", 14, C["good"], 700))
    c.extra.append(text(500, 430, "10 million followers = 10 million writes for one tweet.", 15, C["bad"], 600))
    return page("Fan-out on write", "Save the tweet one time. Add only its ID to the feed list of each follower.", c.svg(), h=475)


def fan_out_hybrid():
    c = Canvas()
    c.add("a", 120, 165, "user", "Usual user", "200 followers", w=150)
    c.add("b", 120, 345, "user", "Popular user", "10 million followers", w=170)
    c.add("list", 420, 165, "plain", "Feed list of Ani", "tweet IDs", w=180, stroke=C["write"], fill="#FFF7ED")
    c.add("cache", 420, 345, "cache", "Cache", "newest tweets", w=180)
    c.add("m", 680, 255, "app", "API server", "merge by time", w=160)
    c.add("ani", 900, 255, "user", "Ani", "opens the feed", w=130)
    c.arrow("a", "list", "write", label="add ID", label_at=0.5)
    c.arrow("b", "cache", "write", label="one write", label_at=0.5)
    c.arrow("m", "list", "read")
    c.arrow("m", "cache", "read")
    c.arrow("ani", "m", "read")
    c.extra.append(text(420, 113, "FAN-OUT ON WRITE", 13, C["write"], 800, "middle"))
    c.extra.append(text(420, 420, "FAN-OUT ON READ", 13, C["read"], 800, "middle"))
    return page("Hybrid fan-out", "Usual users: fan-out on write. Users with very many followers: fan-out on read, from a cache.",
                c.svg(), h=450)


def _db_table(x, y, title, cols, rows, color, marks=()):
    """A database table. cols: (name, width). marks: (row, column) cells to show in the color."""
    out = [text(x, y - 10, title, 15, C["ink"], 800)]
    top = []  # marked cells, drawn last so that their borders stay complete
    cx = x
    for j, (name, w) in enumerate(cols):
        out.append(_cell(cx, y, w, 32, name, "#E2E8F0", "#CBD5E1", C["muted"], 13, 700, 0))
        for i, row in enumerate(rows):
            on = (i, j) in marks
            (top if on else out).append(
                _cell(cx, y + 32 * (i + 1), w, 32, row[j], "#FFF7ED" if on else "white",
                      color if on else "#CBD5E1", color if on else C["ink"], 14, 700 if on else 400, 0))
        cx += w
    return "\n".join(out + top)


def normalized():
    out = [_db_table(40, 145, "posts", (("post_id", 90), ("user_id", 90), ("text", 180)),
                     (("901", "7", "Hello"), ("902", "7", "Good morning"), ("903", "7", "New photo")), C["read"]),
           _db_table(660, 145, "users", (("user_id", 100), ("name", 160)), (("7", "Ani"), ("8", "Budi")),
                     C["write"], ((0, 1),)),
           _line(408, 193, 650, 193, "read"),
           text(529, 178, "join on user_id", 14, C["read"], 700, "middle"),
           text(40, 318, "Read a post with the name:", 15, C["ink"], 700),
           text(250, 318, "two tables and a join.", 15, C["read"], 600),
           text(40, 346, "Ani changes the name:", 15, C["ink"], 700),
           text(250, 346, "update one row.", 15, C["good"], 700)]
    return page("Normalized: each fact one time", "The posts store only the user ID. The name is in one place.",
                "\n".join(out), h=376)


def denormalized():
    out = [_db_table(40, 145, "posts", (("post_id", 90), ("user_id", 90), ("user_name", 130), ("text", 180)),
                     (("901", "7", "Ani", "Hello"), ("902", "7", "Ani", "Good morning"), ("903", "7", "Ani", "New photo")),
                     C["write"], ((0, 2), (1, 2), (2, 2))),
           text(580, 182, "The name is in each post.", 15, C["write"], 700),
           text(580, 206, "No join is necessary.", 15, C["ink"]),
           text(40, 318, "Read a post with the name:", 15, C["ink"], 700),
           text(250, 318, "one table, no join.", 15, C["good"], 700),
           text(40, 346, "Ani changes the name:", 15, C["ink"], 700),
           text(250, 346, "update each post of Ani. 5,000 posts = 5,000 updates.", 15, C["bad"], 700)]
    return page("Denormalized: copy data to prevent joins", "Each post holds a copy of the name. Reads are fast, but a change needs many updates.",
                "\n".join(out), h=376)


def partition_sort_key():
    out = [_cell(40, 205, 220, 60, "Newest posts of user 7", "#EFF6FF", C["read"], C["ink"], 15, 700, 12)]
    for y, user, rows, on in ((112, "7", ("Dec 25, 10:30", "Dec 24, 18:05", "Dec 20, 09:12"), True),
                              (272, "8", ("Dec 25, 08:41", "Dec 23, 21:17", "Dec 22, 07:50"), False)):
        color = C["read"] if on else "#CBD5E1"
        out.append(f'<rect x="420" y="{y}" width="540" height="140" rx="14" fill="{"#EFF6FF" if on else "#F8FAFC"}" '
                   f'stroke="{color}" stroke-width="2"/>')
        out.append(text(440, y + 62, "Partition key", 13, C["muted"], 700))
        out.append(text(440, y + 86, f"user_id = {user}", 17, C["ink"], 800))
        for i, r in enumerate(rows):
            out.append(_cell(620, y + 16 + i * 37, 320, 32, f"{r}   |   post {903 - i if on else 806 - i}", "white", color, C["ink"], 14, 500))
    out.append(_line(266, 225, 412, 186, "read"))
    out.append(text(40, 292, "Reads one partition: fast.", 15, C["good"], 700))
    out.append(text(780, 440, "Sort key: time and post ID, in order", 14, C["muted"], 700, "middle"))
    out.append(text(40, 440, "Posts with one hashtag are in many partitions:", 15, C["ink"], 600))
    out.append(text(40, 464, "that query must scan the full table.", 15, C["bad"], 700))
    return page("Partition key and sort key", "The partition key selects the place. The sort key keeps the items in order.",
                "\n".join(out), h=490)


def api_gateway():
    c = Canvas()
    c.add("u", 95, 250, "user", "Clients", "web and mobile", w=130)
    c.add("gw", 320, 250, "app", "API gateway", "selects the service", w=170)
    for i, (path, name) in enumerate((("/users", "User service"), ("/orders", "Order service"), ("/payments", "Payment service"))):
        y = 140 + i * 110
        on = i == 1
        c.add(f"s{i}", 600, y, "lb" if on else "app", "Load balancer" if on else name, "of the order service" if on else None, w=170)
        c.arrow("gw", f"s{i}", "read", label=path, label_at=0.62 if i != 2 else 0.3, label_dy=-12 if i != 2 else 32)
    for i in range(3):
        c.extra.append(_cell(810, 199 + i * 38, 150, 32, f"Order server {i + 1}", "#EFF6FF", C["read"], C["ink"], 14, 700, 8))
        c.extra.append(_line(690, 250, 802, 215 + i * 38, "read", 2))
    c.arrow("u", "gw", "read")
    c.extra.append(text(320, 330, "Authentication", 14, C["muted"], 600, "middle"))
    c.extra.append(text(320, 352, "Rate limiting", 14, C["muted"], 600, "middle"))
    c.extra.append(text(320, 374, "Logging", 14, C["muted"], 600, "middle"))
    return page("API gateway", "The gateway selects the service. The load balancer selects one server of that service.",
                c.svg(), h=440)


def windowing():
    x0, per = 200, 180  # one hour is 180 pixels
    counts = ((9.15, 9.4, 9.8), (10.1, 10.35, 10.6, 10.7, 10.9), (11.2, 11.6), (12.3, 12.45, 12.7, 12.85))
    pos = lambda h: x0 + (h - 9) * per
    out = [text(40, 146, "Events", 15, C["ink"], 700),
           f'<line x1="{x0}" y1="141" x2="{x0 + 4 * per + 20}" y2="141" stroke="#94A3B8" stroke-width="2"/>']
    for h in range(9, 14):
        out.append(text(pos(h), 114, f"{h}:00", 13, C["muted"], 700, "middle"))
        out.append(f'<line x1="{pos(h)}" y1="122" x2="{pos(h)}" y2="380" stroke="{C["line"]}" stroke-width="1.5"/>')
    ev = [e for g in counts for e in g]
    for e in ev:
        out.append(f'<circle cx="{pos(e):g}" cy="141" r="6" fill="{C["async"]}"/>')
    out.append(text(40, 206, "Tumbling", 15, C["ink"], 700))
    out.append(text(40, 226, "no overlap", 13, C["muted"]))
    for i, g in enumerate(counts):
        out.append(_cell(pos(9 + i) + 4, 186, per - 8, 44, f"{len(g)} events", "#EFF6FF", C["read"], C["read"], 15, 700, 8))
    out.append(text(40, 296, "Sliding", 15, C["ink"], 700))
    out.append(text(40, 316, "overlap", 13, C["muted"]))
    for i in range(5):
        a = 9 + i * 0.5
        n = sum(a <= e < a + 1 for e in ev)
        out.append(_cell(pos(a) + 4, 256 + (i % 3) * 40, per - 8, 32, f"{n} events", "#F5F3FF", C["async"], C["async"], 14, 700, 8))
    return page("Windowing: group the events by time", "Tumbling: one result for each hour. Sliding: the last hour, calculated again every 30 minutes.",
                "\n".join(out), h=400)


def latency_numbers():
    rows = (("Read from memory", "100 ns", 2, C["good"]), ("Read from an SSD", "100 µs", 5, C["read"]),
            ("Network in one data center", "0.5 to 2 ms", 6, C["read"]), ("Call to a service or a database", "1 to 10 ms", 6.6, C["read"]),
            ("Network between regions", "50 to 150 ms", 8, C["bad"]))
    x0, step = 330, 70  # each step is 10 times slower
    out = []
    for d, label in ((2, "100 ns"), (3, "1 µs"), (4, "10 µs"), (5, "100 µs"), (6, "1 ms"), (7, "10 ms"), (8, "100 ms")):
        x = x0 + (d - 1) * step
        out.append(f'<line x1="{x}" y1="128" x2="{x}" y2="372" stroke="{C["line"]}" stroke-width="1.5"/>')
        out.append(text(x, 118, label, 13, C["muted"], 700, "middle"))
    for i, (name, value, d, color) in enumerate(rows):
        y = 140 + i * 46
        end = x0 + (d - 1) * step
        out.append(text(40, y + 21, name, 15, C["ink"], 700))
        out.append(f'<rect x="{x0}" y="{y}" width="{end - x0:g}" height="32" rx="6" fill="{color}"/>')
        out.append(text(end + 12, y + 21, value, 15, color, 800, halo=True))
    return page("Latency: from memory to a different region", "Each vertical line is 10 times slower than the line before it. All values are approximate.",
                "\n".join(out), h=396)


def partitioning_or_sharding():
    def server(x, y, w, h, name):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>'
                + text(x + 16, y + 24, name, 13, C["muted"], 800))
    order = (("order", 80), ("date", 130))
    out = [text(40, 118, "Horizontal partitioning", 17, C["ink"], 800), text(40, 140, "Split the rows", 14, C["muted"]),
           server(40, 156, 280, 300, "ONE SERVER"),
           _db_table(75, 216, "Part 2025", order, (("1", "2025-03-14"), ("2", "2025-11-02")), C["read"]),
           _db_table(75, 346, "Part 2026", order, (("3", "2026-01-20"), ("4", "2026-08-09")), C["read"]),
           text(360, 118, "Vertical partitioning", 17, C["ink"], 800), text(360, 140, "Split the columns", 14, C["muted"]),
           server(360, 156, 280, 300, "ONE SERVER"),
           _db_table(395, 216, "Part 1: short columns", (("user", 80), ("name", 130)), (("7", "Ani"), ("8", "Budi")), C["read"]),
           _db_table(395, 346, "Part 2: long column", (("user", 80), ("biography", 130)), (("7", "Long text"), ("8", "Long text")), C["read"]),
           text(680, 118, "Sharding", 17, C["ink"], 800), text(680, 140, "Split the rows across servers", 14, C["muted"]),
           server(680, 156, 280, 142, "SERVER A"), server(680, 314, 280, 142, "SERVER B"),
           _db_table(715, 190, "", (("user", 80), ("name", 130)), (("7", "Ani"), ("8", "Budi")), C["read"]),
           _db_table(715, 348, "", (("user", 80), ("name", 130)), (("1000001", "Citra"), ("1000002", "Dewi")), C["read"])]
    return page("Partitioning or sharding?", "Is the data on one server, or on many servers?", "\n".join(out), h=480)


def lsm_tree():
    out = [text(40, 118, "IN MEMORY", 13, C["muted"], 800), text(116, 258, "ON DISK", 13, C["muted"], 800),
           f'<line x1="40" y1="232" x2="960" y2="232" stroke="{C["line"]}" stroke-width="2" stroke-dasharray="6 5"/>']
    out.append(_cell(40, 142, 110, 56, "Write", "#FFF7ED", C["write"], C["write"], 16, 800, 12))
    out.append(_cell(270, 142, 220, 56, "Sorted table", "#FFF7ED", C["write"], C["ink"], 16, 700, 12))
    out.append(_cell(850, 142, 110, 56, "Read", "#EFF6FF", C["read"], C["read"], 16, 800, 12))
    out.append(_cell(40, 300, 110, 56, "Log", "#FFF7ED", C["write"], C["ink"], 16, 700, 12))
    for i in range(3):
        out.append(_cell(270 + i * 76, 300, 68, 56, f"File {i + 1}", "#F5F3FF", C["async"], C["ink"], 14, 700, 8))
    out.append(_cell(620, 300, 170, 56, "One larger file", "#F5F3FF", C["async"], C["ink"], 15, 700, 8))
    out.append(_line(95, 202, 95, 292, "write"))
    out.append(_line(154, 170, 262, 170, "write"))
    out.append(_line(380, 202, 380, 292, "async"))
    out.append(_line(494, 328, 612, 328, "async"))
    out.append(_line(846, 162, 498, 162, "read"))
    out.append(_line(905, 202, 798, 300, "read"))
    for x, y, n, c in ((95, 218, 1, "write"), (208, 170, 1, "write"), (380, 250, 2, "async"), (553, 328, 3, "async"),
                       (672, 162, 4, "read"), (852, 251, 4, "read")):
        out.append(num_badge(x, y, n, C[c]))
    out.append(text(672, 142, "first", 13, C["read"], 700, "middle"))
    out.append(text(872, 270, "then the files", 13, C["read"], 700))
    for i, (n, c, s) in enumerate(((1, "write", "Write to the log and to memory. The write is complete."),
                                   (2, "async", "When memory is full, save it as one sorted file."),
                                   (3, "async", "Compaction merges the files and removes old versions."),
                                   (4, "read", "Read memory first, then the files. A Bloom filter skips files."))):
        x, y = 52 + (i % 2) * 470, 408 + (i // 2) * 34
        out.append(num_badge(x, y - 5, n, C[c], r=11))
        out.append(text(x + 20, y, s, 14, C["ink"]))
    return page("LSM tree: fast writes", "Do not change old pages on disk. Add new sorted files, and merge them later.",
                "\n".join(out), h=470)


def heap_clustered():
    out = [f'<line x1="500" y1="100" x2="500" y2="430" stroke="{C["line"]}" stroke-width="2"/>']
    idx = (("ana@x.com", 7), ("bo@x.com", 3), ("cy@x.com", 5))
    for x0, title, rows, clustered in ((40, "HEAP: ROWS HAVE NO ORDER", ((3, "Bo"), (7, "Ana"), (5, "Cy")), False),
                                       (540, "CLUSTERED: ROWS IN KEY ORDER", ((3, "Bo"), (5, "Cy"), (7, "Ana")), True)):
        out.append(text(x0, 116, title, 14, C["good"] if clustered else C["async"], 800))
        out.append(text(x0, 150, "Index on email", 14, C["muted"], 700))
        out.append(text(x0 + 260, 150, "Table", 14, C["muted"], 700))
        for i, (mail, uid) in enumerate(idx):
            y = 164 + i * 56
            place = next(k for k, r in enumerate(rows) if r[0] == uid)
            label = f"{mail}  →  {'id ' + str(uid) if clustered else 'row ' + str(place + 1)}"
            out.append(_cell(x0, y, 180, 42, label, "#EFF6FF", C["read"], C["ink"], 13, 600))
            out.append(_line(x0 + 184, y + 21, x0 + 254, 164 + place * 56 + 21, "read", 2))
        for i, (uid, name) in enumerate(rows):
            out.append(_cell(x0 + 260, 164 + i * 56, 150, 42, f"id {uid}   {name}", "white",
                             C["good"] if clustered else C["async"], C["ink"], 14, 600))
        a, b = (("Other indexes point to the key (id).", "Only one clustered index for each table.") if clustered else
                ("Each index points to the place of the row.", "A new row goes to any free place."))
        out.append(text(x0, 372, a, 14, C["ink"], 600))
        out.append(text(x0, 396, b, 14, C["muted"]))
    return page("Heap or clustered storage", "A heap keeps the rows in no order. A clustered index keeps the table itself in key order.",
                "\n".join(out), h=430)


PICTURES = {
    "learning-path.svg": learning_path,
    "delivery-framework.svg": delivery_framework,
    "twitter-simple-design.svg": twitter_simple,
    "fan-out-read.svg": fan_out_read,
    "fan-out-write.svg": fan_out_write,
    "fan-out-hybrid.svg": fan_out_hybrid,
    "order-structures.svg": order_structures,
    "normalized.svg": normalized,
    "denormalized.svg": denormalized,
    "partition-sort-key.svg": partition_sort_key,
    "partitioning-or-sharding.svg": partitioning_or_sharding,
    "latency-numbers.svg": latency_numbers,
    "api-gateway.svg": api_gateway,
    "windowing.svg": windowing,
    "cache-hit-miss.svg": cache_hit_miss,
    "cache-layers.svg": cache_layers,
    "cache-stampede-lock.svg": stampede_lock,
    "pacelc.svg": pacelc,
    "replication-sync.svg": repl_sync,
    "replication-async.svg": repl_async,
    "replication-semi-sync.svg": repl_semi,
    "single-leader.svg": single_leader,
    "multi-leader.svg": multi_leader,
    "leaderless.svg": leaderless,
    "replication-lag.svg": replication_lag,
    "circuit-breaker.svg": circuit_breaker,
    "backoff.svg": backoff,
    "message-queue.svg": mq_overview,
    "ack.svg": mq_ack,
    "at-most-once.svg": at_most_once,
    "at-least-once.svg": at_least_once,
    "exactly-once.svg": exactly_once,
    "competing-consumers.svg": competing_consumers,
    "pub-sub.svg": pub_sub_model,
    "partition-key.svg": partition_key,
    "dead-letter-queue.svg": dlq_flow,
    "queue-vs-log.svg": queue_vs_log,
    "crash-window.svg": crash_window,
    "load-balancer.svg": lb_overview,
    "l4-l7-envelope.svg": l4_l7,
    "l4-l7-choose.svg": lb_choose,
    "l4-plus-l7.svg": l4_plus_l7,
    "consistent-hashing.svg": consistent_hashing,
    "last-write-wins.svg": lww,
    "naive-operations.svg": naive_ops,
    "operational-transformation.svg": ot,
    "crdt.svg": crdt,
    "differential-sync.svg": diff_sync,
    "merge-method-choose.svg": rtc_choose,
    "worker-pool.svg": worker_pool,
    "retry-amplification.svg": retry_amplification,
    "circuit-breaker-timeline.svg": circuit_breaker_timeline,
    "cap-partition.svg": cap_partition,
    "idempotency-key.svg": idempotency_key,
    "failover-lease.svg": failover_lease,
    "cpu-vs-io.svg": cpu_vs_io,
    "hash-sharding.svg": hash_sharding,
    "range-sharding.svg": range_sharding,
    "when-to-shard.svg": when_to_shard,
    "directory-sharding.svg": directory_sharding,
    "hot-key-hybrid.svg": hot_key_hybrid,
    "scatter-gather.svg": scatter_gather,
    "bank-transfer.svg": bank_transfer,
    "ch-mod-n.svg": ch_mod_n,
    "ch-ring.svg": ch_ring,
    "ch-add-node.svg": ch_add_node,
    "ch-remove-node.svg": ch_remove_node,
    "ch-virtual-nodes.svg": ch_virtual_nodes,
    "idx-full-scan.svg": idx_full_scan,
    "idx-btree.svg": idx_btree,
    "idx-hash.svg": idx_hash,
    "idx-2d.svg": idx_2d,
    "idx-inverted.svg": idx_inverted,
    "idx-trigram.svg": idx_trigram,
    "idx-geohash-btree.svg": idx_geohash_btree,
    "idx-quadtree-split.svg": idx_quadtree_split,
    "idx-composite.svg": idx_composite,
    "idx-write-cost.svg": idx_write_cost,
    "idx-heap-clustered.svg": heap_clustered,
    "idx-lsm.svg": lsm_tree,
    "http-request-response.svg": http_request_response,
    "http-realtime-overview.svg": http_realtime_overview,
    "tls-where.svg": tls_where,
    "rest-resources.svg": rest_resources,
    "rpc-stub.svg": rpc_stub,
    "rest-vs-rpc.svg": rest_vs_rpc,
    "rest-pagination.svg": rest_pagination,
}
