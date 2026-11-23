# Contributing Guide

## Why this document is needed

A review of this repository's history (up to 2026-08-11) revealed several patterns that this document is written to correct:

- Only **one contributor** appears in the entire history.
- The number of commits (41) is small relative to the amount of code (150+ files) — that is, changes were usually committed in large batches, not in small, reviewable steps.
- For a period, a large volume of changes (a documentation reorganization plus several backend/frontend fixes) stayed in the working tree and was never committed.

These are a real risk for the project: if the only person who holds the full history of decisions and the reasons for changes is unavailable (low bus factor), reconstructing the logical course of changes from a few large commits is practically impossible.

**This document cannot fix the past history** — it only proposes a practice for reducing this risk going forward.

## Commit rules

1. **Small, focused commits.** Each commit should represent one logical, independent change (for example, "add CDS input validation" separate from "fix rate limiter bug"), not dozens of unrelated files in one commit.
2. **The commit message should explain the "why", not just the "what".** Instead of `fix bug`, write why that bug occurred and what it fixes.
3. **Do not postpone committing.** Unfinished changes in the working tree are easily lost if access to the development environment is lost (system crash, switching machines). If work is not complete, instead of keeping it on disk, commit it as WIP (`git commit -m "wip: ..."`) on a separate branch.
4. **Before every commit, review the output of `git status` and `git diff`** to make sure no sensitive file (`.env*` with real values, keys/passwords) or unwanted file (for example, a build artifact) is included.

## Code Review

Currently, with a single contributor, peer review has practically not been possible. If a second person is added to the project:

- Every Pull Request must receive at least one approval from another person before merging.
- For changes to clinically sensitive paths (`app/services/cds/`, `app/services/ml_models/`, anything that directly affects diagnosis/treatment recommendations), the approval must include an explicit check of "could this change make the clinical output incorrect?".

## Code ownership (until a second person is added)

The [`CODEOWNERS`](.github/CODEOWNERS) file currently assigns the entire repository to the only known maintainer (`@parsasohrab1`, based on the repository remote). As new contributors are added, this file should be updated so that ownership of the different areas (backend/frontend/MLOps/infrastructure) is distributed among several people — this itself is part of reducing the bus factor.

## Before opening a Pull Request

- Run `python -m pytest` on the backend and `npm run build` / `npx tsc --noEmit` on the frontend (or at least py_compile on the changed files, if a full installation of the ML dependencies is not available).
- If a claim about the project's status changes (for example, test coverage percentage), update only `README.md`, not the `docs/archive/` documents (which are historical and archived — see [`docs/archive/README.md`](docs/archive/README.md)).
