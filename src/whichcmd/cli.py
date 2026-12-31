from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

from .search import Finder, Hit

ROOT = Path(__file__).resolve().parent.parent.parent
# Requests written for the demo, each with the answer its author had in mind. The last two are known misses.
DEMO = [("count the lines in a file", "wc"), ("kill a process by name", "pkill"), ("unzip a .tar.gz file", "tar"), ("rename a file", "mv"),
        ("list usb devices", "lsusb"), ("check how much disk space is left", "df"), ("make a file executable", "chmod"), ("resize a photo", "magick")]


def is_weak(hits: list[Hit]) -> bool:
    """True when the best answer's example covers less than half of the request."""
    return not hits or hits[0].clues["cover"] < 0.5


def show(hits: list[Hit]) -> None:
    for n, h in enumerate(hits, 1):
        here = "" if shutil.which(h.command) else "  (not found on this computer)"
        print(f"{n}. {h.page['name']}{here}\n   {h.page['about']}")
        if h.example:
            print(f"   {h.example[0]}:\n     {h.example[1]}")
    if not hits:
        print("Nothing in the guides matches those words. Try others.")
    elif is_weak(hits):
        print("\nWeak match: the guides cover less than half of what you asked. Check before you run anything.")


def demo() -> int:
    from .page import page
    began = time.perf_counter()
    find = Finder()
    ready = time.perf_counter() - began
    shown, spent = [], 0.0
    for ask, meant in DEMO:
        began = time.perf_counter()
        hits = find(ask, 50)
        spent += time.perf_counter() - began
        place = next((i for i, h in enumerate(hits, 1) if h.command == meant), None)
        shown.append((ask, meant, place, hits[:4]))
        print(f"{ask:36} -> {hits[0].command:8} {'right' if place == 1 else f'wrong, wanted {meant}'}")
    out = ROOT / "demo/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page(shown, json.loads((ROOT / "study/test.json").read_text()), len(set(find.owner))), encoding="utf-8")
    print(f"\nRead the guides in {ready:.1f} s, then {1000 * spent / len(DEMO):.0f} ms for each request.\nWrote {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["demo"]:
        return demo()
    ap = argparse.ArgumentParser(prog="whichcmd", description="Say what you want to do, get the command that does it. 'whichcmd demo' runs the demo.")
    ap.add_argument("request", nargs="+", help="what you want to do, in plain words")
    ap.add_argument("-n", "--top", type=int, default=3, help="how many commands to show (default 3)")
    ap.add_argument("--installed", action="store_true", help="only commands found on this computer")
    ap.add_argument("--json", action="store_true", help="print JSON")
    a = ap.parse_args(argv)
    if a.top < 1:
        ap.error("--top must be 1 or more")
    hits = Finder()(" ".join(a.request), a.top, (lambda c: shutil.which(c) is not None) if a.installed else None)
    if a.json:
        print(json.dumps([{"command": h.command, "guide": h.page["name"], "about": h.page["about"], "example": h.example, "score": round(h.score, 3),
                           "weak": h.clues["cover"] < 0.5} for h in hits], ensure_ascii=False, indent=1))
    else:
        show(hits)
    return 0 if hits else 1
