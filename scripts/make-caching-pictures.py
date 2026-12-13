#!/usr/bin/env python3
"""Generate the caching pattern pictures as SVG files.

Usage: python3 scripts/make-caching-pictures.py images/caching
"""
import sys
import textwrap
from pathlib import Path

W, H = 1000, 500
FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

# Colors: one per role, used the same way in every picture.
C = {
    "read": "#2563EB",     # read path
    "write": "#EA580C",    # write path
    "async": "#7C3AED",    # background work
    "reply": "#94A3B8",    # responses
    "delete": "#DC2626",   # delete a key
    "ink": "#0F172A",
    "muted": "#475569",
    "line": "#E2E8F0",
    "good": "#15803D",
    "bad": "#B91C1C",
}
ACTOR = {
    "app":   {"stroke": "#2563EB", "fill": "#EFF6FF", "label": "App"},
    "cache": {"stroke": "#D97706", "fill": "#FFFBEB", "label": "Cache"},
    "db":    {"stroke": "#059669", "fill": "#ECFDF5", "label": "Database"},
}

# Positions of the three actors (centers). Boxes are 130 x 100.
POS = {"app": 110, "cache": 330, "db": 550}
CY = 260
BW, BH = 130, 100
TOP, BOTTOM = CY - BH / 2, CY + BH / 2


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=14, color=C["ink"], weight=400, anchor="start", italic=False):
    style = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{style}>{esc(s)}</text>')


def defs():
    out = ["<defs>"]
    for name, color in C.items():
        out.append(
            f'<marker id="arr-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.5" '
            f'markerHeight="4.5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>')
    out.append('<filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">'
               '<feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0F172A" flood-opacity="0.12"/></filter>')
    out.append("</defs>")
    return "\n".join(out)


def icon(kind, cx, cy):
    """A small glyph above the actor label."""
    a = ACTOR[kind]
    s = a["stroke"]
    if kind == "app":  # a window with a title bar
        return (f'<rect x="{cx-18}" y="{cy-30}" width="36" height="26" rx="4" fill="white" stroke="{s}" stroke-width="2"/>'
                f'<line x1="{cx-18}" y1="{cy-22}" x2="{cx+18}" y2="{cy-22}" stroke="{s}" stroke-width="2"/>'
                f'<circle cx="{cx-13}" cy="{cy-26}" r="1.6" fill="{s}"/><circle cx="{cx-8}" cy="{cy-26}" r="1.6" fill="{s}"/>')
    if kind == "cache":  # a lightning bolt: fast memory
        return (f'<path d="M{cx+3},{cy-33} L{cx-9},{cy-15} L{cx-1},{cy-15} L{cx-4},{cy-2} L{cx+9},{cy-21} '
                f'L{cx+1},{cy-21} z" fill="{s}"/>')
    # database: a cylinder
    return (f'<ellipse cx="{cx}" cy="{cy-28}" rx="16" ry="5" fill="white" stroke="{s}" stroke-width="2"/>'
            f'<path d="M{cx-16},{cy-28} L{cx-16},{cy-8} A16,5 0 0 0 {cx+16},{cy-8} L{cx+16},{cy-28}" '
            f'fill="white" stroke="{s}" stroke-width="2"/>'
            f'<path d="M{cx-16},{cy-18} A16,5 0 0 0 {cx+16},{cy-18}" fill="none" stroke="{s}" stroke-width="1.5"/>')


def actor(kind, sub=None):
    a = ACTOR[kind]
    cx = POS[kind]
    out = [f'<rect x="{cx-BW/2}" y="{TOP}" width="{BW}" height="{BH}" rx="14" fill="{a["fill"]}" '
           f'stroke="{a["stroke"]}" stroke-width="2.5" filter="url(#shadow)"/>',
           icon(kind, cx, CY + 6),
           text(cx, CY + 26, a["label"], 17, C["ink"], 700, "middle")]
    if sub:
        out.append(text(cx, CY + 43, sub, 12, C["muted"], 400, "middle"))
    return "\n".join(out)


