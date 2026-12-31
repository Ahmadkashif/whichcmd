# Status: done

- Tests: `21 passed` (`uv run pytest`, from a clean copy)
- Demo: `uv run whichcmd demo`, a few seconds, offline, writes `demo/index.html`

| Criterion | Evidence |
|---|---|
| 1 Ranked answers, any wording | `test_everyday_requests`, `test_another_wording_*` |
| 2 Fitting example, straight from a guide | `test_example_fits_*`, `test_every_hit_comes_from_a_guide` |
| 3 File names and quotes don't mislead | `test_names_in_quotes_*`, `test_file_endings_*`, `test_apostrophes_*` |
| 4 Says when it doesn't know | `test_nothing_known`, `test_weak_match_is_marked` |
| 5 Offline, installed only, JSON | `test_never_opens_the_network`, `test_installed_only`, `test_json_and_top` |
| 6 Scored on set-aside commands | `study/test.json`: right first 43.9%, against 32.6% for the best word search |

## Known gaps

- More than half of the first answers are wrong, though two in three requests have the answer in the first five.
- It matches words, not meaning.
- Requests about newer tools were not measured.
- The set-aside commands were scored twice, with identical results. The README says why.
