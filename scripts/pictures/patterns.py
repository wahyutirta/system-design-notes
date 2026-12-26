"""Pictures for patterns/. Each function returns one SVG document."""
import random

from common import C, KIND, Box, Timeline, callout, connect, decision, key, legend, node, num_badge, page, pill, text


class Canvas:
    """Collects nodes and arrows. Arrows are drawn under the nodes."""

    def __init__(self):
        self.nodes, self.arrows, self.extra, self.b = [], [], [], {}

    def add(self, name, *a, **k):
        svg, box = node(*a, **k)
        self.nodes.append(svg)
        self.b[name] = box
        return box

    def arrow(self, a, b, *args, **kw):
        self.arrows.append(connect(self.b[a], self.b[b], *args, **kw))

    def svg(self):
        return "\n".join(self.arrows + self.nodes + self.extra)


# ---------- 01 scale reads ----------

def scale_reads():
    c = Canvas()
    c.add("user", 95, 300, "user", "User", w=120)
    c.add("cdn", 290, 150, "cdn", "CDN", "static files")
    c.add("lb", 290, 330, "lb", "Load balancer")
    c.add("a1", 490, 255, "app", "App server")
    c.add("a2", 490, 405, "app", "App server")
    c.add("cache", 700, 150, "cache", "Cache", "checked first")
    c.add("r1", 900, 275, "db", "Read replica")
    c.add("r2", 900, 420, "db", "Read replica")
    c.add("p", 700, 520, "db", "Primary", "all writes")
    c.arrow("user", "cdn", "read", label="images, video", label_dy=-12)
    c.arrow("user", "lb", "read", label="API", label_dy=-10)
    c.arrow("lb", "a1", "read")
    c.arrow("lb", "a2", "read")
    c.arrow("a1", "cache", "read", num=1, label_at=0.4)
    c.arrow("a1", "r1", "read", num=2, dash=True, label_at=0.42)
    c.arrow("a2", "r2", "read", dash=True)
    c.arrow("a1", "p", "write", curve=-40)
    c.arrow("a2", "p", "write", num=3)
    c.arrow("p", "r1", "async", curve=40, dash=True)
    c.arrow("p", "r2", "async", num=4, dash=True, label_at=0.55)
    c.extra += [
        key(40, 612, [("read", "read", False), ("read", "read on a cache miss", True),
                      ("write", "write", False), ("async", "replication", True)]),
        legend(40, 420, [(1, "read", "Read the cache first."), (2, "read", "On a miss, read a replica."),
                         (3, "write", "Writes go to the primary."), (4, "async", "The primary copies them.")],
               width=22),
    ]
    return page("Scale reads: the read path after all the steps",
                "A CDN, a cache and read replicas serve most reads. Only writes must go to the primary.", c.svg(), h=640)


# ---------- 02 scale writes ----------

# ---------- 03 contention ----------

def last_seat():
    t = Timeline([("a", "User A", "user"), ("b", "User B", "user"), ("db", "Database", "db")], 100, 600)
    t.note(["db"], "Seat 42: available = 1")
    t.msg("a", "db", "UPDATE ... WHERE id = 42 AND available > 0", "write", 1)
    t.msg("db", "a", "1 row changed: booked", "good", dash=True)
    t.msg("b", "db", "UPDATE ... AND available > 0", "write", 2)
    t.msg("db", "b", "0 rows changed: sold out", "bad", dash=True)
    t.note(["db"], "Seat 42: available = 0", C["good"], "#ECFDF5")
    body = t.render(t.y - 20) + callout(720, 120, 250, "Why only one user wins",
        "The check (available > 0) and the change run as one statement. The second update finds "
        "available = 0 and changes nothing.", C["good"], 33)
    return page("Conditional write", "The check and the change are one atomic statement.", body, h=t.y + 30)


def row_lock():
    t = Timeline([("a", "User A", "user"), ("b", "User B", "user"), ("db", "Database", "db")], 100, 600)
    t.msg("a", "db", "BEGIN; SELECT ... FOR UPDATE", "write", 1)
    y_lock = t.y - 30
    t.msg("b", "db", "SELECT ... FOR UPDATE", "write", 2)
    y_wait = t.y - 50
    t.note(["b"], "User B waits", C["muted"])
    t.msg("a", "db", "UPDATE seat 42; COMMIT", "write", 3)
    y_free = t.y - 50
    t.msg("db", "b", "Lock released: seat 42 is taken", "bad", dash=True)
    t.band("db", y_lock, y_free, "locked\nfor A", C["write"])
    t.band("b", y_wait, y_free, "waits", C["muted"], side="left")
    body = t.render(t.y - 20) + callout(720, 120, 250, "How it works",
        "The first transaction locks the row. Other transactions that want the same row wait until "
        "the lock is released, and then they see the new data.", C["write"], 34)
    return page("Row lock (pessimistic)", "Lock the row first. Other users wait.", body, h=t.y + 30)


