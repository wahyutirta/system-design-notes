"""Shared style and drawing helpers for the SVG pictures in images/.

Each picture is a white card: a title, a one-line idea, and the drawing.
The colors have one meaning in all pictures:
blue = read or request, orange = write, purple = background work,
grey dashed = response, red = delete, failure or risk, green = success.
"""
import textwrap

FONT = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

C = {
    "read": "#2563EB",
    "write": "#EA580C",
    "async": "#7C3AED",
    "reply": "#94A3B8",
    "delete": "#DC2626",
    "ink": "#0F172A",
    "muted": "#475569",
    "line": "#E2E8F0",
    "good": "#15803D",
    "bad": "#B91C1C",
}

# One style for each kind of component: border color, fill color, icon.
KIND = {
    "app":      {"stroke": "#2563EB", "fill": "#EFF6FF"},
    "cache":    {"stroke": "#D97706", "fill": "#FFFBEB"},
    "db":       {"stroke": "#059669", "fill": "#ECFDF5"},
    "user":     {"stroke": "#334155", "fill": "#F1F5F9"},
    "lb":       {"stroke": "#4F46E5", "fill": "#EEF2FF"},
    "cdn":      {"stroke": "#0891B2", "fill": "#ECFEFF"},
    "queue":    {"stroke": "#7C3AED", "fill": "#F5F3FF"},
    "worker":   {"stroke": "#DB2777", "fill": "#FDF2F8"},
    "service":  {"stroke": "#0D9488", "fill": "#F0FDFA"},
    "exchange": {"stroke": "#EA580C", "fill": "#FFF7ED"},
    "plain":    {"stroke": "#64748B", "fill": "#F8FAFC"},
}
# Kept for the caching pictures.
ACTOR = {
    "app":   dict(KIND["app"], label="App"),
    "cache": dict(KIND["cache"], label="Cache"),
    "db":    dict(KIND["db"], label="Database"),
}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=14, color=C["ink"], weight=400, anchor="start", halo=False):
    """One line of text. halo=True draws a white outline, so the text stays readable over lines."""
    h = ' stroke="white" stroke-width="5" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{h}>{esc(s)}</text>')


def lines(x, y, s, width, size=14, color=C["ink"], weight=400, step=18):
    """Wrapped text. Returns (svg, number of lines)."""
    parts = textwrap.wrap(s, width) or [""]
    return "\n".join(text(x, y + step * i, p, size, color, weight) for i, p in enumerate(parts)), len(parts)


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


