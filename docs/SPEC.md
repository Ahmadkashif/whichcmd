# whichcmd: spec

**User:** someone at a terminal who knows what they want to do but not which command does it, and who may be offline.

**Core idea:** search short, human-written guides by meaning-bearing words, and prefer the tools that most computers have.

## Acceptance criteria

1. A request in plain words returns a ranked list of commands. Different wordings of one request ("folder", "directory") work the same way.
2. Each answer shows the guide's example that best fits the request. Nothing is made up: every line comes from a guide.
3. File names, paths and quoted text in a request don't mislead the search. A file ending such as `.tar.gz` counts as a hint.
4. It says so when nothing matches, and when the match is weak.
5. It works offline, with an option to show only commands found on this computer, and JSON output for other programs.
6. It is scored on requests that other people wrote, for commands set aside before the tool was designed, next to plain word search.

## Out of scope

Writing a full command line with your file names filled in, pipelines of several commands, running anything, and Windows or macOS commands.