def optimistic():
    t = Timeline([("a", "User A", "user"), ("b", "User B", "user"), ("db", "Database", "db")], 100, 600)
    t.msg("a", "db", "Read seat 42: version 5", "read", 1)
    t.msg("b", "db", "Read seat 42: version 5", "read", 2)
    t.msg("a", "db", "UPDATE ... SET version = 6 WHERE version = 5", "write", 3)
    t.msg("db", "a", "1 row changed", "good", dash=True)
    t.msg("b", "db", "UPDATE ... WHERE version = 5", "write", 4)
    t.msg("db", "b", "0 rows changed: read again and retry", "bad", dash=True)
    body = t.render(t.y - 20) + callout(720, 120, 250, "How it works",
        "Nobody waits. Each update checks that the version did not change since the read. If it changed, "
        "the update does nothing, and the user reads the row again.", C["read"], 34)
    return page("Optimistic concurrency", "No lock. Check the version when you write.", body, h=t.y + 30)


# ---------- 04 large blobs ----------

def upload_flow():
    t = Timeline([("c", "Client", "user"), ("api", "API", "app"), ("db", "Metadata DB", "db"),
                  ("s3", "Object storage", "cdn"), ("q", "Queue", "queue"), ("w", "Worker", "worker")],
                 100, 900, card_w=130)
    t.msg("c", "api", "Request an upload URL", "read", 1)
    t.msg("api", "db", "Row: status pending", "write", 2)
    t.msg("api", "c", "Presigned URL", "reply", 3, dash=True)
    t.msg("c", "s3", "Upload the file directly", "write", 4)
    t.msg("s3", "q", "Event notification", "async", 5)
    t.msg("q", "w", "Message", "async")
    t.msg("w", "db", "Set status uploaded", "async", 6)
    body = t.render(t.y - 20)
    body += (f'<rect x="{t.x["api"]-60}" y="{t.y-5}" width="{t.x["s3"]-t.x["api"]+120}" height="1" fill="none"/>')
    return page("Large blobs: upload directly to object storage",
                "The file never goes through the API. The API gives permission and stores only metadata.",
                body, h=t.y + 20)


# ---------- 05 long-running tasks ----------

def async_job():
    t = Timeline([("c", "Client", "user"), ("api", "API", "app"), ("q", "Queue", "queue"),
                  ("w", "Worker", "worker"), ("db", "Database", "db")], 110, 880, card_w=136)
    y0 = t.y - 22
    t.msg("c", "api", "Start the job", "read", 1)
    t.msg("api", "db", "Save the job: pending", "write", 2)
    t.msg("api", "q", "Job message", "write", 3)
    t.msg("api", "c", "202 Accepted + job ID", "reply", dash=True)
    y1 = t.y - 22
    t.gap(6)
    t.msg("q", "w", "Job message", "async", 4)
    t.msg("w", "db", "Status: running", "async")
    t.note(["w"], "Do the slow work", KIND["worker"]["stroke"], "#FDF2F8")
    t.msg("w", "db", "Result + status: done", "async", 5)
    y2 = t.y - 22
    t.gap(6)
    t.msg("c", "api", "Get the status (polling, SSE or webhook)", "read", 6)
    t.msg("api", "c", "Status: done + result", "reply", dash=True)
    t.band("c", y0, y1, "milliseconds", C["read"])
    t.band("w", y1 + 10, y2, "seconds\nto hours", C["async"], side="left")
    return page("Manage long-running tasks: a queue and workers",
                "The API answers in milliseconds. Workers do the slow work later, at their own speed.",
                t.render(t.y - 20), h=t.y + 20)


# ---------- 06 real-time updates ----------

def _client_server(title, idea, build, note_title, note_body, color):
    t = Timeline([("c", "Client", "user"), ("s", "Server", "app")], 170, 520)
    build(t)
    body = t.render(t.y - 20) + callout(650, 120, 310, note_title, note_body, color, 39)
    return page(title, idea, body, h=max(t.y + 30, 330))


def polling():
    def b(t):
        t.msg("c", "s", "Any news?", "read", 1, gap=40)
        t.msg("s", "c", "No", "reply", dash=True, gap=40)
        t.note(["c"], "wait N seconds", gap=40)
        t.msg("c", "s", "Any news?", "read", 2, gap=40)
        t.msg("s", "c", "No", "reply", dash=True, gap=40)
        t.note(["c"], "wait N seconds", gap=40)
        t.msg("c", "s", "Any news?", "read", 3, gap=40)
        t.msg("s", "c", "Yes: new message", "good", dash=True, gap=40)
    return _client_server("Polling", "The client asks again and again, at a fixed interval.", b,
                          "Cost", "Most requests get no news. The delay is up to N seconds.", C["read"])


