# Data licences

The MIT licence in this repo covers our code only.

## tldr-pages

- https://github.com/tldr-pages/tldr, file `tldr-pages.en.zip` from the latest release, https://github.com/tldr-pages/tldr/releases/latest/download/tldr-pages.en.zip
- Licence, quoted from https://github.com/tldr-pages/tldr/blob/main/LICENSE.md (read 2026-12-31): "This work is licensed under the Creative Commons Attribution 4.0 International License (CC-BY)."
- Copyright 2014 to present the tldr-pages team and contributors. Licence text: https://creativecommons.org/licenses/by/4.0/
- Fetched 2026-12-31 with `scripts/fetch.py`. SHA-256 `b9cd17fe6ab105596398f1f986b6079328998f775ec6ef52bbc640d2e7539d84`.
- **In this repo:** yes. `src/whichcmd/guides.json.gz` holds the 6,998 guides from the `common` and `linux` folders. Changes: repacked as JSON, placeholder braces removed, the long form of each option kept, letter marks such as `[c]reate` joined, and "More information" and "See also" lines taken out of the text. `demo/index.html` shows a few examples from it.

## NL2Bash

- https://github.com/TellinaTool/nl2bash, files `data/bash/all.nl` and `data/bash/all.cm`
- Licence, quoted from https://github.com/TellinaTool/nl2bash/blob/master/LICENSE (read 2026-12-31): "GNU GENERAL PUBLIC LICENSE Version 3, 29 June 2007"
- Fetched 2026-12-31 with `scripts/fetch.py`. SHA-256 `1db0c529c350b463919624550b8f5882a97c42ad5051c7d49fbc496bc4e8b770` and `3a72eaced7fa14a0938354cefc42b2dcafb2d47297102f1279086e18c3abe57e`.
- **In this repo:** no. None of its text is here. It was used to choose eight weights and to measure the tool. Only those weights, command names and counts are in the repo.
