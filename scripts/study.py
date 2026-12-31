"""Fit the clue weights on the development commands, or score the set-aside commands.

    uv run python scripts/study.py fit     fits, cross-checks by command, writes weights.json and study/dev.json
    uv run python scripts/study.py test    scores the set-aside commands once, writes study/test.json
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from whichcmd import guides, pairs, search

ROOT = Path(__file__).resolve().parent.parent
K = search.CLUES
WORDY = 3  # the first three clues are word scores; the rest are fixed facts about the command


def gather(finder, part):
    asks = pairs.read(ROOT / "data", set(finder.fixed))
    rows = []
    for c in (c for c in asks if pairs.part(c) == part):
        for ask in asks[c]:
            clues = finder.clues(ask)[0]
            names = sorted(clues)
            x = np.array([[clues[n][k] for k in K] for n in names]) if names else np.zeros((1, len(K)))
            rows.append((c, names, x, names.index(c) if c in clues else -1, ask))
    return rows


def fit(rows, scale, l2=0.005, steps=150):
    """Softmax regression: raise the right command above the others. Every command counts the same."""
    count = {}
    for r in rows:
        count[r[0]] = count.get(r[0], 0) + 1
    rows = [r for r in rows if r[3] >= 0]
    q = np.array([1 / count[r[0]] for r in rows])
    q /= q.sum()
    xs, starts = [], [0]
    for _, _, x, right, _ in rows:
        keep = {i for k in range(WORDY) for i in np.argsort(-x[:, k], kind="stable")[:80].tolist()} - {right}
        xs.append(x[[right, *sorted(keep)]] / scale)
        starts.append(starts[-1] + len(xs[-1]))
    a, starts = np.vstack(xs), np.array(starts[:-1])
    size = np.diff(np.append(starts, len(a)))
    w, v, s = np.zeros(len(K)), np.zeros(len(K)), np.zeros(len(K))
    for t in range(1, steps + 1):
        z = a @ w
        p = np.exp(z - np.repeat(np.maximum.reduceat(z, starts), size))
        p /= np.repeat(np.add.reduceat(p, starts), size)
        g = l2 * w + (p * np.repeat(q, size)) @ a - q @ a[starts]
        v, s = 0.9 * v + 0.1 * g, 0.99 * s + 0.01 * g * g
        w -= 0.05 * (v / (1 - 0.9**t)) / (np.sqrt(s / (1 - 0.99**t)) + 1e-8)
    return w / scale


def ranks(rows, score):
    """Place of the right command for each request. Ties count against us. 9999 means it was not found."""
    out = []
    for c, names, x, right, _ in rows:
        s = score(names, x)
        out.append((c, int((s >= s[right]).sum()) if right >= 0 and np.isfinite(s[right]) else 9999))
    return out


def table(placed):
    by = {}
    for c, r in placed:
        by.setdefault(c, []).append(r)
    each = {k: np.array([np.mean([r <= k for r in v]) for v in by.values()]) for k in (1, 3, 5, 10)}
    return {f"top{k}": round(float(v.mean()), 4) for k, v in each.items()}, each


def methods(weights):
    """The simple rules to beat, then whichcmd."""
    page, manual = K.index("page"), [K.index("gnu"), K.index("manual")]
    return {
        "word search": lambda n, x: x[:, page],
        "word search, only commands with a GNU or Linux manual page": lambda n, x: np.where(x[:, manual].max(axis=1) > 0, x[:, page], -np.inf),
        "whichcmd": lambda n, x: x @ weights,
    }


def gap(a, b, seed=1):
    """Lead in points with a 95% interval from drawing the commands again 5,000 times."""
    d = a - b
    draws = d[np.random.default_rng(seed).integers(0, len(d), (5000, len(d)))].mean(axis=1)
    return [round(float(v), 4) for v in (d.mean(), *np.quantile(draws, [0.025, 0.975]))]


def report(rows, how):
    result, each = {}, {}
    for name, placed in how.items():
        result[name], each[name] = table(placed)
        print(f"{name:60}", result[name])
    lead = {n: {f"top{k}": gap(each["whichcmd"][k], each[n][k]) for k in (1, 5)} for n in how if n != "whichcmd"}
    print(json.dumps(lead, indent=1))
    return {"commands": len({r[0] for r in rows}), "requests": len(rows), "shown": result, "lead": lead}


def main(part):
    finder = search.Finder(weights=dict.fromkeys(K, 0.0) if part == "fit" else None)
    rows = gather(finder, "dev" if part == "fit" else "test")
    if part == "fit":
        scale = np.std(np.vstack([r[2] for r in rows]), axis=0) + 1e-9
        names = sorted({r[0] for r in rows})
        fold = {c: i % 7 for i, c in enumerate(np.random.default_rng(0).permutation(names))}
        placed = {id(r): None for r in rows}
        for f in range(7):
            w = fit([r for r in rows if fold[r[0]] != f], scale)
            held = [r for r in rows if fold[r[0]] == f]
            for r, p in zip(held, ranks(held, lambda n, x: x @ w)):
                placed[id(r)] = p
        how = {n: ranks(rows, m) for n, m in methods(np.zeros(len(K))).items()} | {"whichcmd": [placed[id(r)] for r in rows]}
        out = report(rows, how)
        weights = {k: round(float(v), 4) for k, v in zip(K, fit(rows, scale))}
        search.WEIGHTS.write_text(json.dumps(weights, indent=1) + "\n")
        print(weights)
        (ROOT / "study/dev.json").write_text(json.dumps(out, indent=1) + "\n")
        return
    how = {n: ranks(rows, m) for n, m in methods(np.array([finder.weights[k] for k in K])).items()}
    out = report(rows, how)
    out["frozen"] = {f: hashlib.sha256((ROOT / "src/whichcmd" / f).read_bytes()).hexdigest() for f in ("words.py", "guides.py", "search.py", "pairs.py", "weights.json", "guides.json.gz")}
    by = {}
    for c, r in how["whichcmd"]:
        by.setdefault(c, []).append(r)
    out["by_command"] = {c: {"requests": len(v), "first": sum(r == 1 for r in v), "in_top_five": sum(r <= 5 for r in v)} for c, v in by.items()}
    (ROOT / "study/test.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
