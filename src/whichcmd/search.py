"""Score every command for a request: word search over the guides, plus signs of an everyday tool."""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from . import guides, words

WEIGHTS = Path(__file__).with_name("weights.json")
CLUES = ["page", "about_same", "cover", "name", "common", "gnu", "manual", "linux"]


class Bm25:
    """Plain BM25 over short texts, with an index so that a request takes milliseconds."""

    def __init__(self, texts: list[list[str]], k: float = 1.2, b: float = 0.75):
        n = len(texts)
        mean = sum(map(len, texts)) / max(1, n)
        self.at: dict[str, list[tuple[int, float]]] = defaultdict(list)
        for i, t in enumerate(texts):
            for w, c in Counter(t).items():
                self.at[w].append((i, c * (k + 1) / (c + k * (1 - b + b * len(t) / mean))))
        self.idf = {w: math.log(1 + (n - len(v) + 0.5) / (len(v) + 0.5)) for w, v in self.at.items()}

    def __call__(self, ask: list[str]) -> dict[int, float]:
        out: dict[int, float] = defaultdict(float)
        for w in sorted(set(ask)):
            for i, s in self.at.get(w, ()):
                out[i] += s * self.idf[w]
        return out


@dataclass
class Hit:
    command: str
    score: float
    page: dict
    example: list[str] | None
    matched: list[str]
    clues: dict[str, float]


class Finder:
    def __init__(self, pages: list[dict] | None = None, weights: dict[str, float] | None = None):
        self.pages = pages or guides.load()
        self.weights = weights if weights is not None else json.loads(WEIGHTS.read_text())
        seen = guides.mentions(self.pages)
        self.real = [p for p in self.pages if not p["alias"]]
        self.owner = [guides.command(p) for p in self.real]
        # Names such as `make` or `which` are also everyday English, so meeting one in a request says little.
        told = [words.split(p["about"] + " " + " ".join(e[0] for e in p["examples"])) for p in self.real]
        everyday = Counter(w for t in told for w in set(t))
        self.telling = {c for c in self.owner if everyday[words.stem(c.lower())] <= len(self.real) / 200}
        about = [words.split((p["name"] if c in self.telling else "") + " " + p["about"]) for p, c in zip(self.real, self.owner)]
        self.lines = [(i, e) for i, p in enumerate(self.real) for e in p["examples"]]
        said = [words.split(e[0]) for _, e in self.lines]
        whole = [list(a) for a in about]
        for (i, _), t in zip(self.lines, said):
            whole[i] += t
        self.index = {}
        for kind, texts in (("page", whole), ("about", about), ("example", [t + about[i] for (i, _), t in zip(self.lines, said)])):
            if kind == "page":
                self.index[kind] = Bm25(texts)
            else:
                self.index[kind + "_same"] = Bm25([words.grouped(t) for t in texts])
        self.whole = [set(words.grouped(t)) for t in whole]
        self.fixed: dict[str, dict[str, float]] = {}
        for p, c in zip(self.real, self.owner):
            f = self.fixed.setdefault(c, {"common": math.log1p(seen[c]), "gnu": 0.0, "manual": 0.0, "linux": 1.0})
            if p["name"] == c:
                f["gnu"] = float("gnu.org/" in p["url"])
                f["manual"] = float("manned.org" in p["url"] or "man7.org" in p["url"])
            if p["system"] == "common":
                f["linux"] = 0.0

    def clues(self, ask: str) -> tuple[dict[str, dict[str, float]], dict[str, tuple[int, int]], list[str]]:
        """Clue values for every command that shares a word with the request, and its best page and example."""
        bare, hints = words.clean(ask)
        typed = words.split(bare) + [words.stem(h) for h in hints]
        same = words.grouped(typed)
        out: dict[str, dict[str, float]] = defaultdict(lambda: dict.fromkeys(CLUES, 0.0))
        found: dict[int, float] = {}
        for kind, index in self.index.items():
            for i, s in index(same if kind.endswith("_same") else typed).items():
                p = self.lines[i][0] if kind.startswith("example") else i
                c = self.owner[p]
                if kind == "example_same":
                    found[i] = s
                else:
                    out[c][kind] = max(out[c][kind], s)
        # Cover: how much of the request one single example (with the guide's summary) accounts for.
        idf = self.index["example_same"].idf
        full = sum(idf.get(w, 8.0) for w in sorted(set(same))) or 1.0
        best: dict[str, tuple[float, int]] = {}
        met: dict[int, float] = defaultdict(float)
        for w in sorted(set(same)):
            for i, _ in self.index["example_same"].at.get(w, ()):
                met[i] += idf[w] / full
        for i, s in met.items():
            c = self.owner[self.lines[i][0]]
            out[c]["cover"] = max(out[c]["cover"], s)
            best[c] = max(best.get(c, (-1.0, 0)), (s + 0.01 * found[i], -i))
        raw = {w.strip(".,!?:;()").lower() for w in ask.split()}
        for c, f in out.items():
            f.update(self.fixed[c])
            f["name"] = float(c.lower() in raw and c in self.telling)
        return out, {c: (self.lines[-i][0], -i) for c, (_, i) in best.items()}, same

    def __call__(self, ask: str, top: int = 5, keep=None) -> list[Hit]:
        clues, best, same = self.clues(ask)
        score = {c: sum(self.weights[k] * v for k, v in f.items()) for c, f in clues.items() if keep is None or keep(c)}
        hits = []
        for c in sorted(score, key=lambda c: (-score[c], c))[:top]:
            p, e = best.get(c, (self.owner.index(c), None))
            hits.append(Hit(c, score[c], self.real[p], self.lines[e][1] if e is not None else None, sorted(set(same) & self.whole[p]), clues[c]))
        return hits