def long_polling():
    def b(t):
        t.msg("c", "s", "Any news?", "read", 1)
        y = t.y - 30
        t.gap(60)
        t.msg("s", "c", "Yes: new message", "good", dash=True)
        t.band("s", y, t.y - 50, "holds the\nrequest open", C["read"])
        t.msg("c", "s", "Any news?", "read", 2)
        y = t.y - 30
        t.gap(50)
        t.msg("s", "c", "Timeout: no news", "reply", dash=True)
        t.band("s", y, t.y - 50, "waits", C["muted"])
        t.msg("c", "s", "Any news?", "read", 3)
    return _client_server("Long polling", "The server keeps the request open until news comes or a timeout.", b,
                          "Cost", "Shorter delay than polling, with plain HTTP. Each client holds one open request.",
                          C["read"])


def sse():
    def b(t):
        t.msg("c", "s", "Open an event stream (one HTTP request)", "read", 1)
        y = t.y - 30
        t.msg("s", "c", "event: new message", "good", dash=True, gap=40)
        t.msg("s", "c", "event: score update", "good", dash=True, gap=40)
        t.msg("s", "c", "event: job done", "good", dash=True, gap=40)
        t.band("s", y, t.y - 25, "one connection\nstays open", C["good"])
        t.note(["c"], "lost: reconnect with Last-Event-ID", C["muted"])
    return _client_server("SSE (server-sent events)", "One open HTTP connection. Events go from the server to the client only.",
                          b, "Direction", "Server to client only. To send data, the client uses a usual HTTP request.",
                          C["good"])


def websocket():
    def b(t):
        t.msg("c", "s", "HTTP upgrade to WebSocket", "read", 1)
        t.msg("s", "c", "101 Switching Protocols", "reply", dash=True)
        y = t.y - 30
        t.msg("c", "s", "chat: hi", "async", gap=40)
        t.msg("s", "c", "chat: hello", "async", gap=40)
        t.msg("c", "s", "typing...", "async", gap=40)
        t.msg("s", "c", "chat: how are you?", "async", gap=40)
        t.band("s", y, t.y - 25, "one two-way\nconnection", C["async"])
    return _client_server("WebSocket", "One persistent connection. Both sides send messages at any time.", b,
                          "Direction", "Two-way, with very little overhead for each message.", C["async"])


def pubsub():
    c = Canvas()
    c.add("svc", 130, 250, "app", "Service", "the data changes")
    c.add("ps", 380, 250, "queue", "Pub/sub", "channel: user 42")
    c.add("cs", 605, 250, "app", "Connection server", "holds user 42", w=170)
    c.add("u", 895, 250, "user", "User 42", w=120)
    c.arrow("cs", "ps", "read", num=1, curve=45, label="subscribe", label_at=0.5)
    c.arrow("svc", "ps", "write", num=2, label="publish")
    c.arrow("ps", "cs", "async", num=3, curve=45, label="message")
    c.arrow("cs", "u", "async", num=4, label="SSE or WebSocket")
    c.extra.append(text(40, 410, "1 When the user connects, the connection server subscribes to the user's channel.", 14))
    c.extra.append(text(40, 433, "2 to 4 A change is published, and the server that holds the connection sends it on.", 14))
    return page("Real-time updates: the update is on a different server",
                "Pub/sub carries the change to the server that holds the user's connection.", c.svg(), h=470)


def queue_serialization():
    c = Canvas()
    for i, (name, bid) in enumerate((("User A", "bid $50"), ("User B", "bid $55"), ("User C", "bid $52"))):
        c.add(f"u{i}", 110, 150 + i * 110, "user", name, bid, w=130)
    c.add("q", 390, 260, "queue", "Queue", "auction 42", w=170)
    c.add("w", 640, 260, "worker", "One worker", "one bid at a time", w=170)
    c.add("db", 885, 260, "db", "Database", "highest bid", w=150)
    for i in range(3):
        c.arrow(f"u{i}", "q", "write")
    c.arrow("q", "w", "async", label="in order")
    c.arrow("w", "db", "write", label="save")
    c.extra.append(text(40, 455, "The worker accepts $50 and $55. It rejects $52, because $55 is higher. No two bids run at the same time.", 14))
    return page("Queue-based serialization", "All requests for one item go into one queue. One worker processes them one at a time.",
                c.svg(), h=485)


# ---------- 07 multi-step processes ----------

