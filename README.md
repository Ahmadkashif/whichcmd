# whichcmd

You know what you want to do, but not which command does it. Tell whichcmd in plain words, and it finds the command and shows you an example, without going online.

![The demo page](demo/screenshot.png)

## Quick start

```sh
uv run whichcmd count the lines in a file
uv run whichcmd --installed -n 5 "kill a process by name"
uv run whichcmd demo                 # offline, writes demo/index.html
uv run pytest
```

`--installed` shows only commands found on your computer. `--json` is for other programs. It never runs a command for you.

## How it works

1. It takes out quoted text, paths and file names from your request. A file ending such as `.tar.gz` is kept as a hint.
2. It searches [tldr-pages](https://github.com/tldr-pages/tldr), short guides that volunteers wrote for 4,694 commands. A hand-made list of similar words lets "folder" match "directory".
3. It scores each command with eight clues: four about how well the words fit, and four signs of an everyday tool, such as having a GNU manual or being used in other commands' guides.
4. The clues have fixed weights, in `src/whichcmd/weights.json`. A small fit chose them in a few seconds.

No language model is used. It takes about a second to start.

## Measured results

NL2Bash is a set of requests that people wrote, each paired with the command that does the job. Only answers that run one single command were used, at most 10 for each command. Half of the commands were set aside. The other half was used to choose the clues and weights. The table is for the 55 set-aside commands (354 requests), and every command counts the same.

| | Right command first | In the first five |
|---|---|---|
| **whichcmd** | **43.9%** | **67.6%** |
| Word search (BM25), only commands with a GNU or Linux manual page | 32.6% | 58.6% |
| Word search (BM25) | 31.5% | 56.0% |

- **It beats both.** Against the better word search it leads by 11.3 points for the first answer (95% interval 4.7 to 18.9) and by 9.0 points for the first five (1.3 to 17.3). Both word searches also get whichcmd's cleaned-up request, so they are not weak versions.
- **More than half of the first answers are still wrong.** Read the first five.
- **It is uneven.** `mkdir`, `sort` and `ping` were in the first five every time, and `mount` and `top` never. The demo page lists every set-aside command.
- **Only one answer counts as right.** If NL2Bash says `rename` and whichcmd says `mv`, that is a miss, so the true usefulness is probably a bit higher.

Repeat it with `uv run python scripts/fetch.py`, then `uv run python scripts/study.py fit` and `uv run python scripts/study.py test`.

### What was seen before the final score

- The set-aside commands were chosen by a hash of their names, before any design. None of their requests was read.
- They were scored twice. The first time, the fit gave slightly different weights on each run. That was fixed, and the scores came out identical.
- Before the split, a plain word search had been scored on a sample from all commands together.
- While building it, the author also tried 24 requests of their own, such as "make a new folder" and "compare two files". Some have a set-aside command as their answer, and some similar words were added after seeing them. That may help the score a little.
- On the other half, the first answer was right 35.9% of the time and the first five 60.9%, with each command scored by weights fitted without it.

## Limits

- It matches words, not meaning. "Make a file executable" finds `make`, because the guide for `chmod` uses other words.
- It names the command and shows a general example. You still fill in your own file names.
- One command at a time. It does not build pipelines.
- NL2Bash requests are mostly about classic Unix tools. Results for newer tools were not measured.
- English only, and only the `common` and `linux` guides.

## Data

The guides are by the tldr-pages team and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), repacked and shortened. [NL2Bash](https://github.com/TellinaTool/nl2bash) is GPL-3.0 and is not in this repo. See [DATA_LICENSES.md](DATA_LICENSES.md). Code is MIT.
