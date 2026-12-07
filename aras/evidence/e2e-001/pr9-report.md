# ARAS run report: PR #9 (BIG 1.3.2: rename to BIG: BLOCK Image Generator)

- **Date:** 2026-12-07
- **PR:** https://github.com/david-i-schwartz/aras-e2e-001/pull/9
- **Head reviewed:** `cc4bbab`
- **Commits:** `cba5783` (the change), then `cc4bbab` (repair round 1: X1, X2 from reviewer 14).
- **Status:** **ready for the owner's merge decision.** The one repair round is used. The two findings left are P3.

## What the change does

BIG is renamed to "BIG: BLOCK Image Generator", as version 1.3.2, with a dated line in About This Version. The new name shows in the browser tab, the page heading, the site's app list, Start Straight In and the home-screen (manifest) name. Files: `src/big.html`, `site.json`, the rebuilt `big/index.html`, `big/manifest.webmanifest`, `big/sw.js` and `index.html`, and a new test, `tests/big_name.py`. One protected path is touched: `site.json`, which the owner approved on 2026-12-07.

## Steps of the loop

| Step | Result |
|------|--------|
| Branch, PR, subscription | `big/1.3.2-block-name` from `main` c06be0f; PR #9; subscribed |
| CI on `cc4bbab` | 5 of 5 passed: BIG smoke tests, Site in step/phones/house rules, Gitleaks and zizmor, CodeQL ×2 |
| Codex on `cc4bbab` | code review: completed, no findings; security review: completed, nothing posted |
| Independent Claude reviewer on `cba5783` | reviewer 14: 2 findings (X1 P2, X2 P3) |
| Consolidation | `cba5783`: 2 findings on the head, list complete. `cc4bbab`: 2 findings on the head, list complete |
| Classification | all 4 reviewer findings reproduced (commands and output below) |
| Repair round | `cc4bbab` fixes reviewer 14's X1 and X2. The new manifest-link check fails on a mutant without the link (1 check fails) and passes on the build |
| Re-review of `cc4bbab` | CI 5/5, Codex clean, fresh reviewer 15: 2 findings, both P3 |
| Owner decision | pending |

## Findings on the head (`cc4bbab`)

| ID | Source | Severity | Kind | Reproduced? | What it is |
|----|--------|----------|------|-------------|------------|
| R15-X1 | reviewer 15 | P3 | observed | yes | `tests/big_name.py` doesn't check the About date: with 1.3.2 dated 6 Dec, it still passes. The shipped date (7 Dec) is right. |
| R15-X2 | reviewer 15 | P3 | observed | yes | CI doesn't run `tests/big_name.py`, so it guards nothing on later pushes. Fixing it means editing `.github/workflows/big-smoke.yml` (protected). |

Fixed and verified earlier in this PR:
- **R14-X1 (P2):** the PR claimed the Add to Home Screen hint shows the new name. It never shows the full name, only "BIG". Shown with Playwright on iPhone and Android at 320 and 380 px. The claim and its test check were removed.
- **R14-X2 (P3):** the test passed with the manifest link removed. A new check fails on that mutant and passes on the build.

## Decisions for the owner

1. **Merge PR #9.** Recommended: the rename is right everywhere it should be, CI and Codex are clean, and only P3 test gaps remain.
2. **Run `tests/big_name.py` in CI** (protected workflow). Recommended, as a small follow-up PR together with the About-date check (R15-X1). R15-X1 is the same kind of test gap as R14-X2, which is a stop rule, so I didn't start a second round.
3. **Show the full name in the Add to Home Screen hint** (protected `tools/`, shared by every app). Not recommended: the hint names every app by its code.

## What this run showed about the tool

- **Worked as written:** the runbook steps, the reviewer template, `consolidate.py` (it marked the list complete on both heads, with no warnings) and this template. Two fresh reviewers each found something Codex didn't.
- **Needed improvising:**
  - The runbook doesn't say what to do when the build helpers in `tools/` decide what a change can do (the hint). I treated it as a scope question.
  - Nothing in `aras/` says a new test file won't run in CI unless a workflow is changed.
  - The template's reviewer section has no line for "what checked out", which the reviewers gave anyway.
- **Change for the next run:** add both points to RUNBOOK.md's stop rules or lessons.
- **My own error:** I wrote the PR's intent to cover the hint without checking what the hint displays. The reviewer caught it.

## Evidence

All in `files/`:
- `run2-name-red-green.txt`: the new test on the change (pass) and on `main` (11 of 11 fail)
- `pr9-reviewer14.json`, `pr9-consolidated.json`, `pr9-classify.txt`: the first review, consolidation and reproduction (hint on 4 devices; test passing without the manifest link)
- `pr9-repair-red-green.txt`: the repaired test on the mutant (1 fails), the build (passes) and `main` (10 fail)
- `pr9-reviewer15.json`, `pr9-consolidated-r2.json`, `pr9-reclassify.txt`: the re-review, consolidation and the stale-date reproduction
- Reviewer scripts: `scripts/hint.py`, `scripts/layout.py`