def event_sourcing():
    c = Canvas()
    for k, x, name in (("o", 170, "Order service"), ("p", 500, "Payment service"), ("i", 830, "Inventory service")):
        c.add(k, x, 160, "app", name, w=180)
    log = []
    for x, n, label in ((170, 1, "Order created"), (500, 2, "Payment completed"), (830, 3, "Stock reserved")):
        log.append(f'<rect x="{x-105}" y="325" width="210" height="56" rx="10" fill="#F5F3FF" stroke="{C["async"]}" stroke-width="2"/>')
        log.append(text(x, 359, f"{n}. {label}", 15, C["ink"], 700, "middle"))
    c.extra.append(f'<rect x="40" y="300" width="920" height="122" rx="16" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>')
    c.extra.extend(log)
    c.extra.append(text(500, 409, "Event log: it only grows, so it is also the audit trail", 14, C["muted"], 700, "middle"))
    for x in (170, 500, 830):
        c.extra.append(connect(Box(x, 160, 180, 86), Box(x, 353, 210, 56), "write"))
    for a, b in ((170, 500), (500, 830)):
        c.extra.append(f'<path d="M{a+80},321 L{b-70},212" fill="none" stroke="{C["async"]}" stroke-width="3" '
                       f'stroke-linecap="round" marker-end="url(#arr-async)"/>')
    c.extra.append(text(290, 232, "starts the next step", 13, C["async"], 700, "middle", halo=True))
    c.extra.append(text(620, 232, "starts the next step", 13, C["async"], 700, "middle", halo=True))
    return page("Event sourcing", "Each service writes an event. The event starts the next step. No service controls the full process.",
                c.svg(), h=446)


def saga():
    steps = [("Create the order", "done"), ("Charge the card", "done"), ("Reserve the inventory", "failed"),
             ("Ship the item", "skip"), ("Send the email", "skip")]
    style = {"done": (C["good"], "#F0FDF4", "done"), "failed": (C["bad"], "#FEF2F2", "failed: no stock"),
             "skip": ("#94A3B8", "#F8FAFC", "not run")}
    parts, boxes = [], []
    for i, (label, st) in enumerate(steps):
        cx = 120 + i * 190
        stroke, fill, tag = style[st]
        dash = ' stroke-dasharray="6 5"' if st == "skip" else ""
        parts.append(f'<rect x="{cx-85}" y="150" width="170" height="80" rx="14" fill="{fill}" stroke="{stroke}" '
                     f'stroke-width="2.5"{dash} filter="url(#shadow)"/>')
        parts.append(num_badge(cx - 85, 150, i + 1, stroke, r=13))
        parts.append(text(cx, 186, label, 14, C["ink"] if st != "skip" else "#64748B", 700, "middle"))
        parts.append(pill(cx, 211, tag, stroke, 11, filled=(st != "skip")))
        boxes.append(Box(cx, 190, 170, 80))
    arrows = [connect(boxes[i], boxes[i + 1], "read" if i < 2 else "reply", dash=(i >= 2)) for i in range(4)]
    comp = []
    for label, cx in (("Refund the card", 360), ("Cancel the order", 120)):
        comp.append(f'<rect x="{cx-80}" y="330" width="160" height="62" rx="14" fill="#FEF2F2" stroke="{C["delete"]}" '
                    f'stroke-width="2.5" filter="url(#shadow)"/>')
        comp.append(text(cx, 357, label, 15, C["ink"], 700, "middle"))
        comp.append(text(cx, 376, "compensation", 12, C["delete"], 600, "middle"))
    rb, cb = Box(360, 361, 160, 62), Box(120, 361, 160, 62)
    arrows += [connect(boxes[2], rb, "delete", curve=-30, label="undo step 2", label_dy=-12),
               connect(rb, cb, "delete", label="undo step 1", label_dy=-12)]
    body = "\n".join(arrows + parts + comp + [
        callout(590, 310, 370, "Why compensation, not rollback",
                "Each step is in a different service, so there is no single transaction to roll back. "
                "The saga runs an undo step for each completed step, in reverse order.", C["delete"], 47),
        key(40, 470, [("read", "next step", False), ("delete", "compensation", False)]),
    ])
    return page("Multi-step processes: a saga with compensation",
                "When step 3 fails, the completed steps are undone in reverse order.", body)


# ---------- 08 proximity search ----------

def _map_frame(X0, Y0, S):
    return f'<rect x="{X0}" y="{Y0}" width="{S}" height="{S}" rx="6" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>'


def _pin(x, y):
    return (f'<path d="M{x},{y+2} c-9,-12 -9,-22 0,-22 c9,0 9,10 0,22 z" fill="{C["delete"]}" stroke="white" '
            f'stroke-width="2"/><circle cx="{x}" cy="{y-13}" r="3" fill="white"/>'
            + text(x + 14, y + 22, "you", 13, C["delete"], 700, halo=True))


