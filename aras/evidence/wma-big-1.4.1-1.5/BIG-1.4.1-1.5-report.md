# BIG 1.4.1 and 1.5: review report

- Pull requests:
  - https://github.com/david-i-schwartz/web-mobile-apps/pull/9 (BIG 1.4.1, head `cd0d5df`)
  - https://github.com/david-i-schwartz/web-mobile-apps/pull/10 (BIG 1.5, head `d514e21`, first stacked on #9, then retargeted to main)
  - https://github.com/david-i-schwartz/aras-e2e-001/pull/14 (`tests/big_name.py`, head `e5a62d1`)
- CI:
  - On `cd0d5df` and `d514e21`, the "Site in step, phones, house rules" check, CodeQL, and Gitleaks and zizmor all pass.
  - On `e5a62d1`, the BIG smoke tests (which run `big_name.py`), the site check, CodeQL, and Gitleaks and zizmor all pass.
- Reviewers:
  - web-mobile-apps: one fresh, independent Claude reviewer per PR. Each saw only the code and the stated intent. Codex does not run on that repository.
  - PR #14: Codex code review and Codex security review.

## What was asked

After 1.4 the owner asked for three things:
1. Move the "(off)" after 4. Adjust Picture right a little.
2. BIG 1.4.1: the Keep only a shape count should account for painted studs. This was review 4's X2 on 1.4.
3. The About section from house rule 10. Learn the Ideas, On Your Phone, This Version and Credits go inside one About section that starts closed, and the tagline goes behind a ? beside the title.

Items 1 and 2 became 1.4.1. Item 3 became 1.5, in its own PR with its own review, because it changes the page layout.

## Reviews

| Review | Commit | Findings | Action |
|---|---|---|---|
| 1.4.1 | cd0d5df | X1 P3 (test): the 1.4.1 test only painted outside the shape, so a count that subtracts every painted stud would pass. The reviewer showed this with a broken copy (M1). No faults in the app. | The test now also paints and erases inside the shape and turns on Leave background empty. It fails on M1 and on 1.4, and passes on 1.4.1 (`rev141-test-strength.txt`). The PR did not change. |
| 1.5 | d514e21 | Y1 P2 (test): the test never checked that On Your Phone's promises (installable, works offline) are true. Y2 P2 (test): older saved fold states were not tested. Y3 P3 (test): "no text under the title" only looked for a `<p>`. Y4 P3 (test): 320 px and dark mode were not tested. Each came with a broken copy that passed. No faults in the app. | The test now checks for the manifest link and the service worker, seeds a 1.4.1 `big:folds`, looks for the old words anywhere under the title outside the tip, and runs at 320 px dark, 380 px light and 1280 px dark. It fails on all four broken copies and on 1.4.1, and passes on 1.5 (`rev15-test-strength.txt`). The PR did not change. |
| PR #14 | e5a62d1 | Codex code review and security review: no findings. | None needed. |

In both rounds the reviewers found no bug in BIG's own code. Every finding was a gap in my own feature test. The test fixes do not touch any PR, so no repair round was used.

## The protected test

1.5 broke three checks in this repository's `tests/big_name.py`, which is protected and frozen:
- the heading must read exactly `<h1>BIG: BLOCK Image Generator</h1>`, but 1.5 puts the ? inside the h1;
- two checks look for the summary text `About This Version`, which 1.5 renames This Version.

This was a protected path, so I stopped and asked the owner, and the owner approved the update. PR #14 accepts both layouts:
- the heading must still be exactly the name, alone or followed by the ? button;
- This Version must still show the current version, with the same date as the newest history line.

The new checks pass on BIG 1.3.2 (this repository's copy), 1.4.1 and 1.5. They still fail on 1.5 with the old name in the heading and on 1.5 with This Version showing the wrong version (`big-name-before-after.txt`).

## Other decisions made along the way

- **Front page and manifest:** the builder took BIG's description from the paragraph under the title, so moving that paragraph emptied the front page entry and the manifest description. Following FIG, `site.json` now gives BIG a `tagline` with the old words, so neither changed. Found in my own check before the PR.
- **On Your Phone:** it is written-out steps with BIG's address. FIG and BIG don't carry the core apps' phone helper. The 1.5 reviewer confirmed that the steps' promises hold for the big/ folder.
- **Fold memory:** the inner fold-outs keep the old keys (`learn`, `about`, `credits`), so saved choices carry over. `aboutAll` and `phone` are new.

## Evidence

All files are in `files/`:
- `v141-red-green.txt`: red on 1.4 (`c2601ab`): 3 failures, the count stays at 552 and the gap is 0 px. Green on 1.4.1: 548 after painting 4 studs, 549 after undoing one, a 6 px gap.
- `v15-red-green.txt`: red on 1.4.1 (6 failures), green on 1.5 (0 failures).
- `*-existing-suites.txt` and `v15-house-rules.txt`: everything passes on 1.4.1 and 1.5, except the three `big_name.py` checks described above.
- `rev141-test-strength.txt`, `rev15-test-strength.txt` and `big-name-before-after.txt`: as described above.

## Outcome (8 Dec 2026)

- The owner asked me to do the merges. I merged #9, retargeted #10 to main, and merged #10 and #14 through the API.
- The site serves 1.5.
- Release:
  - `big-1.5.html` is the Drive master, and 1.4 moved to Archive. 1.4.1 never got its own Drive file, because 1.5 replaced it the same day.
  - The links-and-notes file was updated.
  - The Apps Registry row was updated: Live, 1.5 on the site and on Drive.
- Still open: placing the shape and the crop box with the keyboard (backlog). No one has tried 1.5 on a real phone yet.

## Lessons for the runbook

- **The reviewers tested my tests.** Both reviews found no fault in BIG and gave five test findings, each proved with a broken copy that the test let through. Asking reviewers to try broken copies against the test is worth keeping in the reviewer prompt.
- **A test-only fix needs no repair round when the test is outside the PR.** The PR stays as reviewed and CI does not re-run. The strengthened test is shown failing on the reviewer's broken copies and on the old code.
- **Check other repositories' frozen tests before a layout change.** Exact-string checks elsewhere (here `big_name.py`) can break on purpose-made changes. Run them before opening the PR, and ask the owner early, as the stop rule requires.
- **Stack a dependent PR on its parent branch, then retarget.** #10 was opened against `big/1.4.1`, so its diff showed only the 1.5 work. After #9 merged, it was retargeted to main and merged cleanly.
- **Check derived outputs.** Moving the tagline also emptied the front page entry and the manifest description. Comparing the whole rebuilt site with `git status`, not just the app folder, caught it.
