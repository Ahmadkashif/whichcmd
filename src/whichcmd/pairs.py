"""Read the NL2Bash test set: requests people wrote, and the command each one was answered with."""
from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path

CAP = 10  # requests kept for each command, so that `find` does not decide the score
FIRST = re.compile(r"\s*(?:sudo\s+)?([a-zA-Z][\w.+-]*)(?=\s|$)")
SEVERAL = re.compile(r"[|;`&\n]|\$\(|<\(|-exec|-ok|\bxargs\b")


def part(command: str) -> str:
    """Half of the commands are set aside for the final score. A hash of the name decides."""
    return "test" if hashlib.sha256(f"whichcmd:{command}".encode()).digest()[0] % 2 else "dev"


def read(folder: Path, known: set[str]) -> dict[str, list[str]]:
    """Requests by command: only answers that run one single command which has a guide."""
    asks = (folder / "all.nl").read_text(encoding="utf-8").split("\n")
    answers = (folder / "all.cm").read_text(encoding="utf-8").split("\n")
    if len(asks) != len(answers):
        raise ValueError("all.nl and all.cm do not have the same number of lines")
    found: dict[str, set[str]] = defaultdict(set)
    for ask, answer in zip(asks, answers):
        m = FIRST.match(answer)
        if ask.strip() and m and m[1] in known and not SEVERAL.search(answer):
            found[m[1]].add(ask.strip())
    order = lambda s: hashlib.sha256(s.encode()).digest()
    return {c: sorted(v, key=order)[:CAP] for c, v in sorted(found.items())}
