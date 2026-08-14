#!/usr/bin/env python3
"""Fail when a local Markdown or HTML asset link points nowhere."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?\[[^]]*\]\(([^)]+)\)")
HTML_LINK = re.compile(r"(?:href|src)=[\"']([^\"']+)[\"']")


def local_targets(path: Path):
    text = path.read_text(encoding="utf-8")
    for target in MARKDOWN_LINK.findall(text) + HTML_LINK.findall(text):
        target = target.strip().strip("<>").split("#", 1)[0]
        if not target or "://" in target or target.startswith(("mailto:", "#")):
            continue
        yield unquote(target)


def main() -> None:
    failures = []
    for markdown in sorted(ROOT.rglob("*.md")):
        if ".git" in markdown.parts:
            continue
        for target in local_targets(markdown):
            resolved = (markdown.parent / target).resolve()
            if not resolved.exists():
                failures.append(f"{markdown.relative_to(ROOT)} -> {target}")
    if failures:
        raise SystemExit("broken local links:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