def arc(src, dst, num, role, side="up", h=60, dash=False, tag=None, so=0, eo=0):
    """A curved, numbered arrow between two actors.

    side: 'up' runs above the boxes, 'down' below. h: height of the curve.
    so/eo: move the start/end along the box edge, so arrows do not overlap.
    """
    x1, x2 = POS[src], POS[dst]
    d = 1 if x2 > x1 else -1
    y = TOP if side == "up" else BOTTOM
    sx, ex = x1 + d * (28 + so), x2 - d * (28 + eo)
    peak = y - h if side == "up" else y + h
    cy_ctrl = 2 * peak - y  # quadratic control point that puts the curve top at `peak`
    mx = (sx + ex) / 2
    color = C[role]
    dash_attr = ' stroke-dasharray="7 6"' if dash else ""
    out = [f'<path d="M{sx},{y} Q{mx},{cy_ctrl} {ex},{y}" fill="none" stroke="{color}" stroke-width="3"'
           f'{dash_attr} stroke-linecap="round" marker-end="url(#arr-{role})"/>']
    out.append(f'<circle cx="{mx}" cy="{peak}" r="14" fill="{color}" stroke="white" stroke-width="3"/>')
    out.append(text(mx, peak + 5, str(num), 14, "white", 700, "middle"))
    if tag:
        tw = 7.2 * len(tag) + 16
        tx = mx + 20
        out.append(f'<rect x="{tx}" y="{peak-11}" width="{tw}" height="22" rx="11" fill="white" stroke="{color}" stroke-width="1.5"/>')
        out.append(text(tx + tw / 2, peak + 4, tag, 12, color, 600, "middle"))
    return "\n".join(out)


def badge(kind, label, color, side="up"):
    """A small status pill on the corner of an actor box, for example MISS."""
    cx = POS[kind]
    w = 8 * len(label) + 18
    x = cx + BW / 2 - w / 2
    y = CY - 40
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="11" fill="{color}"/>'
            + text(x + w / 2, y + 15, label, 12, "white", 700, "middle"))


def callout(x, y, w, lines, color):
    h = 18 * len(lines) + 16
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="white" stroke="{color}" '
           f'stroke-width="1.5" stroke-dasharray="5 4"/>']
    for i, line in enumerate(lines):
        out.append(text(x + 12, y + 22 + 18 * i, line, 13, color, 600 if i == 0 else 400))
    return "\n".join(out)


def legend(steps, good, bad):
    """The numbered steps, and the trade-off, on the right."""
    x0 = 650
    out = [f'<line x1="{x0-25}" y1="105" x2="{x0-25}" y2="{H-30}" stroke="{C["line"]}" stroke-width="2"/>',
           text(x0, 118, "STEPS", 12, C["muted"], 700)]
    y = 146
    for num, role, s in steps:
        out.append(f'<circle cx="{x0+11}" cy="{y-5}" r="11" fill="{C[role]}"/>')
        out.append(text(x0 + 11, y, str(num), 12, "white", 700, "middle"))
        for j, line in enumerate(textwrap.wrap(s, 38)):
            out.append(text(x0 + 32, y + 18 * j, line, 14, C["ink"]))
        y += 18 * len(textwrap.wrap(s, 38)) + 12
    y = max(y + 6, 330)
    for label, color, s in (("GOOD", C["good"], good), ("WATCH OUT", C["bad"], bad)):
        out.append(text(x0, y, label, 12, color, 700))
        for j, line in enumerate(textwrap.wrap(s, 42)):
            out.append(text(x0, y + 19 + 18 * j, line, 14, C["ink"]))
        y += 19 + 18 * len(textwrap.wrap(s, 42)) + 14
    return "\n".join(out)


def key(items):
    """Arrow color key at the bottom left."""
    out, x = [], 40
    for role, label, dash in items:
        dash_attr = ' stroke-dasharray="7 6"' if dash else ""
        out.append(f'<line x1="{x}" y1="{H-30}" x2="{x+34}" y2="{H-30}" stroke="{C[role]}" stroke-width="3"{dash_attr} '
                   f'marker-end="url(#arr-{role})"/>')
        out.append(text(x + 44, H - 25, label, 13, C["muted"]))
        x += 54 + 7.2 * len(label) + 22
    return "\n".join(out)


