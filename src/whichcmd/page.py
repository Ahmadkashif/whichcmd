"""The demo page: one self-contained HTML file."""
from __future__ import annotations

from html import escape as e

CSS = """
:root{--ink:#10312b;--soft:#4d6b65;--bg:#e9f3ef;--card:#fff;--line:#c4dad3;--key:#0b6e5b;--hot:#c2410c;--tint:#d3ebe3}
@media(prefers-color-scheme:dark){:root{--ink:#e3f2ed;--soft:#9dbcb4;--bg:#0c1f1b;--card:#132c27;--line:#28493f;--key:#5fd0b5;--hot:#ff9d6b;--tint:#1c4239}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.5 system-ui,sans-serif}
main{max-width:1060px;margin:auto;padding:44px 20px 60px}h1{font-size:clamp(34px,6vw,58px);line-height:1.04;letter-spacing:-.03em;margin:0 0 14px;max-width:none;text-wrap:balance}
p{max-width:64ch;margin:0 0 14px}.soft{color:var(--soft)}h2{font-size:27px;letter-spacing:-.015em;margin:52px 0 8px}
code,.cmd{font-family:ui-monospace,"DejaVu Sans Mono",Menlo,monospace}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:16px;margin-top:28px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;display:flex;flex-direction:column;gap:6px;min-width:0}
.ask{font-size:18px}.cmd{font-size:40px;font-weight:700;color:var(--key);line-height:1.15}.miss .cmd{color:var(--hot);text-decoration:line-through;text-decoration-thickness:2px}
.eg{background:var(--bg);border-radius:8px;padding:8px 10px;font-size:13.5px;overflow-wrap:anywhere}.eg span{display:block;font-family:system-ui,sans-serif;color:var(--soft)}
.next{font-size:14.5px;color:var(--soft);margin-top:auto}.verdict{font-size:14.5px;font-weight:600;color:var(--hot)}
.bars{display:grid;grid-template-columns:minmax(120px,250px) 1fr;gap:10px 16px;align-items:center;margin:18px 0;max-width:860px}
.bars>div:nth-child(odd){font-size:15.5px;line-height:1.3}.track{position:relative;height:34px;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden}
.five,.one{position:absolute;inset:0 auto 0 0}.five{background:var(--tint)}.one{background:var(--key)}.track b{position:absolute;top:4px;font-size:15px}
.track .a{left:9px;color:var(--card)}@media(max-width:640px){.bars{grid-template-columns:1fr;gap:4px}.track{margin-bottom:12px}}
.key{display:inline-block;width:13px;height:13px;border-radius:3px;margin:0 5px 0 0;vertical-align:-1px}
.tiles{display:flex;flex-wrap:wrap;gap:6px;margin-top:16px}.t{font:14px ui-monospace,"DejaVu Sans Mono",monospace;padding:5px 9px;border-radius:6px;border:1px solid var(--line);background:var(--card)}
.t small{color:inherit;opacity:.8}.t.g{background:var(--key);color:var(--card);border-color:var(--key)}.t.m{background:var(--tint)}.t.z{border-color:var(--hot);color:var(--hot)}
"""


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def card(ask: str, meant: str, place: int | None, hits: list) -> str:
    top = hits[0]
    eg = f'<div class="eg"><span>{e(top.example[0])}</span><code>{e(top.example[1])}</code></div>' if top.example and place == 1 else ""
    says = "" if place == 1 else f'<div class="verdict">Wrong. The answer is <code>{e(meant)}</code>, {f"which came {place}th" if place and place > 3 else f"which came in place {place}" if place else "which is not in the first 50"}.</div>'
    rest = ", ".join(f"<code>{e(h.command)}</code>" for h in hits[1:4])
    return f'<article class="card{"" if place == 1 else " miss"}"><div class="ask">“{e(ask)}”</div><div class="cmd">{e(top.command)}</div>{eg}{says}<div class="next">Next: {rest}</div></article>'


def page(shown: list, study: dict, commands: int) -> str:
    names = {"word search": "Plain word search (BM25)", "word search, only commands with a GNU or Linux manual page": "Word search, standard tools only", "whichcmd": "<b>whichcmd</b>"}
    bars = "".join(f'<div>{names[k]}</div><div class="track"><div class="five" style="width:{100 * v["top5"]:.1f}%"></div><div class="one" style="width:{100 * v["top1"]:.1f}%"></div>'
                   f'<b class="a">{pct(v["top1"])}</b><b style="left:calc({100 * v["top5"]:.1f}% - 58px)">{pct(v["top5"])}</b></div>' for k, v in study["shown"].items())
    tiles = "".join(f'<span class="t {"g" if v["in_top_five"] == v["requests"] else "z" if not v["in_top_five"] else "m"}">{e(c)} <small>{v["in_top_five"]}/{v["requests"]}</small></span>'
                    for c, v in sorted(study["by_command"].items(), key=lambda x: (-x[1]["in_top_five"] / x[1]["requests"], x[0])))
    right = sum(p == 1 for _, _, p, _ in shown)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>whichcmd</title><style>{CSS}</style><main>
<h1>Say it in words. Get the command.</h1>
<p>whichcmd searches short guides to {commands:,} commands on your own computer. No language model is used and nothing is sent anywhere.</p>
<p class="soft">These {len(shown)} requests were picked for this page: {right} that it gets right and {len(shown) - right} that it gets wrong, to show how it fails. The real score is below.</p>
<div class="cards">{"".join(card(*s) for s in shown)}</div>
<h2>How often is it right?</h2>
<p>Scored on {study["requests"]} requests that other people wrote, for {study["commands"]} commands set aside before the tool was designed. Each command counts the same.</p>
<div class="bars">{bars}</div>
<p class="soft"><i class="key" style="background:var(--key)"></i>right command first &nbsp; <i class="key" style="background:var(--tint);border:1px solid var(--line)"></i>right command in the first five</p>
<h2>Which commands does it find?</h2>
<p>For each set-aside command: how many of its requests had it in the first five. Orange means never.</p>
<div class="tiles">{tiles}</div>
<h2>Where the guides come from</h2>
<p>The guides are from <a style="color:var(--key)" href="https://github.com/tldr-pages/tldr">tldr-pages</a>, by the tldr-pages team and contributors, <a style="color:var(--key)" href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, repacked and shortened. The requests are from NL2Bash and are not included here.</p>
</main></html>
"""
