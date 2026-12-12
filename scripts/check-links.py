#!/usr/bin/env python3
"""Check that all relative links and #section anchors in the notes work.

Usage: python3 scripts/check-links.py
Exit code 1 if a link or an anchor is broken. Files in templates/ are not checked.
Anchors use the GitLab rules: lowercase, punctuation removed, spaces become hyphens.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def slug(heading: str) -> str:
    text = heading.strip().lower().replace("`", "").replace("*", "")
    text = re.sub(r"[^\w\- ]", "", text)
    text = text.replace(" ", "-")
    return re.sub(r"-{2,}", "-", text)


def anchors(md: Path) -> set:
    found, in_code = set(), False
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        elif not in_code and line.startswith("#"):
            found.add(slug(line.lstrip("#")))
    return found


def main() -> int:
    broken = 0
    for md in sorted(ROOT.rglob("*.md")):
        rel = md.relative_to(ROOT)
        if rel.parts[0] in ("templates", ".git"):
            continue
        text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
        text = re.sub(r"`[^`]*`", "", text)
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            path, _, frag = target.partition("#")
            dest = (md.parent / path) if path else md
            if not dest.exists():
                print(f"Broken link:   {rel} -> {target}")
                broken += 1
            elif frag and frag not in anchors(dest):
                print(f"Broken anchor: {rel} -> {target}")
                broken += 1
    print(f"{broken} broken links or anchors")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
