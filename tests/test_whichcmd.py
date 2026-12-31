import json
import shutil
import socket

import pytest

from whichcmd import cli, guides, pairs, search, words


@pytest.fixture(scope="module")
def find():
    return search.Finder()


def names(hits):
    return [h.command for h in hits]


# 1. Everyday requests

@pytest.mark.parametrize("ask,meant", [("count the lines in a file", "wc"), ("kill a process by name", "pkill"), ("list usb devices", "lsusb"), ("rename a file", "mv")])
def test_everyday_requests(find, ask, meant):
    assert names(find(ask))[0] == meant


def test_another_wording_gives_the_same_answer(find):
    assert names(find("rename a file", 1)) == names(find("Please rename files!", 1))
    assert "rmdir" in names(find("delete an empty folder")) and "rmdir" in names(find("remove an empty directory"))


# 2. Shows the example that fits

def test_example_fits_the_request(find):
    assert find("count the words in a file", 1)[0].example[1].startswith("wc --words")
    assert find("count the lines in a file", 1)[0].example[1].startswith("wc --lines")


def test_every_hit_comes_from_a_guide(find):
    for h in find("compress a folder", 10):
        assert guides.command(h.page) == h.command
        assert h.example in h.page["examples"]


# 3. File names and quoted text don't mislead

def test_names_in_quotes_are_ignored(find):
    plain = names(find("rename a file", 3))
    assert names(find('rename a file "sort kill zip"', 3)) == plain
    assert names(find("rename a file /usr/share/git/docker", 3)) == plain


def test_file_endings_are_a_hint():
    assert words.clean("open backup.tar.gz")[1] == ["tar", "gzip"]
    assert "backup" not in words.clean("open backup.tar.gz")[0]


def test_a_request_of_only_quoted_text_is_still_read():
    assert words.split(words.clean('"list processes"')[0]) == ["list", "process"]


def test_apostrophes_are_not_quotes():
    assert "remove" in words.clean("don't remove what isn't mine")[0]


# 4. Says when it doesn't know

def test_nothing_known(find, capsys):
    assert find("zzqx blorp") == [] and find("") == [] and find("!!! 123") == [] and find("日本語") == []
    assert cli.main(["zzqx", "blorp"]) == 1
    assert "Nothing in the guides" in capsys.readouterr().out


def test_weak_match_is_marked(capsys):
    cli.main(["files", "zzqx", "blorp", "wibble", "frobnicate"])
    assert "Weak match" in capsys.readouterr().out
    cli.main(["count", "the", "lines", "in", "a", "file"])
    assert "Weak match" not in capsys.readouterr().out


# 5. Command line, offline

def test_json_and_top(capsys):
    assert cli.main(["--json", "-n", "2", "list usb devices"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert len(out) == 2 and out[0]["command"] == "lsusb"
    with pytest.raises(SystemExit):
        cli.main(["-n", "0", "list files"])


def test_installed_only(capsys, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda c: "/bin/" + c if c == "killall" else None)
    cli.main(["--installed", "--json", "kill a process by name"])
    assert [h["command"] for h in json.loads(capsys.readouterr().out)] == ["killall"]


def test_never_opens_the_network(monkeypatch, capsys):
    def no(*a, **k):
        raise AssertionError("network used")
    monkeypatch.setattr(socket, "socket", no)
    monkeypatch.setattr(socket, "create_connection", no)
    assert cli.main(["sort lines"]) == 0


def test_demo_page_stands_alone(tmp_path, monkeypatch, capsys):
    (tmp_path / "study").mkdir()
    shutil.copy(cli.ROOT / "study/test.json", tmp_path / "study")
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    assert cli.main(["demo"]) == 0
    text = (tmp_path / "demo/index.html").read_text()
    assert "<script" not in text and "src=" not in text and "@import" not in text and "tldr-pages" in text


# 6. Reading guides and the fair test

GUIDE = """# demo tool

> Do things.
> More information: <https://www.gnu.org/x>.

- [c]reate a thing:

`sudo demo {{[-a|--all]}} {{path/to/file}} | sort`
"""


def test_reads_a_guide():
    p = guides.page(GUIDE, "linux")
    assert p["name"] == "demo tool" and guides.command(p) == "demo" and p["about"] == "Do things."
    assert p["examples"] == [["create a thing", "sudo demo --all path/to/file | sort"]]
    assert guides.page("not a guide", "linux") is None


def test_mentions_count_other_guides_only():
    a = guides.page(GUIDE, "linux")
    b = guides.page("# sort\n\n> Sort.\n\n- Sort twice:\n\n`sort x | sort`\n", "common")
    assert guides.mentions([a, b]) == {"sort": 1}


def test_split_and_filter(tmp_path):
    rows = [("a", "ls -l"), ("b", "ls | wc"), ("c", "sudo ls"), ("d", "find . -exec rm {} +"), ("e", "nosuch x"), ("a", "ls -la"), ("f", "ls $(pwd)")]
    (tmp_path / "all.nl").write_text("\n".join(r[0] for r in rows))
    (tmp_path / "all.cm").write_text("\n".join(r[1] for r in rows))
    got = pairs.read(tmp_path, {"ls", "find", "wc"})
    assert set(got) == {"ls"} and sorted(got["ls"]) == ["a", "c"]
    assert pairs.part("mkdir") == "test" and pairs.part("tar") == "dev"


def test_saved_scores_match_the_shipped_files():
    import hashlib
    study = json.loads((cli.ROOT / "study/test.json").read_text())
    for name in ("words.py", "search.py", "guides.py", "pairs.py", "weights.json", "guides.json.gz"):
        assert hashlib.sha256((cli.ROOT / "src/whichcmd" / name).read_bytes()).hexdigest() == study["frozen"][name], name
    s = study["shown"]
    assert all(s["whichcmd"][k] > max(v[k] for n, v in s.items() if n != "whichcmd") for k in ("top1", "top5"))
