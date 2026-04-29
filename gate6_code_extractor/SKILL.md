---
name: monolith-module-extraction
description: Extract a specific module from a large Flask monolith into a standalone, independently deployable project by specifying endpoint URLs (or folder paths), then iteratively removing all unrelated code, pruning routes, and cleaning unused imports — while preserving identical logic, responses, and startup safety.
---

# Monolith Module Extraction Agent

Use this skill when the user wants to carve out a specific module from a large Flask (or similar) monolith and produce a clean, standalone repo that:
- serves only the selected module's routes
- behaves identically (same logic, same responses, same middleware)
- can be deployed independently with its own repo and CI/CD

This skill is designed for cases like:
- "Keep only the mobile API endpoints, remove everything else."
- "Extract the customer-facing APIs into their own deployable service."
- "I want a standalone repo from this monolith that only runs the OpenAPI endpoints."
- "Run cleanup, read reverts/tracebacks, improve the script, rerun until stable."

## Core objective

Given a set of API endpoints (or target folders), iteratively improve a cleanup script so that:
1. all code directly or transitively required by the target endpoints is kept
2. all code unrelated to the target endpoints is removed
3. startup safety and import chain integrity are preserved
4. API behaviour is identical — same routes, same logic, same responses
5. the result is a self-contained project that can be deployed independently

Do not blindly remove app code. Improve the cleanup script first. The goal is a working extracted service, not just a smaller file count.

**This is NOT code optimisation.** Do not:
- refactor, rename, or restructure any kept code
- simplify logic, consolidate helpers, or DRY up patterns
- improve naming, add type hints, or clean up style
- remove code that "looks unused" based on judgement — only remove what the reachability graph and static import analysis prove is unreachable or unused

Every line of kept code must be byte-for-byte identical to the original. The only permitted changes are:
1. Deletion of unreachable files
2. Removal of non-target `api.add_resource()` lines and their import lines from the route file (route pruning)
3. Removal of provably unused import names from kept files (unused import cleanup)

## What "extraction" means

This is not a refactor and not an optimisation. The steps are:
1. **Copy** the entire monolith to the output directory
2. **Delete** files, routes, and import statements that are provably unreachable or unused
3. **Verify** the stripped copy starts and serves target routes identically
4. The original monolith is never modified

The extracted project should be immediately committable to a new repo and deployable without any manual fixes.

## Inputs to collect first

Ask the user for:
1. **What to keep** — choose one or combine:
   - exact endpoint URLs (e.g. `/customer_job_list_app`, `/invoice_list_app`)
   - a URL regex pattern (e.g. `.*_app$` to keep all `_app` endpoints)
   - source folder paths (e.g. `src/controllers/appCustomers`) — if user knows the code
2. **cleanup script path** — default: `cleanup_unused_functions.py` (will be created if absent)
3. **startup check command** — default: `src/.venv/bin/python -u -c 'import api; print("IMPORT_OK")'`
4. **parity command** (optional) — default: `test_api_parity.sh` (skip if not present)
5. **route pruning** — should non-target routes be removed? (almost always yes)
6. **unused import cleanup** — should unused imports be removed from kept files? (recommended yes)
7. **output directory** — where should the extracted project land? (default: sibling folder `<project>-<module>-only/`)

If user already gave these in context, do not ask again.

**If the user does not know file/folder paths, ask for endpoint URLs instead.** Most users know their API endpoints, not the source layout.

## Discovery step (before selection)

If the user is unsure which endpoints exist, run the discovery command first:

```bash
python cleanup_unused_functions.py --list-endpoints --src-root src
```

This prints every registered endpoint grouped by source module, so the user can pick what to keep.

## Required safety invariants

Always preserve:
- Flask app factory and startup bootstrap (`api.py`, `config.py` core)
- all symbols in the import/call chain of target endpoints (transitively)
- all middleware, decorators, and auth helpers used by target routes
- database session management and connection setup
- symbols referenced outside `src/` (or outside the configured cleanup boundary)
- syntax validity after every edit — run `python -m py_compile` after each batch

Never rely only on name-grep. Use import graph + caller graph + startup evidence.

## Iterative workflow

1. **Baseline**
   - Copy monolith to output directory.
   - Run startup check on the copy before any cleanup.
   - If baseline fails, stop and fix baseline first — do not proceed.

2. **Discovery (if needed)**
   - Run `--list-endpoints` to show all endpoints grouped by module.
   - User selects which endpoints (or URL pattern) to keep.

3. **Endpoint → file resolution**
   - Parse the route file (`route.py`) to find which `api.add_resource(ClassName, '/url')` calls match the selected endpoints.
   - Map each matching `ClassName` back to its source file via the import graph.
   - Those source files become the **target seeds** for reachability.

