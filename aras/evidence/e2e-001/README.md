# ARAS-E2E-001 evidence

The record of experiment ARAS-E2E-001 (PRs #3 to #10): two full runs of the multi-AI review loop on BIG, as described in [../../RUNBOOK.md](../../RUNBOOK.md).

- [E2E-001-final-report.md](E2E-001-final-report.md): the result, what is still open, and the runbook changes it led to.
- [E2E-001-report-PR4.md](E2E-001-report-PR4.md): run 1 (BIG 1.3, PR #4).
- [pr9-report.md](pr9-report.md): run 2 (BIG 1.3.2, PR #9), made from `aras/` alone.
- `files/`: the outputs behind every "observed" finding and every red/green claim. Reviewer findings are `*-reviewerN.json`, consolidations are `*consolidated*.json`, and test runs are named by commit (`*-red-SHA.txt` fails on the old code, `*-green*.txt` passes on the fix, `*-mutants*.txt` are mutation checks).
- `scripts/`: the reproduction scripts used. `throttle_run.py` runs a test with Chromium's CPU slowed down (`RATE TESTFILE SITE`).

These are records, not tests: nothing here runs in CI. Paths written as `<scratch>/...` were the session's temporary folder.