def page(title, idea, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}">
<title>{esc(title)}</title>
{defs()}
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="#FFFFFF" stroke="{C['line']}" stroke-width="2"/>
<rect x="1" y="1" width="{W-2}" height="78" rx="18" fill="#F8FAFC"/>
<rect x="1" y="60" width="{W-2}" height="20" fill="#F8FAFC"/>
<line x1="1" y1="79" x2="{W-1}" y2="79" stroke="{C['line']}" stroke-width="2"/>
{text(40, 40, title, 24, C['ink'], 800)}
{text(40, 64, idea, 15, C['muted'])}
{body}
</svg>
"""


def cache_aside():
    body = "\n".join([
        actor("app", "runs the cache logic"), actor("cache"), actor("db"),
        arc("app", "cache", 1, "read", "up", 55),
        badge("cache", "MISS", C["bad"]),
        arc("app", "db", 2, "read", "down", 115, so=20),
        arc("app", "cache", 3, "write", "down", 45, eo=10),
        key([("read", "read", False), ("write", "fill the cache", False)]),
        legend([(1, "read", "The app asks the cache for the key. It is not there (a miss)."),
                (2, "read", "The app reads the value from the database."),
                (3, "write", "The app puts the value in the cache, with a TTL.")],
               "The cache holds only data that users ask for. If the cache fails, the app still works.",
               "The first read of each key is slow. The app code holds all the cache logic."),
    ])
    return page("Cache-aside (lazy load)", "The app talks to both. The cache never talks to the database.", body)


def read_through():
    body = "\n".join([
        actor("app", "talks only to the cache"), actor("cache", "loads on a miss"), actor("db"),
        arc("app", "cache", 1, "read", "up", 55),
        badge("cache", "MISS", C["bad"], "down"),
        arc("cache", "db", 2, "read", "up", 55),
        arc("db", "cache", 3, "reply", "down", 45, dash=True),
        arc("cache", "app", 4, "reply", "down", 45, dash=True),
        key([("read", "request", False), ("reply", "response", True)]),
        legend([(1, "read", "The app asks the cache for the key."),
                (2, "read", "On a miss, the cache itself reads the database."),
                (3, "reply", "The cache stores the value."),
                (4, "reply", "The cache returns the value to the app.")],
               "The app code is simple. It never talks to the database for reads.",
               "You need a cache layer that can read the database. Redis does not do this by itself."),
    ])
    return page("Read-through", "The app talks only to the cache. On a miss, the cache loads the value.", body)


def write_through():
    body = "\n".join([
        actor("app"), actor("cache", "writes through"), actor("db"),
        arc("app", "cache", 1, "write", "up", 55),
        arc("cache", "db", 2, "write", "up", 55, tag="same operation"),
        arc("db", "cache", 3, "reply", "down", 45, dash=True),
        arc("cache", "app", 4, "reply", "down", 45, dash=True),
        key([("write", "write", False), ("reply", "confirmation", True)]),
        legend([(1, "write", "The app writes the new value to the cache."),
                (2, "write", "The cache writes it to the database in the same operation."),
                (3, "reply", "The database confirms."),
                (4, "reply", "Only now does the app get OK. Both copies are written.")],
               "The cache always has the latest data, so reads are fresh.",
               "Each write is slower (two writes). The cache fills with data that nobody reads."),
    ])
    return page("Write-through", "A write goes to the cache and the database before the app gets an answer.", body)


def write_behind():
    body = "\n".join([
        actor("app"), actor("cache", "holds the new value"), actor("db"),
        arc("app", "cache", 1, "write", "up", 55),
        arc("cache", "app", 2, "reply", "down", 45, dash=True, tag="fast"),
        arc("cache", "db", 3, "async", "up", 75, dash=True, tag="later, batch"),
        callout(320, 372, 300, ["Risk window", "Until step 3, the new value is only in the",
                                "cache. If the cache fails now, it is lost."], C["bad"]),
        key([("write", "write", False), ("reply", "response", True), ("async", "background", True)]),
        legend([(1, "write", "The app writes the new value to the cache."),
                (2, "reply", "The app gets OK immediately."),
                (3, "async", "A background worker writes the changed keys to the database later, in batches.")],
               "Very fast writes. Batches decrease the load on the database.",
               "Data loss if the cache fails before the batch. Use it only for data like view counts."),
    ])
    return page("Write-behind (write-back)", "The app gets an answer immediately. The database gets the write later.", body)


def write_around():
    body = "\n".join([
        actor("app"), actor("cache", "skipped on write"), actor("db"),
        arc("app", "db", 1, "write", "down", 110, so=20),
        arc("app", "cache", 2, "delete", "up", 45),
        arc("app", "cache", 3, "read", "up", 95, so=-12, eo=-12, tag="next read: miss"),
        key([("write", "write", False), ("delete", "delete key", False), ("read", "later read", False)]),
        legend([(1, "write", "The app writes only to the database."),
                (2, "delete", "The app deletes the old key from the cache."),
                (3, "read", "The next read is a miss. It loads the new value like cache-aside.")],
               "The cache does not fill with data that nobody reads.",
               "The first read after each write is slow."),
    ])
    return page("Write-around", "A write skips the cache. The next read fills it.", body)


def refresh_ahead():
    body = "\n".join([
        actor("app"), actor("cache", "watches the TTL"), actor("db"),
        arc("app", "cache", 1, "read", "up", 55),
        badge("cache", "HIT", C["good"]),
        arc("cache", "app", 2, "reply", "down", 45, dash=True),
        arc("cache", "db", 3, "async", "up", 55, dash=True, tag="before expiry"),
        arc("db", "cache", 4, "reply", "down", 45, dash=True),
        key([("read", "read", False), ("reply", "response", True), ("async", "background", True)]),
        legend([(1, "read", "The app asks for a hot key. It is a hit."),
                (2, "reply", "The cache returns the value. Its TTL is almost over."),
                (3, "async", "The cache reloads the key in the background, before it expires."),
                (4, "reply", "The new value arrives. The TTL starts again.")],
               "Hot keys never expire for users. This also prevents a cache stampede.",
               "The cache can reload keys that nobody needs any more."),
    ])
    return page("Refresh-ahead", "The cache reloads a hot key before it expires, so users never get a miss.", body)


def update_race():
    """Timeline: two servers update the price, and the cache keeps the old value."""
    cols = {"a": 120, "b": 310, "db": 500, "c": 690}
    names = {"a": ("App server A", ACTOR["app"]), "b": ("App server B", {"stroke": "#EA580C", "fill": "#FFF7ED"}),
             "db": ("Database", ACTOR["db"]), "c": ("Cache", ACTOR["cache"])}
    out = []
    for k, x in cols.items():
        label, a = names[k]
        out.append(f'<rect x="{x-75}" y="100" width="150" height="44" rx="12" fill="{a["fill"]}" stroke="{a["stroke"]}" stroke-width="2.5" filter="url(#shadow)"/>')
        out.append(text(x, 128, label, 15, C["ink"], 700, "middle"))
        out.append(f'<line x1="{x}" y1="144" x2="{x}" y2="440" stroke="{C["line"]}" stroke-width="2" stroke-dasharray="4 6"/>')
    out.append(f'<path d="M{W-60},160 L{W-60},430" stroke="{C["muted"]}" stroke-width="2" marker-end="url(#arr-muted)"/>')
    out.append(text(W - 70, 300, "time", 13, C["muted"], 600, "end"))

    def msg(y, src, dst, num, s, role):
        x1, x2 = cols[src], cols[dst]
        d = 1 if x2 > x1 else -1
        r = [f'<line x1="{x1+d*34}" y1="{y}" x2="{x2-d*8}" y2="{y}" stroke="{C[role]}" stroke-width="3" marker-end="url(#arr-{role})"/>',
             f'<circle cx="{x1+d*22}" cy="{y}" r="12" fill="{C[role]}" stroke="white" stroke-width="2.5"/>',
             text(x1 + d * 22, y + 4.5, str(num), 12, "white", 700, "middle"),
             text((x1 + x2) / 2 + d * 10, y - 9, s, 13, C["ink"], 600, "middle")]
        return "\n".join(r)

    out += [
        msg(185, "a", "db", 1, "price = 10", "read"),
        msg(225, "b", "db", 2, "price = 12", "write"),
        msg(275, "b", "c", 3, "set price = 12", "write"),
        msg(325, "a", "c", 4, "set price = 10 (arrives late)", "read"),
    ]
    out.append(f'<rect x="{cols["db"]-62}" y="372" width="124" height="44" rx="10" fill="#ECFDF5" stroke="{C["good"]}" stroke-width="2"/>')
    out.append(text(cols["db"], 393, "price = 12", 14, C["good"], 700, "middle"))
    out.append(text(cols["db"], 409, "correct", 12, C["good"], 400, "middle"))
    out.append(f'<rect x="{cols["c"]-80}" y="372" width="160" height="44" rx="10" fill="#FEF2F2" stroke="{C["bad"]}" stroke-width="2"/>')
    out.append(text(cols["c"], 393, "price = 10", 14, C["bad"], 700, "middle"))
    out.append(text(cols["c"], 409, "wrong until the TTL ends", 12, C["bad"], 400, "middle"))
    out.append(text(40, H - 28, "Fix: on each write, delete the key. The next read loads price = 12 from the database.",
                    15, C["ink"], 600))
    return page("Why a write deletes the key, and does not update it",
                "Two updates to the cache can arrive in the wrong order. The cache then keeps the old value.",
                "\n".join(out))


PICTURES = {
    "cache-aside.svg": cache_aside,
    "read-through.svg": read_through,
    "write-through.svg": write_through,
    "write-behind.svg": write_behind,
    "write-around.svg": write_around,
    "refresh-ahead.svg": refresh_ahead,
    "update-race.svg": update_race,
}

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in PICTURES.items():
        (out / name).write_text(fn(), encoding="utf-8")
        print("wrote", out / name)
