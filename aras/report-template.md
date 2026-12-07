# ARAS run report: PR #{N} ({short title})

- **Date:** {YYYY-MM-DD}
- **PR:** https://github.com/{owner}/{repo}/pull/{N}
- **Head reviewed:** `{sha}`
- **Commits:** `{sha}` (the change), then one line per repair commit.
- **Status:** one of
  - **ready for the owner's merge decision**
  - **stopped for the owner** (say which stop rule, from RUNBOOK.md)
  - **merged** (by the owner, on {date})

## What the change does

Two to five plain sentences. List the files changed, and say whether any protected path is touched (if it is, name it and who approved it).

## Steps of the loop

| Step | Result |
|------|--------|
| Branch, PR, subscription | |
| CI on `{sha}` | every check and its result |
| Codex on `{sha}` | code review and security review results |
| Independent Claude reviewer on `{sha}` | how many findings, and their IDs |
| Consolidation | the `aras/consolidate.py` count, and where the JSON is saved |
| Classification | which findings were reproduced, and how |
| Repair round(s) | the commit for each, which findings it fixes, and red/green numbers |
| Re-review of `{sha}` | the same three sources again |
| Owner decision | |

## Findings on the head

| ID | Source | Severity | Kind | Reproduced? | What it is |
|----|--------|----------|------|-------------|------------|

Fixed and verified earlier in this PR: list each one with its evidence.

What checked out: the reviewers' and your own checks that found nothing wrong (a fresh build matches, the layout at 320–380 px, old projects still open, the tests pass). One line each.

## Decisions for the owner

Numbered. For each, give the recommendation and the reason. Keep anything that touches a protected path or a design choice separate.

## What this run showed about the tool

What worked, what needed improvising (this list should shrink run by run), and any change to make to `aras/` before the next run.

## Evidence

The files, scripts and outputs behind every "observed" and every red/green claim.