4. **Route pruning** (run before building the full reachability graph)
   - Remove `api.add_resource()` lines for non-target classes.
   - Remove import lines in the route file where ALL imported names are now-removed classes.
   - Import lines with at least one kept name are left untouched.
   - Verify syntax of the route file immediately after.

5. **Build reachability graph**
   - Parse every `.py` file in `src/` using AST (not regex).
   - Build one import graph per iteration; reuse it across all checks in that pass.
   - Starting from target seed files + always-keep files (`api.py`, `config.py`, route file), BFS the graph.
   - Every reachable file is marked KEEP; everything else is a candidate for deletion.

6. **Run cleanup script — dry-run first**
   - Emit `[UNUSED]` for files to remove.
   - Emit `[KEEP]` with reason for anything preserved.
   - Emit `[REVERT]` if a removal would break a kept symbol.
   - Emit `[UNUSED-IMPORT]` for unused import names in kept files.
   - Capture full logs to a timestamped file (`cleanup_run_001.log`, etc.).
   - Do NOT write changes during dry-run.

7. **Analyse logs**
   - Parse:
     - `[UNUSED]` — file deletion candidates; verify each is truly unreachable
     - `[REVERT]` — false positives; trace why and fix the script rule
     - `[TRACE]` — import chain evidence
     - `[UNUSED-IMPORT]` — unused import names found in kept files
     - startup failures and ImportError chains
   - Identify missed pattern categories:
     - route registration false-keep (non-target routes still registered)
     - startup import-chain false-remove (required bootstrap code removed)
     - duplicate symbol ambiguity (same name in multiple modules)
     - top-level side effects / path shims removed prematurely
     - outside-boundary reference misses

8. **Patch cleanup script**
   - Edit only the cleanup script (and strictly required support logic).
   - Prefer pattern-level rules over one-off symbol allowlists.
   - Keep patches minimal and explicit — one rule per discovered category.

9. **Real run**
   - Once dry-run is stable, apply changes.
   - Run `python -m py_compile` on all modified files.
   - Run startup check.
   - Run parity test if available.

10. **Convergence check**
    - Stop when all are true:
      - baseline startup passes on the extracted copy
      - no new `[REVERT]` category appears between iterations
      - `[UNUSED]` set is stable across two consecutive runs
      - `[UNUSED-IMPORT]` set is stable
      - parity test passes (if provided)

## Unused import cleanup rules

After file deletions, scan every kept `.py` file for unused imports:

**Full line removal** — if every name on an import line is unused, remove the entire statement (including multi-line parenthesised imports).

**Partial removal** — if only some names on an import line are unused, remove just those names and rewrite the line. Never touch any other code on the line.

**Safely skipped** (do not attempt import cleanup on these):
- `__init__.py` files — they often intentionally re-export names
- Files containing `from x import *` — star imports make static analysis unreliable
- Files using `eval`, `exec`, `globals()`, or `locals()` — dynamic name usage cannot be tracked statically

After each file is modified:
- Run `python -m py_compile` on it immediately.
- If it fails, log `[REVERT]` and restore the original content.

## Decision rules for false positives

When a symbol or file is flagged `[UNUSED]`, verify in this order before removing:
1. Is it reachable from the target endpoints' import/call chain?
2. Is it required by the startup chain (`import api` → `create_app` → ...)?
3. Is it referenced from outside the cleanup boundary (e.g. scripts, tests, config loaders)?
4. Is it only matched via duplicate-name collision (same symbol name in two files)?

If only reason #4 applies, do not auto-keep — disambiguate with full import closure.
If any of #1–#3 apply, mark KEEP with reason in the log.

## Implementation guidance

- Use AST (`ast.parse`) for all import graph construction and unused import detection — not regex.
- Build one import graph per iteration; reuse it across all symbol checks in that pass.
- Recompute removal candidates from scratch each pass (do not carry over stale state).
- Track iteration number in log filenames: `cleanup_run_001.log`, `cleanup_run_002.log`, etc.
- After each real edit batch: `python -m py_compile <file>` then startup check.

## Recommended commands

```bash
# Discover all endpoints
python cleanup_unused_functions.py --list-endpoints --src-root src

# Dry run by endpoint URLs
python cleanup_unused_functions.py \
    --endpoints /customer_job_list_app /customer_invoice_list_app \
    --src-root src --prune-routes --remove-unused-imports \
    --dry-run --no-entry-prompt

# Dry run by URL pattern
python cleanup_unused_functions.py \
    --endpoint-pattern ".*_app$" \
    --src-root src --prune-routes --remove-unused-imports \
    --dry-run --no-entry-prompt

# Real run
python cleanup_unused_functions.py \
    --endpoint-pattern ".*_app$" \
    --src-root src --prune-routes --remove-unused-imports \
    --no-entry-prompt

# Syntax check a single file
src/.venv/bin/python -m py_compile path/to/file.py

# Startup check
src/.venv/bin/python -u -c 'import api; print("IMPORT_OK")'
```

