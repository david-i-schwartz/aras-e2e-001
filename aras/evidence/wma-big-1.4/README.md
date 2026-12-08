# BIG 1.4 on web-mobile-apps: evidence

This is the record of the first run of the multi-AI review loop on the real site repository, `david-i-schwartz/web-mobile-apps`. It covers PR #7 (the BIG 1.3.2 port) and PR #8 (BIG 1.4 "Keep only a shape"), run as described in [../../RUNBOOK.md](../../RUNBOOK.md).

- [BIG-1.4-report.md](BIG-1.4-report.md) covers the rounds, the findings and what was done about each, the outcome, and lessons for the runbook.
- `files/` holds the outputs behind every claim:
  - `big-1.4-reviewerN.json`: the four independent reviews.
  - `*-red*.txt`: the test failing on the old code.
  - `*-green.txt`: the test passing on the fix.
  - `*existing-suites.txt`: big_smoke, big_confirm_open, big_name, phones.py and house_rules.py.
  - `keep-red-green-mutants.txt`: the first build's mutation checks.
  - `rev4-test-strength.txt`: the strengthened test catching the fourth reviewer's broken copies.
  - `shot-*.png`: phone screenshots.
- `scripts/` holds:
  - `big_keep_shape.py`: the feature test. Run it from a built site folder with `python3 big_keep_shape.py .`, using Python Playwright.
  - `revN-*.py`: the reviewers' reproduction scripts. Most take the built site folder as their argument. The `rev1-*.py` scripts expect a site served at http://127.0.0.1:8765/ and take the folder holding `sq.png` and `wide.png` (this folder) as their argument. `rev4-tied.py` and `rev4-newpic.py` load `rev4-explore.py` from beside them.

These are records, not tests: nothing here runs in CI. Paths written as `<scratch>/...` were the session's temporary folder.
