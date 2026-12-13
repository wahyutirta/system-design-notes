"""Pictures for problems/. Each function returns one SVG document."""
from common import C, KIND, key, page, text
from patterns import Canvas


def youtube():
    c = Canvas()
    c.add("up", 100, 170, "user", "Uploader", w=130)
    c.add("view", 100, 580, "user", "Viewer", w=130)
    c.add("lb", 300, 360, "lb", "Load balancer")
    c.add("api", 520, 360, "app", "API servers")
    c.add("mdb", 780, 330, "db", "Metadata DB")
    c.add("cache", 780, 460, "cache", "Redis cache")
    c.add("raw", 370, 150, "db", "S3: raw videos", w=160)
    c.add("q", 590, 150, "queue", "Queue", w=130)
    c.add("wf", 790, 150, "service", "Workflow engine", w=160)
    c.add("tw", 1010, 150, "worker", "Transcode workers", w=170)
    c.add("out", 1010, 340, "db", "S3: video segments", w=170)
    c.add("cdn", 1010, 580, "cdn", "CDN", w=150)
    c.arrow("up", "lb", "read", num=1, label="get upload URL", label_at=0.5)
    c.arrow("up", "raw", "write", num=2, label="multipart upload")
    c.arrow("lb", "api", "read")
    c.arrow("api", "mdb", "read")
    c.arrow("api", "cache", "read")
    c.arrow("raw", "q", "async", num=3, label="event")
    c.arrow("q", "wf", "async")
    c.arrow("wf", "tw", "async", num=4)
    c.arrow("tw", "out", "write")
    c.arrow("wf", "mdb", "write", dash=True, label="update status", label_at=0.5, label_dy=4)
    c.arrow("out", "cdn", "async")
    c.arrow("view", "lb", "read", label="metadata", label_dy=-10)
    c.arrow("view", "cdn", "read", num=5, label="video segments", label_at=0.5)
    c.extra.append(key(60, 660, [("write", "upload", False), ("async", "processing", False), ("read", "read and watch", False)]))
    return page("Design YouTube: architecture",
                "Uploads go directly to storage. A workflow transcodes them. Viewers watch from the CDN.",
                c.svg(), w=1120, h=690)


PICTURES = {"youtube-architecture.svg": youtube}
