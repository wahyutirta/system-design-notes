#!/usr/bin/env python3
"""Build the SVG pictures in images/ from the scripts in scripts/pictures/.

Usage: python3 scripts/make-pictures.py [folder ...]
Folders: patterns, concepts, technologies, problems. Without a folder, build all.
The caching pictures have their own script: scripts/make-caching-pictures.py.
"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "pictures"))

FOLDERS = ["patterns", "concepts", "technologies", "problems"]


def main():
    wanted = sys.argv[1:] or FOLDERS
    for folder in wanted:
        try:
            module = importlib.import_module(folder)
        except ModuleNotFoundError:
            continue
        out = ROOT / "images" / folder
        out.mkdir(parents=True, exist_ok=True)
        for name, build in module.PICTURES.items():
            (out / name).write_text(build(), encoding="utf-8")
            print("wrote", (out / name).relative_to(ROOT))


if __name__ == "__main__":
    main()