def quadtree():
    rnd = random.Random(7)
    X0, Y0, S = 60, 110, 360
    pts = [(X0 + S * 0.25 + rnd.uniform(0, S * 0.25), Y0 + rnd.uniform(0, S * 0.25)) for _ in range(26)]
    pts += [(X0 + rnd.uniform(0, S * 0.5), Y0 + rnd.uniform(S * 0.05, S * 0.5)) for _ in range(10)]
    for qx, qy in ((0.5, 0), (0, 0.5), (0.5, 0.5)):
        pts += [(X0 + S * (qx + rnd.uniform(0.06, 0.44)), Y0 + S * (qy + rnd.uniform(0.06, 0.44))) for _ in range(3)]
    ux, uy, rad = X0 + S * 0.40, Y0 + S * 0.20, 52
    out = [_map_frame(X0, Y0, S)]
    # the cells that the search circle touches
    for fx, fy, fw in ((0.25, 0, 0.25), (0.25, 0.25, 0.25), (0.5, 0, 0.5)):
        out.append(f'<rect x="{X0+S*fx}" y="{Y0+S*fy}" width="{S*fw}" height="{S*fw}" fill="#DBEAFE"/>')
    out.append(f'<path d="M{X0+S/2},{Y0} V{Y0+S} M{X0},{Y0+S/2} H{X0+S}" stroke="#475569" stroke-width="3"/>')
    out.append(f'<path d="M{X0+S/4},{Y0} V{Y0+S/2} M{X0},{Y0+S/4} H{X0+S/2}" stroke="#475569" stroke-width="2"/>')
    out.append(f'<path d="M{X0+S*3/8},{Y0} V{Y0+S/4} M{X0+S/4},{Y0+S/8} H{X0+S/2}" stroke="#475569" stroke-width="1.4"/>')
    out += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#059669"/>' for x, y in pts]
    out.append(f'<circle cx="{ux}" cy="{uy}" r="{rad}" fill="{C["read"]}" fill-opacity="0.10" stroke="{C["read"]}" '
               f'stroke-width="2.5" stroke-dasharray="7 5"/>')
    out.append(_pin(ux, uy))
    out.append(text(X0 + S * 0.75, Y0 + S * 0.78, "few points:", 12, C["muted"], 600, "middle"))
    out.append(text(X0 + S * 0.75, Y0 + S * 0.78 + 15, "one big cell", 12, C["muted"], 600, "middle"))
    out.append(legend(500, 118, [
        (1, "read", "Divide the map into 4 cells."),
        (2, "read", "Divide a cell again where it has many points. Stop where there are few."),
        (3, "read", "To search, check only the points in the cells that the search circle touches (blue)."),
    ], width=46, divider_bottom=480))
    out.append('<circle cx="525" cy="455" r="5" fill="#059669"/>' + text(538, 460, "place", 13, C["muted"]))
    out.append('<rect x="590" y="448" width="16" height="14" fill="#DBEAFE" stroke="#93C5FD"/>'
               + text(614, 460, "cells to search", 13, C["muted"]))
    return page("Quadtree", "Small cells where there are many points, big cells where there are few.",
                "\n".join(out), h=510)


def geohash():
    X0, Y0, S = 60, 110, 360
    n = 4
    cell = S / n
    labels = [["9qb", "9qc", "9qf", "9qg"], ["9q8", "9q9", "9qd", "9qe"],
              ["9q2", "9q3", "9q6", "9q7"], ["9q0", "9q1", "9q4", "9q5"]]
    out = [_map_frame(X0, Y0, S)]
    ux, uy = X0 + cell * 1.08, Y0 + cell * 2.12  # near the corner of a cell
    for r in range(n):
        for col in range(n):
            x, y = X0 + col * cell, Y0 + r * cell
            fill = "#F8FAFC"
            if (r, col) == (2, 1):
                fill = "#BFDBFE"
            elif abs(r - 2) <= 1 and abs(col - 1) <= 1:
                fill = "#DBEAFE"
            out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{fill}" stroke="#94A3B8" stroke-width="1.5"/>')
            out.append(text(x + cell / 2, y + cell / 2 + 5, labels[r][col], 14, C["muted"], 700, "middle"))
    out.append(f'<circle cx="{X0+cell*0.95}" cy="{Y0+cell*1.97}" r="5" fill="#059669"/>')
    out.append(_pin(ux, uy))
    out.append(legend(500, 118, [
        (1, "read", "Each cell has a short string. Near cells usually share a prefix (here 9q)."),
        (2, "read", "The user is in cell 9q3. A B-tree index finds all places with that prefix."),
        (3, "delete", "Edge problem: the nearest place (green) is in the next cell. Also search the 8 cells around it (light blue)."),
    ], width=46, divider_bottom=480))
    return page("Geohash", "A grid of cells with string names. Search the user's cell and its 8 neighbors.",
                "\n".join(out), h=510)