Adapt paths if the virtual env or entry point differs.

## Output contract — report after each iteration

For every iteration report:
1. **Pattern discovered** — what category of false positive/negative was found (with file + log line as evidence)
2. **Script rule changed** — what rule was added/modified in the cleanup script
3. **Verification result** — did startup pass? did dry-run produce fewer `[REVERT]`s or `[UNUSED-IMPORT]`s?
4. **Remaining blockers** — what still needs to be resolved before convergence

Keep reports concise and evidence-based. No speculation — cite file paths and log lines.

## End state

The extraction is complete when:
- the output directory is a fully working Flask app
- it serves only the target endpoints
- `import api` (or equivalent) succeeds cleanly
- no unreachable files remain
- no unused imports remain in kept files (except skipped cases above)
- the directory can be `git init`-ed and deployed independently

---

---
name: api-parity-test
description: Run g6-parity to verify that a cleaned or extracted Flask service returns identical status codes and JSON structure as the deployed server, by firing curl commands from a .sh file against both targets and diffing the results.
---

# API Parity Tester

Use this skill when the user wants to verify that a locally-running or recently extracted Flask service behaves identically to a deployed server, by comparing HTTP status codes and JSON response structure endpoint-by-endpoint.

Typical triggers:
- "Run parity tests against the cleaned service."
- "Check if the extracted endpoints match production."
- "Verify the local server returns the same responses as staging."
- "Something looks different — compare local vs deployed."

## What g6-parity does

It reads a .sh file of curl commands, fires each request against both a LOCAL and a REMOTE server, then compares HTTP status codes and JSON response structure. It does NOT compare exact values — only structure (same keys, same types, same nesting). Exit code 0 means all pass, 1 means failures.

## Inputs to collect first

Ask the user for:
1. **sh file path** — the curl script to run (e.g. `tests/endpoints.sh`)
2. **local URL** — base URL of the local server (e.g. `http://localhost:5000`)
3. **remote URL** — base URL of the deployed server (e.g. `https://api.prod.example.com`)
4. **sh-base** (optional) — if the sh file uses `$BASE_URL` or a hard-coded host, what value should be substituted
5. **mode** — shape comparison (default) or exact body match (`--exact`)?
6. **SSL** — should certificate errors be ignored for the local server? (`--ignore-ssl`)

If all context is already present, do not ask again.

## Writing the sh file (if absent)

If the user has no curl script, generate one for the endpoints being tested. Canonical format:

```bash
#!/usr/bin/env bash

curl -X GET  "$BASE_URL/your_endpoint" \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json"

curl -X POST "$BASE_URL/your_endpoint" \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"key": "value"}'
```

Rules:
- Use `$BASE_URL` for the host so `--sh-base` substitution works
- Use `$TOKEN` or `$API_KEY` for auth so the shell expands real credentials at runtime
- One curl per endpoint — no loops, no conditionals
- Multi-line commands joined with `\`
- Include all endpoints that were kept during extraction

## Running parity

```bash
g6-parity --sh tests/endpoints.sh \
           --local  http://localhost:5000 \
           --remote https://api.prod.example.com \
           --sh-base "$BASE_URL" \
           --ignore-ssl \
           --save-dir /tmp/parity-out
```

Always pass `--save-dir` when diagnosing failures — it dumps every raw response to disk.

## Interpreting results

**`[PASS]`** — status codes match and JSON shape is identical. No action needed.

**`[FAIL]` status mismatch** (e.g. `200 != 404`):
- local 404, remote 200 → endpoint missing from local service; was it removed during cleanup?
- local 500 → import or startup error in the local service; check logs
- 401/403 on either side → `$TOKEN` not set or wrong for that server

**`[FAIL]` shape mismatch** (same status, structure differs):
- `key missing in local` → field exists on remote but not local; likely removed during extraction
- `key missing in remote` → local has extra fields; usually harmless
- `type mismatch` → a field changed type between environments (e.g. `int` vs `str`)

**`[SKIP]`** — no URL found in curl line:
- `$BASE_URL` was not expanded; pass `--sh-base` with the literal value used in the sh file

## What to report after each run

For each `[FAIL]`:
1. **Endpoint** — method + path
2. **Failure type** — status mismatch or shape diff
3. **Evidence** — the exact diff lines from the output
4. **Likely cause** — one sentence

Stop and ask the user before modifying any application code based on parity failures. Parity failures are observations, not permission to change code.

## End state

Parity is complete when:
- exit code is `0`
- no `[FAIL]` lines in output
- no `[SKIP]` lines (or all skips are confirmed intentional)
