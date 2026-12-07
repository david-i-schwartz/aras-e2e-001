# ARAS-E2E-001 final report: a working multi-AI review tool for BIG

- **Date:** 2026-12-07
- **Repository:** https://github.com/david-i-schwartz/aras-e2e-001 (public)
- **`main` now:** `f38f988`. Every PR below was merged by the owner, on GitHub, by hand.
- **Result:** the loop works end to end, and it now runs from the written `aras/` files alone. Run 2 (PR #9) followed them without help, and the PR #10 follow-up was handled the same way.

## The goal

A real change to BIG goes through:
- the build;
- CI;
- Codex review;
- an independent Claude reviewer;
- consolidation;
- classification with reproduction evidence;
- a bounded repair with red/green tests;
- re-review;
- a report;
- the owner's merge decision.

## What was merged

| PR | What | Rounds | Merged |
|----|------|--------|--------|
| #3 | BIG smoke tests in CI | (setup) | 2026-12-06 |
| #4 | **Run 1:** BIG 1.3, ask before an opened project replaces your work | 2 (second one approved) | 2026-12-06 |
| #5 | BIG 1.3.1: fixes D1–D4 from #4's final review | 2 | 2026-12-06 |
| #6 | The `aras/` toolkit: RUNBOOK, reviewer prompt, consolidate.py, report template | 4 | 2026-12-06 |
| #7 | BIG 1.3.1 follow-up tests: the paste box and stale picture errors | 2 | 2026-12-07 |
| #8 | consolidate.py follow-up (X1–X8) | 0 | 2026-12-07 |
| #9 | **Run 2:** BIG 1.3.2, renamed to "BIG: BLOCK Image Generator" | 1 | 2026-12-07 |
| #10 | Run `tests/big_name.py` in CI and check the About dates | 0 | 2026-12-07 |

## What the two runs showed

**The reviewers catch different things.** Each source found problems the others missed:
- **Codex** passed several heads clean on which a Claude reviewer found real problems. The clearest was #4's first commit, where Codex found nothing and the reviewer found a way to lose work (C1). Codex did catch the settings gap after the first repair on its own.
- **The fresh independent Claude reviewers** found something on almost every PR.
  - In run 1, they found the lost-work bug (C1) and the picture-loading race (D1).
  - In run 2, they found that the PR's claim about the Add to Home Screen hint was false.
- **My own checks** caught a broken workflow YAML before it was pushed (PR #10).

**Reproducing before fixing worked.** Every finding was reproduced before it was fixed, or else listed as unresolved. One of my repairs was itself wrong: PR #7's round 1 still used timers, which made the unchanged app fail under CPU throttling. The next fresh reviewer caught it. Round 2 held every picture load in the test until the test released it, which made the result the same at every CPU speed.

**The repair limit is what ends the loop.** Every round found smaller edge cases, as the runbook predicted. The final decision always went back to the owner, with a recommendation.

**`consolidate.py` was reliable.** It marked the list incomplete while CI or Codex were still running, and complete once they had finished on the head. It never counted my own replies as findings.

## What is left open (all P3, none blocking)

Saved for a later toolkit pass:
- **PR #8's review, X1–X3:** test gaps in consolidate.py's handling of Codex states.
- **PR #7's review, X1–X2:** one check calls the read-error handler directly instead of firing a real error event, and two test pages skip the console-error check.
- **PR #10's review, X1–X3:** the About-line check accepts an empty line or a placeholder date, and isn't limited to About This Version. The best place to fix this is the shared house-rules test in `tools/`, so it covers every app.

Decided against:
- **Showing the full name in the Add to Home Screen hint:** the owner said no (2026-12-07).

## Changes to make to `aras/` before the next run

To go in one small PR when the owner asks:
1. **RUNBOOK, stop rules:** stop when a change depends on what the shared build code in `tools/` can do. The PR #9 hint is the example.
2. **RUNBOOK, build step:** a new test file doesn't run in CI unless a workflow is changed, which is a protected path. Raise it in the PR.
3. **RUNBOOK, build step:** parse any changed workflow YAML before pushing.
4. **RUNBOOK, PR step:** check every claim in the PR description against what the app actually shows.
5. **Report template:** add a short "what checked out" section, since every reviewer gave one anyway.

## Evidence

All in this folder, `aras/evidence/e2e-001/`:
- Run reports: `E2E-001-report-PR4.md` (run 1) and `pr9-report.md` (run 2).
- `files/`: every reviewer JSON, consolidation and red/green output (85 files).
- `scripts/`: the reproduction and throttling scripts used.
- Paths written as `<scratch>/...` pointed to the session's temporary scratch folder. Those copies are gone; the files kept here are the ones the reports cite.