def rtree():
    out = [f'<rect x="60" y="110" width="400" height="340" rx="6" fill="#F8FAFC" stroke="#94A3B8" stroke-width="2"/>']
    groups = [((80, 130, 190, 150), "A", [(95, 145, 60, 40), (175, 190, 80, 70)]),
              ((290, 150, 150, 120), "B", [(305, 165, 50, 45), (370, 200, 55, 55)]),
              ((120, 310, 300, 120), "C", [(140, 330, 90, 50), (260, 350, 140, 60)])]
    for (x, y, w, h), name, items in groups:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{C["read"]}" '
                   f'stroke-width="2.5" stroke-dasharray="8 5"/>')
        out.append(text(x + 8, y + 18, name, 14, C["read"], 800))
        for ix, iy, iw, ih in items:
            out.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="8" fill="#D1FAE5" stroke="#059669" stroke-width="2"/>')
    out.append(f'<circle cx="345" cy="215" r="45" fill="{C["read"]}" fill-opacity="0.10" stroke="{C["read"]}" '
               f'stroke-width="2.5" stroke-dasharray="7 5"/>')
    out.append(_pin(345, 215))
    out.append(legend(500, 118, [
        (1, "read", "Near objects (green shapes) go into one bounding rectangle (blue)."),
        (2, "read", "Rectangles go into larger rectangles, as a tree."),
        (3, "read", "To search, open only the rectangles that the search area touches. Here only B."),
    ], width=46, divider_bottom=470))
    return page("R-tree", "Bounding rectangles around near objects. Good for shapes and areas, not only points.",
                "\n".join(out))


def scale_writes():
    c = Canvas()
    c.add("user", 90, 250, "user", "Users", w=110)
    c.add("lb", 250, 250, "lb", "Load balancer", w=150)
    c.add("app", 440, 250, "app", "App servers", "route by shard key", w=165)
    for i, y in enumerate((130, 250, 370)):
        c.add(f"s{i}", 870, y, "db", f"Shard {i}", w=140)
    c.add("q", 620, 480, "queue", "Queue", "absorbs peaks", w=150)
    c.add("w", 870, 510, "worker", "Workers", "one write per batch", w=170)
    c.add("drop", 380, 480, "plain", "Dropped", "low-value writes", w=150, stroke=C["bad"], fill="#FEF2F2", dashed=True)
    c.arrow("user", "lb", "write")
    c.arrow("lb", "app", "write")
    c.arrow("app", "s0", "write", num=1, label_at=0.55)
    c.arrow("app", "s1", "write", label="by key", label_at=0.55)
    c.arrow("app", "s2", "write", label_at=0.55)
    c.arrow("app", "q", "async", num=2, label_at=0.5)
    c.arrow("q", "w", "async", num=3)
    c.arrow("w", "s2", "write")
    c.arrow("app", "drop", "bad", num=4, dash=True, label_at=0.5)
    c.extra.append(legend(40, 410, [
        (1, "write", "Each write goes to the shard that owns its key."),
        (2, "async", "Writes that can wait go to a queue."),
        (3, "async", "Workers combine many writes into one."),
        (4, "bad", "When overloaded, drop the least important writes."),
    ], width=24))
    return page("Scale writes: the write path after all the steps",
                "Divide the writes (shards), delay them (queue), combine them (batches) or drop some (load shedding).",
                c.svg(), h=640)


def fencing_token():
    t = Timeline([("c1", "Client 1", "app"), ("l", "Lock service", "service"), ("c2", "Client 2", "app"),
                  ("s", "Storage", "db")], 165, 690, card_w=130)
    t.msg("c1", "l", "Get the lock", "write", 1, gap=36)
    t.msg("l", "c1", "OK, token 33", "good", dash=True)
    t.note(["c1"], "long pause: the lock expires", C["bad"], "#FEF2F2")
    t.msg("c2", "l", "Get the lock", "write", 2, gap=36)
    t.msg("l", "c2", "OK, token 34", "good", dash=True)
    t.msg("c2", "s", "Write, token 34", "write", 3, gap=36)
    t.msg("s", "c2", "OK", "good", dash=True)
    t.note(["s"], "highest token: 34", C["muted"])
    t.msg("c1", "s", "Write, token 33 (late)", "bad", 4, gap=36)
    t.msg("s", "c1", "Rejected: 33 < 34", "bad", dash=True)
    body = t.render(t.y - 20) + callout(775, 120, 200, "Where the token comes from",
        "A counter that only increases, for example a ZooKeeper zxid or an etcd revision. "
        "A Redis SET NX lock does not give one.", C["async"], 25)
    return page("Distributed lock with a fencing token",
                "The storage rejects a write with an older token, so a client that lost the lock cannot write.",
                body, h=t.y + 20)


