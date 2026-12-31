"""Download the tldr guides and the NL2Bash test set into data/ (git-ignored)."""
import hashlib
import pathlib
import time
import urllib.request

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
RAW = "https://raw.githubusercontent.com/TellinaTool/nl2bash/master/"
FILES = {
    "tldr-pages.en.zip": "https://github.com/tldr-pages/tldr/releases/latest/download/tldr-pages.en.zip",
    "all.nl": RAW + "data/bash/all.nl",
    "all.cm": RAW + "data/bash/all.cm",
}

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for name, url in FILES.items():
        path = DATA / name
        if not path.exists():
            request = urllib.request.Request(url, headers={"User-Agent": "public-data-fetch"})
            with urllib.request.urlopen(request, timeout=60) as reply:
                path.write_bytes(reply.read())
            time.sleep(1)
        print(name, path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())
