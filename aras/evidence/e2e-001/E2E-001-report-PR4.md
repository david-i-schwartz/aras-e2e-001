# ARAS-E2E-001 run report: PR #4 (BIG 1.3, ask before opening)

Date: 6 Dec 2026.

- Repository: david-i-schwartz/aras-e2e-001, which is a copy of BIG, not the live site.
- PR: https://github.com/david-i-schwartz/aras-e2e-001/pull/4
- Head: `0a9f18c`. Commits: `ef05283` (the change) and `0a9f18c` (repair round 1).
- Status: **stopped for the owner.** A second finding of the same kind came up after the one repair round that `AGENTS.md` allows. Nothing is merged.

## What the change does

Opening a project file replaces the picture, the settings, the edits and the undo history. BIG 1.2 did this without warning. BIG 1.3 asks first when there is a picture, edits or undo history on screen:

- The question is on the page, under Open project file. It names the file and what will be replaced.
- **Keep what I have** is focused, and Escape does the same.
- **Open it** opens the project.

Files changed:

- `src/big.html`, with its built files `big/index.html` and `big/sw.js`
- a new test, `tests/big_confirm_open.py`

The frozen smoke test, workflows and other protected files are unchanged.

## Steps of the loop

| # | Step | Result |
|---|------|--------|
| 1 | Branch, PR, subscription | PR #4 opened, and this session watched it through GitHub events with no polling |
| 2 | CI on `ef05283` | All 4 checks passed: BIG smoke tests, Site in step/phones/house rules, Gitleaks and zizmor, CodeQL |
| 2 | Codex on `ef05283` | Code review: no findings. Security review: no findings |
| 3 | Independent Claude reviewer on `ef05283` (fresh context, read-only, JSON output) | 1 finding: C1 (P2, observed) |
| 4 | Consolidation (`consolidate.py`, the same inputs give the same list) | 7 items; C1 was the only finding |
| 5 | Classification | I reproduced C1 myself: 3 edits made while the question showed were wiped by Open it |
| 6 | Repair round 1 (`0a9f18c`) | Open it re-checks the work on screen and asks again if it changed. The new test fails 2 checks on `ef05283` and passes 30/30 on the fix. The smoke, phone and house-rule checks still pass |
| 7 | Re-review of `0a9f18c` | CI: all passed. Codex: 1 finding (P1). Claude re-check: C1 partly fixed, plus N1–N5 |
| 8 | Report | This file |
| 9 | Merge | **Owner decides** |

## Findings on the current head, `0a9f18c`

| ID | Source | Severity | Kind | My check | What it is |
|----|--------|----------|------|----------|------------|
| Codex P1 (= N1) | Codex, and the Claude reviewer separately | P1 (Codex) / P3 (Claude) | observed | **Reproduced** | Settings changed while the question shows (dithering, Max colours, crop) are replaced by Open it with no new question. The question never mentions settings. |
| N2 | Claude | P3 | observed | **Reproduced** | After Undo, edits that Redo could bring back are wiped without being named. Already true on `ef05283`; the C1 fix makes it come up more often. |
| N3 | Claude | P3 | observed | **Reproduced** | The C1 test changes the picture as well as editing. A weaker fix that only watches the picture passes all 30 checks. |
| N4 | Claude | P3 | observed | Confirmed | CI doesn't run `tests/big_confirm_open.py`. Wiring it in means changing `.github/`, a protected path. |
| N5 | Claude | P3 | hypothesis | Not tested | When the question is asked again, screen readers may not read the new text, because focus stays inside the same group. |

Fixed and verified: **C1**, for the picture, edits, Undo, Clear all edits and a new picture.

Both reviewers found the settings problem without seeing each other's results.

## Why I stopped

`AGENTS.md` says:

- one repair round per PR;
- stop and ask on a finding that recurs;
- stop and ask on a design or scope question.

