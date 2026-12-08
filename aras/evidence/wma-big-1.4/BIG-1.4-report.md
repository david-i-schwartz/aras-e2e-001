# BIG 1.4 "Keep only a shape": review report

- Pull request: https://github.com/david-i-schwartz/web-mobile-apps/pull/8 (base `big/1.3.2-port`, PR #7)
- Head reviewed last: `eabbcb0`
- CI on `eabbcb0`: the "Site in step, phones, house rules" check, CodeQL, and Gitleaks and zizmor all pass.
- Reviewers: four fresh, independent Claude reviewers, one per round. Each saw only the code and the stated intent. Codex does not run on this repository.

## Rounds

| Round | Commit | Findings | Action |
|---|---|---|---|
| Review 1 | 55c9b23 | X1 P1: crop corners blocked by the shape's handles on a small crop. X2: the test is not in the repository. X3 P2: tick boxes 36 px. X4 P3: a new picture kept the old shape. X5 P3: no keyboard way to place the shape. | Repair 1 (7761761) fixed X1, X3 and X4. X2 is the owner's question. X5 goes to the backlog. |
| Review 2 | 7761761 | X1 P2: a crop inside the shape could not be moved. X2 P3: the count message could say 0 with Leave background empty on. X3 P3: the test's work check was weak. | The owner chose the "Crop / Shape" switch and approved round 2. Repair 2 (a1da3d5) fixed all three. |
| Review 3 | a1da3d5 | X1 P2: a small shape could not be moved. X2 and X3 P3: test gaps. | The owner approved round 3. Repair 3 (eabbcb0) fixed X1 and strengthened the test for X2 and X3. |
| Review 4 | eabbcb0 | X1 P2: test gap, as kept studs were never compared with the shape's position. X2 P3: the count message ignores painted studs. X3 P3: Rectangle stays when a new picture is chosen. X4 P3: keyboard, as in review 1's X5. | The test was strengthened for X1 and now catches both of the reviewer's broken copies. X2, X3 and X4 are below. |

The reviewers found no P1 or P2 bug in BIG's own code at `eabbcb0`.

## Evidence

All files are in `scratchpad/wma/ev/`:
- `keep-red-green-mutants.txt`: the first build was red on 1.3.2 and on five broken copies, and green on 1.4.
- `repair-red.txt` and `repair-green.txt`: round 1.
- `repair2-red.txt`, `repair2-red-final.txt` and `repair2-green.txt`: round 2.
- `repair3-red.txt`, `repair3-red-final.txt` and `repair3-green.txt`: round 3. The test fails on the old commit and on each reviewer's broken copy, and passes on the fix.
- `rev3-x1-repro.txt`: the small-shape bug reproduced at 1280 px and at 380 px.
- `rev4-test-strength.txt`: the strengthened test passes on the real build and fails on the M13 and M9 broken copies.
- `*existing-suites.txt`: big_smoke, big_confirm_open, big_name, phones.py and house_rules.py all pass after each round.

Screenshots: `shot-crop-*.png`, `shot-board-*.png` and `shot-switch-dark.png` (phone width, light and dark).

## Outcome (8 Dec 2026)

- The port, web-mobile-apps PR #7, conflicted with a new app on main, so I merged main into the branch and rebuilt the site to resolve it. The owner's merge button reported "merging is blocked", although GitHub showed the PR as clean, so I merged it through the API at the owner's request.
- I retargeted PR #8 to main and merged it through the API at the owner's request.
- The site serves 1.4.
- Release:
  - `big-1.4.html` is the Drive master, and 1.1 moved to Archive;
  - the Drive folder was renamed "BIG (BLOCK Image Generator)";
  - the links-and-notes file was updated;
  - the Apps Registry row was updated: BLOCK Image Generator, Live, 1.4 on the site and on Drive.
- The owner's answers to the open questions:
  1. A new picture keeps Rectangle if it was chosen. This is intended.
  2. The count message that ignores painted studs goes to 1.4.1.
  3. Keyboard placement of the shape goes on the backlog.
  4. `big_keep_shape.py` stays out of web-mobile-apps and is kept here in `scripts/`.

## Lessons for the runbook

- The one-repair-round rule worked as a brake. Each later round needed the owner's OK, and each one found a real problem. Three times, the fix for one press-handling rule exposed the next one.
- A fresh reviewer each round found new things rather than repeating old findings. Two of the four reviews included gaps in my own test; those are listed as test findings, not app findings.
- Codex does not run on web-mobile-apps, so every review there came from independent Claude reviewers.
- web-mobile-apps CI runs no BIG tests, so the local suites and red/green runs here are the only behavioural evidence.
