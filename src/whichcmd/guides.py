"""Read tldr pages into one small list, and count how often each command is used in other guides."""
from __future__ import annotations

import gzip
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

PACKED = Path(__file__).with_name("guides.json.gz")
SYSTEMS = ("common", "linux")
URL = re.compile(r"More information: <([^>]+)>")
SLOT = re.compile(r"\{\{(.*?)\}\}")
OPTION = re.compile(r"\[([^|\[\]]+)\|([^|\[\]]+)\]")


def plain(command: str) -> str:
    """`ls {{[-a|--all]}}` becomes `ls --all`, and `{{path/to/file}}` loses its braces."""
    return SLOT.sub(lambda m: OPTION.sub(lambda o: o[2], m[1]), command)


def page(text: str, system: str) -> dict | None:
    lines = [x.strip() for x in text.split("\n") if x.strip()]
    if not lines or not lines[0].startswith("# "):
        return None
    about = [x[2:] for x in lines if x.startswith("> ")]
    url = next((m[1] for x in about if (m := URL.search(x))), "")
    alias = next((m[1] for x in about if (m := re.search(r"alias of `([^`]+)`", x))), "")
    examples, said = [], ""
    for x in lines[1:]:
        if x.startswith("- "):
            said = x[2:].rstrip(":")
        elif x.startswith("`") and said:
            examples.append([re.sub(r"\[(\w+)\]", r"\1", said), plain(x.strip("`"))])
            said = ""
    return {"name": lines[0][2:], "system": system, "about": " ".join(x for x in about if "More information:" not in x and "See also:" not in x),
            "url": url, "alias": alias, "examples": [] if alias else examples}


def pack(source: Path, target: Path = PACKED) -> int:
    pages = []
    with zipfile.ZipFile(source) as z:
        for name in sorted(z.namelist()):
            system = name.split("/")[0]
            if system in SYSTEMS and name.endswith(".md") and (p := page(z.read(name).decode("utf-8"), system)):
                pages.append(p)
    target.write_bytes(gzip.compress(json.dumps(pages, ensure_ascii=False, separators=(",", ":")).encode(), mtime=0))
    return len(pages)


def load(path: Path = PACKED) -> list[dict]:
    return json.loads(gzip.decompress(path.read_bytes()))


def command(p: dict) -> str:
    """The word you type first: `git commit` belongs to `git`."""
    return p["name"].split()[0]


def mentions(pages: list[dict]) -> Counter:
    """How many guides of other commands run this command. A sign of a common tool."""
    names = {command(p) for p in pages}
    count: Counter = Counter()
    for p in pages:
        used = set()
        for _, line in p["examples"]:
            for piece in re.split(r"(?:^|\s)(?:\||;|&&|\|\|)\s|\$\(", line):
                words = [w for w in piece.split() if w != "sudo"]
                if words and words[0] in names and words[0] not in ("tldr", "command"):
                    used.add(words[0])
        for c in used - {command(p)}:
            count[c] += 1
    return count
