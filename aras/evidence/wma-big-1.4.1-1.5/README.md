# BIG 1.4.1 and 1.5 on web-mobile-apps: evidence

This is the record of the second run of the multi-AI review loop on the real site repository, `david-i-schwartz/web-mobile-apps`. It covers three pull requests, run as described in [../../RUNBOOK.md](../../RUNBOOK.md):
- web-mobile-apps PR #9: BIG 1.4.1, the Keep only a shape count and the (off) spacing.
- web-mobile-apps PR #10: BIG 1.5, one About section and the title's ?.
- PR #14 in this repository: the protected `tests/big_name.py` updated for 1.5's layout.

[BIG-1.4.1-1.5-report.md](BIG-1.4.1-1.5-report.md) covers the reviews, the findings and what was done about each, the outcome, and lessons for the runbook.

`files/` holds the outputs behind every claim:
- `big-1.4.1-reviewer.json` and `big-1.5-reviewer.json`: the two independent reviews, exactly as returned.
- `v141-red-green.txt` and `v15-red-green.txt`: each feature test failing on the old code and passing on the new.
- `v141-existing-suites.txt`, `v15-existing-suites.txt` and `v15-house-rules.txt`: big_smoke, big_confirm_open, big_name, phones.py and house_rules.py.
- `rev141-test-strength.txt` and `rev15-test-strength.txt`: the strengthened tests passing on the real builds and failing on each reviewer's broken copy and on the old code.
- `big-name-before-after.txt`: the old and new `big_name.py` on BIG 1.3.2, 1.4.1 and 1.5, and on two broken copies of 1.5.
- `shot-*.png`: screenshots of the (off) spacing at 320 px, the title's ? tip on a phone, and the About section on a phone and on a computer.

`scripts/` holds:
- `big_keep_shape.py` and `big_about.py`: the feature tests. Run them from a built site folder with `python3 <test> .`, using Python Playwright.
  - This `big_keep_shape.py` supersedes the copy in `../wma-big-1.4/scripts/`: it adds the 1.4.1 section.
- `rev141-*.py` and `rev15-*.py`: the reviewers' reproduction scripts. Most take the built site folder as their argument.

These are records, not tests: nothing here runs in CI. Paths written as `<scratch>/...` or `scratchpad/wma/...` were the session's temporary folder.