def two_phase_commit():
    t = Timeline([("co", "Coordinator", "service"), ("a", "Participant A", "db"), ("b", "Participant B", "db")],
                 120, 560, card_w=145)
    t.msg("co", "a", "Prepare", "write", 1, gap=36)
    t.msg("co", "b", "Prepare", "write")
    y = t.y - 20
    t.msg("a", "co", "Ready (data locked)", "good", 2, dash=True, gap=36)
    t.msg("b", "co", "Ready (data locked)", "good", dash=True)
    t.crash("co", "crash before commit")
    t.note(["a", "b"], "locked: wait for the decision", C["bad"], "#FEF2F2", bold=True)
    t.note(["a", "b"], "other transactions also wait", C["bad"], "#FEF2F2")
    body = t.render(t.y - 20) + callout(690, 120, 280, "The normal case",
        "Phase 1: all participants answer ready. Phase 2: the coordinator sends commit to all. "
        "If one participant answers no, it sends abort to all.", C["good"], 35)
    return page("Two-phase commit (2PC)",
                "All participants commit, or all abort. If the coordinator fails, they wait with their locks.",
                body, h=t.y + 20)


def contention_choose():
    svg, h = decision([
        ("Are the check and the change in one row?", "Yes", "Conditional write", "good"),
        ("Is all the data in one database?", "Yes", "Row lock or optimistic concurrency", "read"),
        ("Can a new design put the data on one shard?", "Yes", "Shard by the contended key", "write"),
        ("Must the result be atomic across nodes?", "Yes", "2PC: slow, blocks on failure", "bad"),
    ], ("Saga with compensation", "async"))
    return page("How to deal with contention", "Answer the questions in sequence. Stay in one database when you can.",
                svg, h=h + 20)


def multipart_upload():
    t = Timeline([("c", "Client", "user"), ("api", "API server", "app"), ("s", "Object storage", "cdn")], 120, 600,
                 card_w=150)
    t.msg("c", "api", "Start an upload: 3 parts", "read", 1)
    t.msg("api", "c", "Upload ID and one URL for each part", "reply", dash=True)
    y = t.y - 20
    t.msg("c", "s", "Part 1", "write", 2, gap=36)
    t.msg("c", "s", "Part 2", "write", gap=36)
    t.msg("c", "s", "Part 3: network error", "bad")
    t.msg("c", "s", "Part 3 again (only this part)", "write", 3)
    t.band("c", y, t.y - 30, "in\nparallel", C["write"], side="left")
    t.msg("c", "api", "Complete: parts 1, 2, 3", "read", 4)
    t.msg("api", "s", "Complete the upload", "write")
    t.note(["s"], "joins the parts into one object", C["good"], "#F0FDF4")
    body = t.render(t.y - 20) + callout(700, 120, 270, "Why parts",
        "The parts go in parallel, so the upload is faster. A failure retries one part, not the full file. "
        "After a restart, the client sends only the missing parts.", C["write"], 33)
    return page("Multipart upload", "Divide a large file into parts. Upload them in parallel, retry only the parts that fail.",
                body, h=t.y + 20)


def realtime_choose():
    svg, h = decision([
        ("Are updates rare, and is a delay of some seconds acceptable?", "Yes", "Polling", "read"),
        ("Does the client also send many messages quickly?", "Yes", "WebSocket", "async"),
        ("Can some clients or proxies not use SSE?", "Yes", "Long polling", "write"),
    ], ("SSE: server to client", "good"))
    return page("How to choose a real-time method", "Start with polling. Move down only when a requirement needs it.",
                svg, h=h + 20)