The Codex P1 meets all three: it's the second round, it's the same stale-question problem as C1, and it raises the question of whether settings count as work worth asking about. I replied on the Codex thread with the reproduction and left it unresolved.

## Decisions for you

1. **Settings count as work?** I recommend yes:
   - re-check the settings too before opening;
   - have the question say that opening replaces the settings.
2. **Redo (N2):** I recommend counting edits that Redo could bring back.
3. **Test (N3):** I recommend adding an edits-only case, a settings case and an Undo/Redo case.
4. **Screen readers (N5):** I recommend making the question text read out when it changes. This is a small change.
5. **CI (N4):** add `tests/big_confirm_open.py` to `.github/workflows/big-smoke.yml`. This is a protected path, so it needs your explicit yes.

If you authorize a second repair round for items 1–4, and separately item 5, I'll do them with the same red/green evidence and a fresh review.

The other choice is to merge as it stands. 1.3 is already safer than 1.2, which asked nothing, and the rest could go in a later PR. I recommend the second round instead, because the P1 is a real way to lose work.

## What this run showed about the tool

- Reviews with different blind spots caught different problems:
  - The first Codex pass found nothing.
  - The independent Claude reviewer found C1.
  - After the fix, both found the settings gap without seeing each other's results.
- The repair limit worked: the loop stopped and handed back to you instead of chasing the next finding.
- **Shared identity:** my reply on the Codex thread shows as `david-i-schwartz`, the same as your own comments. GitHub can't tell us apart.
- **Consolidation script:** it listed every item, but it also counted my own reply as a finding. Next time it should skip comments marked "Generated by Claude Code".

## Evidence files

All in `<scratch>/e2e-confirm/`:

- `evidence/C1-repro-ef05283.txt`
- `evidence/C1-red-ef05283.txt`
- `evidence/C1-green-fix.txt`
- `evidence/codexP1-repro-0a9f18c.txt`
- `evidence/probe3-0a9f18c.txt`
- `evidence/N3-mutant.txt`
- `consolidated-ef05283.json`
- `consolidated-0a9f18c.json`

---

## Update: round 2 (owner-approved), head `c1c7e14`

- **Owner approval:** you approved a second repair round and the CI change.
- **Commit:** `c1c7e14` fixed the Codex P1/N1, N2, N3, N4 and N5.
- **Evidence:**
  - The new test fails 5 checks on `0a9f18c` and 5 on the weak-fix mutant.
  - It passes 43/43 on `c1c7e14`.
  - The CI job now runs it, as the step "Ask before opening a project (BIG 1.3)", and it passed.
- **Re-review of `c1c7e14`:**
  - CI: all 5 checks passed. GitHub shows the PR as mergeable and clean.
  - Codex code review: no findings. Codex security review: no findings.
  - A fresh Claude reviewer, which hadn't seen earlier findings: 1 P2 and 4 P3 findings. I reproduced all four observed ones.

| ID | Severity | Kind | My check | What it is |
|----|----------|------|----------|------------|
| D1 | P2 | observed | **Reproduced** | Pick another picture while the question shows, then tap Open it before the picture finishes loading. The project opens, then the late picture lands on top of it and changes its settings (sampling went from median to nearest). The page still says "Opened". |
| D2 | P3 | observed | **Reproduced** | My round-2 fix compares all of `st`, which includes view and fold state. Opening the Parts list, switching to Codes or tapping a legend colour while the question shows makes Open it say "your work changed" when nothing real changed. |
| D3 | P3 | observed | **Reproduced** | With no picture, changed settings are replaced without asking. A mosaic name typed while the question shows is overwritten. |
| D4 | P3 | observed | **Reproduced** | Four weaker versions of the code still pass all 43 checks: picture-only work, no focus move, no undo/redo in the re-check, no group label. |
| D5 | P3 | hypothesis | Owner confirmed | A protected path was changed together with `src/`, in a second repair round. You approved both in chat. |

**Status:** stopped. Both approved repair rounds are used.