def page(title, idea, body, w=1000, h=500):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">
<title>{esc(title)}</title>
{defs()}
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="#FFFFFF" stroke="{C['line']}" stroke-width="2"/>
<rect x="1" y="1" width="{w-2}" height="78" rx="18" fill="#F8FAFC"/>
<rect x="1" y="60" width="{w-2}" height="20" fill="#F8FAFC"/>
<line x1="1" y1="79" x2="{w-1}" y2="79" stroke="{C['line']}" stroke-width="2"/>
{text(40, 40, title, 24, C['ink'], 800)}
{text(40, 64, idea, 15, C['muted'])}
{body}
</svg>
"""


# ---------- icons ----------

def icon(kind, cx, cy):
    s = KIND.get(kind, KIND["plain"])["stroke"]
    if kind == "app":
        return (f'<rect x="{cx-18}" y="{cy-13}" width="36" height="26" rx="4" fill="white" stroke="{s}" stroke-width="2"/>'
                f'<line x1="{cx-18}" y1="{cy-5}" x2="{cx+18}" y2="{cy-5}" stroke="{s}" stroke-width="2"/>'
                f'<circle cx="{cx-13}" cy="{cy-9}" r="1.6" fill="{s}"/><circle cx="{cx-8}" cy="{cy-9}" r="1.6" fill="{s}"/>')
    if kind == "cache":
        return (f'<path d="M{cx+3},{cy-16} L{cx-9},{cy+2} L{cx-1},{cy+2} L{cx-4},{cy+15} L{cx+9},{cy-4} '
                f'L{cx+1},{cy-4} z" fill="{s}"/>')
    if kind == "db":
        return (f'<ellipse cx="{cx}" cy="{cy-10}" rx="16" ry="5" fill="white" stroke="{s}" stroke-width="2"/>'
                f'<path d="M{cx-16},{cy-10} L{cx-16},{cy+10} A16,5 0 0 0 {cx+16},{cy+10} L{cx+16},{cy-10}" '
                f'fill="white" stroke="{s}" stroke-width="2"/>'
                f'<path d="M{cx-16},{cy} A16,5 0 0 0 {cx+16},{cy}" fill="none" stroke="{s}" stroke-width="1.5"/>')
    if kind == "user":
        return (f'<circle cx="{cx}" cy="{cy-6}" r="6.5" fill="{s}"/>'
                f'<path d="M{cx-12},{cy+14} a12,11 0 0 1 24,0 z" fill="{s}"/>')
    if kind == "lb":
        out = [f'<circle cx="{cx-13}" cy="{cy}" r="4" fill="{s}"/>']
        for dy in (-11, 0, 11):
            out.append(f'<line x1="{cx-9}" y1="{cy}" x2="{cx+10}" y2="{cy+dy}" stroke="{s}" stroke-width="2.2"/>'
                       f'<circle cx="{cx+13}" cy="{cy+dy}" r="3.2" fill="{s}"/>')
        return "".join(out)
    if kind == "cdn":
        return (f'<circle cx="{cx}" cy="{cy}" r="13" fill="white" stroke="{s}" stroke-width="2"/>'
                f'<ellipse cx="{cx}" cy="{cy}" rx="5.5" ry="13" fill="none" stroke="{s}" stroke-width="1.6"/>'
                f'<line x1="{cx-13}" y1="{cy}" x2="{cx+13}" y2="{cy}" stroke="{s}" stroke-width="1.6"/>')
    if kind == "queue":
        return "".join(f'<rect x="{cx-19+i*10}" y="{cy-9}" width="8" height="18" rx="2" fill="{s}" '
                       f'opacity="{0.45+i*0.18:.2f}"/>' for i in range(4))
    if kind == "worker":
        out = [f'<circle cx="{cx}" cy="{cy}" r="10" fill="white" stroke="{s}" stroke-width="3"/>',
               f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{s}"/>']
        for ax, ay in ((0, -1), (0, 1), (1, 0), (-1, 0), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)):
            out.append(f'<line x1="{cx+ax*10:.1f}" y1="{cy+ay*10:.1f}" x2="{cx+ax*15:.1f}" y2="{cy+ay*15:.1f}" '
                       f'stroke="{s}" stroke-width="3.5" stroke-linecap="round"/>')
        return "".join(out)
    if kind == "service":
        return "".join(f'<rect x="{cx-17}" y="{cy-13+i*9}" width="34" height="7" rx="3" fill="{s}" '
                       f'opacity="{1-i*0.25:.2f}"/>' for i in range(3))
    if kind == "exchange":
        return (f'<path d="M{cx-16},{cy} L{cx-3},{cy} M{cx-3},{cy} L{cx+12},{cy-10} M{cx-3},{cy} L{cx+12},{cy+10}" '
                f'stroke="{s}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                f'<circle cx="{cx-3}" cy="{cy}" r="3.5" fill="{s}"/>')
    return ""


# ---------- boxes and arrows ----------

class Box:
    def __init__(self, cx, cy, w, h):
        self.cx, self.cy, self.w, self.h = cx, cy, w, h

    def edge_point(self, tx, ty, pad=4):
        """Where the line from the center toward (tx, ty) leaves the box."""
        dx, dy = tx - self.cx, ty - self.cy
        if dx == 0 and dy == 0:
            return self.cx, self.cy
        sx = (self.w / 2 + pad) / abs(dx) if dx else float("inf")
        sy = (self.h / 2 + pad) / abs(dy) if dy else float("inf")
        s = min(sx, sy)
        return self.cx + dx * s, self.cy + dy * s


def node(cx, cy, kind, label, sub=None, w=150, h=86, stroke=None, fill=None, dashed=False):
    """A component: rounded box, icon, label and an optional small line under the label."""
    k = KIND.get(kind, KIND["plain"])
    st, fi = stroke or k["stroke"], fill or k["fill"]
    dash = ' stroke-dasharray="6 5"' if dashed else ""
    top = cy - h / 2
    out = [f'<rect x="{cx-w/2}" y="{top}" width="{w}" height="{h}" rx="14" fill="{fi}" stroke="{st}" '
           f'stroke-width="2.5"{dash} filter="url(#shadow)"/>']
    has_icon = kind in KIND and kind != "plain"
    if has_icon:
        out.append(icon(kind, cx, top + 24))
        ly = top + 58 if sub else top + 62
    else:
        ly = cy + (0 if sub else 6)
    out.append(text(cx, ly, label, 16, C["ink"], 700, "middle"))
    if sub:
        out.append(text(cx, ly + 17, sub, 12, C["muted"], 400, "middle"))
    return "\n".join(out), Box(cx, cy, w, h)


def num_badge(x, y, n, color, r=13):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="white" stroke-width="3"/>'
            + text(x, y + 4.8, str(n), 13, "white", 700, "middle"))


def pill(x, y, s, color, size=12, filled=False, anchor="middle"):
    w = 7.4 * len(s) * size / 12 + 18
    x0 = x - w / 2 if anchor == "middle" else x
    fill, tc = (color, "white") if filled else ("white", color)
    return (f'<rect x="{x0:.1f}" y="{y-11}" width="{w:.1f}" height="22" rx="11" fill="{fill}" stroke="{color}" stroke-width="1.5"/>'
            + text(x0 + w / 2, y + 4.3, s, size, tc, 700, "middle"))


def connect(a, b, role="read", num=None, label=None, curve=0, dash=False, label_at=0.5, label_dy=-14,
            pad=4, width=3):
    """An arrow from box a to box b. curve bends it (pixels, + is to the left of the direction)."""
    ax, ay, bx, by = a.cx, a.cy, b.cx, b.cy
    mx, my = (ax + bx) / 2, (ay + by) / 2
    dx, dy = bx - ax, by - ay
    ln = (dx * dx + dy * dy) ** 0.5 or 1
    px, py = -dy / ln, dx / ln
    ctrl = (mx + px * curve * 2, my + py * curve * 2)
    sx, sy = a.edge_point(*ctrl, pad=pad) if curve else a.edge_point(bx, by, pad=pad)
    ex, ey = b.edge_point(*ctrl, pad=pad + 2) if curve else b.edge_point(ax, ay, pad=pad + 2)
    color = C[role]
    dash_attr = ' stroke-dasharray="7 6"' if dash else ""
    if curve:
        d = f"M{sx:.1f},{sy:.1f} Q{ctrl[0]:.1f},{ctrl[1]:.1f} {ex:.1f},{ey:.1f}"
        t = label_at
        qx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * ctrl[0] + t * t * ex
        qy = (1 - t) ** 2 * sy + 2 * (1 - t) * t * ctrl[1] + t * t * ey
    else:
        d = f"M{sx:.1f},{sy:.1f} L{ex:.1f},{ey:.1f}"
        qx, qy = sx + (ex - sx) * label_at, sy + (ey - sy) * label_at
    out = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{dash_attr} '
           f'stroke-linecap="round" marker-end="url(#arr-{role})"/>']
    if num is not None:
        out.append(num_badge(qx, qy, num, color))
        if label:
            out.append(text(qx, qy - 20, label, 13, color if role != "reply" else C["muted"], 600, "middle", halo=True))
    elif label:
        out.append(text(qx, qy + label_dy, label, 13, color if role != "reply" else C["muted"], 600, "middle", halo=True))
    return "\n".join(out)


def legend(x0, y0, steps=(), good=None, bad=None, width=38, title="STEPS", divider_bottom=None):
    """Numbered steps, then GOOD and WATCH OUT, in a column."""
    out = []
    if divider_bottom:
        out.append(f'<line x1="{x0-25}" y1="{y0-13}" x2="{x0-25}" y2="{divider_bottom}" stroke="{C["line"]}" stroke-width="2"/>')
    y = y0
    if steps:
        out.append(text(x0, y, title, 12, C["muted"], 700))
        y += 28
        for num, role, s in steps:
            out.append(f'<circle cx="{x0+11}" cy="{y-5}" r="11" fill="{C[role]}"/>')
            out.append(text(x0 + 11, y, str(num), 12, "white", 700, "middle"))
            svg, n = lines(x0 + 32, y, s, width)
            out.append(svg)
            y += 18 * n + 12
        y += 8
    for label, color, s in (("GOOD", C["good"], good), ("WATCH OUT", C["bad"], bad)):
        if not s:
            continue
        out.append(text(x0, y, label, 12, color, 700))
        svg, n = lines(x0, y + 19, s, width + 4)
        out.append(svg)
        y += 19 + 18 * n + 14
    return "\n".join(out)


def key(x, y, items):
    """Arrow color key: items are (role, label, dashed)."""
    out = []
    for role, label, dash in items:
        dash_attr = ' stroke-dasharray="7 6"' if dash else ""
        out.append(f'<line x1="{x}" y1="{y}" x2="{x+34}" y2="{y}" stroke="{C[role]}" stroke-width="3"{dash_attr} '
                   f'marker-end="url(#arr-{role})"/>')
        out.append(text(x + 44, y + 5, label, 13, C["muted"]))
        x += 54 + 7.2 * len(label) + 22
    return "\n".join(out)


def callout(x, y, w, title, body, color, width_chars=None):
    width_chars = width_chars or int((w - 24) / 7.3)
    svg, n = lines(x + 14, y + 44, body, width_chars, 13, C["ink"])
    h = 18 * n + 50
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="white" stroke="{color}" stroke-width="1.8" '
            f'stroke-dasharray="6 4"/>' + text(x + 14, y + 24, title, 13, color, 700) + svg)


# ---------- timelines (who sends what, in time order) ----------

class Timeline:
    """Actors in columns, time going down. Add messages and notes in order, then render()."""

    def __init__(self, actors, x_left, x_right, top=104, card_w=150):
        self.actors = actors  # list of (key, label, kind)
        n = len(actors)
        step = (x_right - x_left) / (n - 1) if n > 1 else 0
        self.x = {k: x_left + i * step for i, (k, _, _) in enumerate(actors)}
        self.top, self.card_w = top, card_w
        self.y = top + 44 + 36
        self.items = []
        self.under = []  # drawn under the lifelines' items (bands)

    def gap(self, dy):
        self.y += dy

    def msg(self, src, dst, label, role="read", num=None, dash=False, gap=50):
        x1, x2 = self.x[src], self.x[dst]
        d = 1 if x2 > x1 else -1
        start = x1 + d * (30 if num is not None else 8)
        dash_attr = ' stroke-dasharray="7 6"' if dash else ""
        self.items.append(f'<line x1="{start}" y1="{self.y}" x2="{x2-d*9}" y2="{self.y}" stroke="{C[role]}" '
                          f'stroke-width="3"{dash_attr} marker-end="url(#arr-{role})"/>')
        if num is not None:
            self.items.append(num_badge(x1 + d * 16, self.y, num, C[role], r=12))
        tc = C["muted"] if role == "reply" else C["ink"]
        self.items.append(text((start + x2 - d * 9) / 2, self.y - 9, label, 13, tc, 600, "middle", halo=True))
        self.y += gap

    def note(self, keys, label, color=None, fill="#F8FAFC", gap=48, bold=False):
        xs = [self.x[k] for k in keys]
        half = max(85, 3.8 * len(label) + 16)
        x0, x1 = min(xs) - half, max(xs) + half
        color = color or C["muted"]
        self.items.append(f'<rect x="{x0}" y="{self.y-15}" width="{x1-x0}" height="30" rx="9" fill="{fill}" '
                          f'stroke="{color}" stroke-width="1.5"/>')
        self.items.append(text((x0 + x1) / 2, self.y + 5, label, 13, color, 700 if bold else 600, "middle"))
        self.y += gap

    def crash(self, k, label, gap=48):
        x = self.x[k]
        self.items.append(f'<circle cx="{x}" cy="{self.y}" r="14" fill="#FEF2F2" stroke="{C["bad"]}" stroke-width="2"/>'
                          f'<path d="M{x-6},{self.y-6} L{x+6},{self.y+6} M{x+6},{self.y-6} L{x-6},{self.y+6}" '
                          f'stroke="{C["bad"]}" stroke-width="3" stroke-linecap="round"/>')
        self.items.append(text(x + 22, self.y + 5, label, 13, C["bad"], 700))
        self.y += gap

    def band(self, k, y1, y2, label, color, side="right"):
        """A shaded bar on one lifeline between two times, with a label."""
        x = self.x[k]
        self.under.append(f'<rect x="{x-9}" y="{y1}" width="18" height="{y2-y1}" rx="6" fill="{color}" opacity="0.18" '
                          f'stroke="{color}" stroke-width="1.5"/>')
        lx = x + 18 if side == "right" else x - 18
        anchor = "start" if side == "right" else "end"
        mid = (y1 + y2) / 2
        for i, part in enumerate(label.split("\n")):
            self.under.append(text(lx, mid + 5 + 17 * i - 8 * (label.count("\n")), part, 13, color, 700, anchor, halo=True))

    def render(self, end=None):
        end = end or self.y
        out = []
        for k, label, kind in self.actors:
            x = self.x[k]
            out.append(f'<line x1="{x}" y1="{self.top+44}" x2="{x}" y2="{end}" stroke="#CBD5E1" stroke-width="2" '
                       f'stroke-dasharray="4 6"/>')
        out += self.under + self.items
        for k, label, kind in self.actors:
            x = self.x[k]
            st = KIND.get(kind, KIND["plain"])
            w = self.card_w
            out.append(f'<rect x="{x-w/2}" y="{self.top}" width="{w}" height="44" rx="12" fill="{st["fill"]}" '
                       f'stroke="{st["stroke"]}" stroke-width="2.5" filter="url(#shadow)"/>')
            out.append(text(x, self.top + 27, label, 15, C["ink"], 700, "middle"))
        return "\n".join(out)


# ---------- decision trees ----------

def decision(questions, final, x_q=260, x_r=720, top=110, q_w=380, r_w=330, step=96):
    """A chain of yes/no questions.

    questions: list of (question, branch_label, result, result_role). The branch goes right to the result.
    The other answer goes down to the next question. final: (label, role) at the bottom.
    Returns (svg, height_used).
    """
    out = []
    y = top + 32
    for i, (q, branch, result, role) in enumerate(questions):
        out.append(f'<rect x="{x_q-q_w/2}" y="{y-28}" width="{q_w}" height="56" rx="12" fill="#F8FAFC" '
                   f'stroke="#64748B" stroke-width="2" filter="url(#shadow)"/>')
        out.append(num_badge(x_q - q_w / 2, y - 28, i + 1, "#64748B", r=12))
        parts = textwrap.wrap(q, 46)
        for j, p in enumerate(parts):
            out.append(text(x_q, y + 5 + 17 * j - 8.5 * (len(parts) - 1), p, 14, C["ink"], 600, "middle"))
        color = C[role]
        out.append(f'<line x1="{x_q+q_w/2+4}" y1="{y}" x2="{x_r-r_w/2-8}" y2="{y}" stroke="{color}" stroke-width="3" '
                   f'marker-end="url(#arr-{role})"/>')
        out.append(text((x_q + q_w / 2 + x_r - r_w / 2) / 2, y - 8, branch, 13, color, 700, "middle", halo=True))
        out.append(f'<rect x="{x_r-r_w/2}" y="{y-22}" width="{r_w}" height="44" rx="12" fill="white" stroke="{color}" '
                   f'stroke-width="2.5"/>')
        out.append(text(x_r, y + 5, result, 14, color, 700, "middle"))
        other = "No" if branch.lower().startswith("yes") else "Yes"
        out.append(f'<line x1="{x_q}" y1="{y+30}" x2="{x_q}" y2="{y+step-34}" stroke="#64748B" stroke-width="2.5" '
                   f'marker-end="url(#arr-muted)"/>')
        out.append(text(x_q + 10, y + step / 2 + 4, other, 13, C["muted"], 700))
        y += step
    label, role = final
    out.append(f'<rect x="{x_q-q_w/2}" y="{y-24}" width="{q_w}" height="48" rx="12" fill="white" stroke="{C[role]}" '
               f'stroke-width="2.5"/>')
    out.append(text(x_q, y + 5, label, 14, C[role], 700, "middle"))
    return "\n".join(out), y + 40