def polling_vs_long_polling():
    """The same news arrives at the same time. Compare when each client gets it."""
    out = []
    top, news_y = 150, 262
    for x0, title in ((40, "POLLING: THE SERVER ANSWERS AT ONCE"), (520, "LONG POLLING: THE SERVER WAITS")):
        out.append(text(x0 + 220, 112, title, 14, C["muted"], 800, "middle"))
        for xx, lab, kind in ((x0 + 80, "Client", "user"), (x0 + 340, "Server", "app")):
            st = KIND[kind]
            out.append(f'<line x1="{xx}" y1="{top+20}" x2="{xx}" y2="470" stroke="#CBD5E1" stroke-width="2" '
                       f'stroke-dasharray="4 6"/>')
            out.append(f'<rect x="{xx-60}" y="{top-22}" width="120" height="40" rx="12" fill="{st["fill"]}" '
                       f'stroke="{st["stroke"]}" stroke-width="2.5"/>')
            out.append(text(xx, top + 4, lab, 15, C["ink"], 700, "middle"))
        # news arrives at the server
        out.append(f'<line x1="{x0+310}" y1="{news_y}" x2="{x0+440}" y2="{news_y}" stroke="{C["good"]}" '
                   f'stroke-width="2" stroke-dasharray="3 4"/>')
        out.append(text(x0 + 354, news_y - 6, "news arrives", 13, C["good"], 700))
    def arrow(x1, y1, x2, y2, role, label="", dash=False):
        d = ' stroke-dasharray="7 6"' if dash else ""
        r = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{C[role]}" stroke-width="3"{d} marker-end="url(#arr-{role})"/>']
        if label:
            r.append(text((x1 + x2) / 2, (y1 + y2) / 2 - 8, label, 13, C["muted"] if role == "reply" else C[role], 600,
                          "middle", halo=True))
        return "\n".join(r)
    L, R = 120, 380
    # polling: ask at 190, 330 (fixed interval); news at 262 waits until the next poll
    out.append(arrow(L + 8, 196, R - 10, 204, "read", "any news?"))
    out.append(arrow(R - 8, 214, L + 10, 222, "reply", "no", True))
    out.append(arrow(L + 8, 336, R - 10, 344, "read", "any news?"))
    out.append(arrow(R - 8, 354, L + 10, 362, "good", "yes: the news", True))
    out.append(f'<rect x="{R+12}" y="{news_y}" width="12" height="{344-news_y}" rx="5" fill="{C["bad"]}" opacity="0.25"/>')
    for i, part in enumerate(("the news", "waits for", "the next poll")):
        out.append(text(R + 32, 296 + 17 * i, part, 13, C["bad"], 700))
    out.append(text(L - 14, 280, "waits N s", 13, C["muted"], 700, "end"))
    out.append(arrow(L + 8, 416, R - 10, 424, "read", "any news?"))
    # long polling
    L2, R2 = 600, 860
    out.append(arrow(L2 + 8, 196, R2 - 10, 204, "read", "any news?"))
    out.append(f'<rect x="{R2-6}" y="206" width="12" height="{news_y-206}" rx="5" fill="{C["read"]}" opacity="0.25"/>')
    out.append(text(R2 + 14, 216, "holds the", 13, C["read"], 700))
    out.append(text(R2 + 14, 232, "request open", 13, C["read"], 700))
    out.append(arrow(R2 - 8, news_y + 6, L2 + 10, news_y + 14, "good", "yes: the news", True))
    out.append(arrow(L2 + 8, 300, R2 - 10, 308, "read", "any news? (at once)"))
    out.append(f'<rect x="{R2-6}" y="310" width="12" height="90" rx="5" fill="{C["muted"]}" opacity="0.2"/>')
    out.append(text(R2 + 14, 360, "no news:", 13, C["muted"], 700))
    out.append(text(R2 + 14, 376, "wait to timeout", 13, C["muted"], 700))
    out.append(arrow(R2 - 8, 404, L2 + 10, 412, "reply", "timeout: no news", True))
    out.append(arrow(L2 + 8, 440, R2 - 10, 448, "read", "any news?"))
    out.append(f'<line x1="500" y1="100" x2="500" y2="470" stroke="{C["line"]}" stroke-width="2"/>')
    out.append(text(260, 500, "Delay: up to N seconds. Many empty answers.", 14, C["ink"], 700, "middle"))
    out.append(text(740, 500, "Delay: almost zero. Empty answer only at a timeout.", 14, C["ink"], 700, "middle"))
    return page("Polling and long polling", "Both use plain HTTP requests. The difference: does the server answer "
                "at once, or wait for news?", "\n".join(out), h=530)


PICTURES = {
    "scale-reads.svg": scale_reads,
    "conditional-write.svg": last_seat,
    "row-lock.svg": row_lock,
    "optimistic-concurrency.svg": optimistic,
    "upload-flow.svg": upload_flow,
    "async-job.svg": async_job,
    "polling.svg": polling,
    "long-polling.svg": long_polling,
    "polling-vs-long-polling.svg": polling_vs_long_polling,
    "sse.svg": sse,
    "websocket.svg": websocket,
    "pubsub.svg": pubsub,
    "saga.svg": saga,
    "queue-serialization.svg": queue_serialization,
    "event-sourcing.svg": event_sourcing,
    "quadtree.svg": quadtree,
    "geohash.svg": geohash,
    "r-tree.svg": rtree,
    "scale-writes.svg": scale_writes,
    "fencing-token.svg": fencing_token,
    "two-phase-commit.svg": two_phase_commit,
    "contention-choose.svg": contention_choose,
    "multipart-upload.svg": multipart_upload,
    "realtime-choose.svg": realtime_choose,
}
