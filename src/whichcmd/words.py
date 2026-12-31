"""Turn a sentence into the words worth matching."""
from __future__ import annotations

import re
from functools import cache

STOP = set("a an the of to in on at for from by with and or as is are be been it its this that these those there their them they i we you your "
           "which what how do does can will would should all any each some no not into onto using use used via within than then so if when where who "
           "one e g etc eg ie also only given specific specified between".split())
SAME = [
    "directory folder dir directories subdirectory subfolder", "remove delete erase rid", "print display show output view see", "find search locate look lookup",
    "rename renames", "link symlink symlinks shortcut", "extract unpack unzip decompress uncompress expand", "compress zip pack", "process task pid processes",
    "owner ownership", "group groups", "permission permissions mode", "copy duplicate", "download fetch retrieve", "run execute launch start",
    "stop kill terminate end quit", "machine computer host system server", "line lines row rows", "column field columns", "sort order", "current present my me own", "every periodically regularly repeatedly interval", "username whoami", "shutdown poweroff",
    "install setup", "checksum digest hash sum", "schedule cron", "size usage", "count number total", "change modify set alter edit", "text string",
    "wait pause delay sleep", "reverse backwards", "archive tarball", "manual man documentation help", "terminal screen console", "variable variables",
    "address ip", "picture image photo", "song audio music", "movie video film", "website site webpage url page", "package packages app application program software",
    "join merge combine concatenate", "split divide", "drive disk partition", "empty blank", "duplicate repeated unique", "convert transform", "username user",
    "synchronize sync mirror", "live follow grow growing appended monitor", "create make new generate", "large big huge", "free available left remaining", "compare difference diff differ", "resize scale", "user account", "computer remote", "background detached",
]
GROUP: dict[str, str] = {}
KINDS = {"gz": "gzip", "tgz": "tar gzip", "bz2": "bzip2", "xz": "xz", "zip": "zip", "tar": "tar", "7z": "7z", "rar": "rar", "json": "json", "csv": "csv",
         "pdf": "pdf", "png": "png image", "jpg": "jpeg image", "jpeg": "jpeg image", "mp3": "audio", "mp4": "video", "wav": "audio", "py": "python", "php": "php",
         "git": "git", "sql": "sql", "xml": "xml", "html": "html", "deb": "deb", "rpm": "rpm", "iso": "iso"}
PHRASES = {"turn off the computer": "shutdown", "turn off": "disable shutdown", "shut down": "shutdown", "log in": "login", "real time": "live", "real-time": "live", "at the same time": "parallel", "who am i": "current username"}
QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”|(?<![A-Za-z])'[^']*'|`[^`]*`")
NAMELIKE = re.compile(r"\S*[/\\$@{}<>=*~]\S*|\b\S+\.[A-Za-z][A-Za-z0-9]{0,5}\b|\b\S*\d\S*\b")
WORD = re.compile(r"[a-z][a-z0-9+-]*[a-z0-9+]|[a-z]")


@cache
def stem(w: str) -> str:
    """A light stemmer: plurals, -ing and -ed. Enough for short sentences about commands."""
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 4 and w.endswith(("sses", "shes", "ches", "xes")):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    for end in ("ing", "ed"):
        if w.endswith(end) and len(w) - len(end) >= 3 and re.search("[aeiouy]", w[: -len(end)]):
            w = w[: -len(end)]
            if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "lsz":
                w = w[:-1]
            break
    return w[:-1] if len(w) > 3 and w.endswith("e") else w


for _line in SAME:
    _all = [stem(x) for x in _line.split()]
    for _x in _all:
        GROUP.setdefault(_x, _all[0])


def split(text: str) -> list[str]:
    out = []
    for w in WORD.findall(text.lower()):
        for piece in [w, *w.split("-")] if "-" in w else [w]:
            if piece and piece not in STOP:
                out.append(stem(piece))
    return out


def clean(ask: str) -> tuple[str, list[str]]:
    """Take out quoted text, paths and file names, but keep what a file ending tells us."""
    hints: list[str] = []
    for ending in re.findall(r"\.([A-Za-z0-9]{2,4})\b", ask):
        hints += KINDS.get(ending.lower(), "").split()
    for said, means in PHRASES.items():
        ask = re.sub(rf"\b{said}\b", means, ask, flags=re.I)
    bare = NAMELIKE.sub(" ", QUOTED.sub(" ", ask))
    return (bare if split(bare) else ask), hints


def grouped(words: list[str]) -> list[str]:
    return [GROUP.get(w, w) for w in words]
