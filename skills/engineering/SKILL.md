---
name: engineering
description: "Implement a feature or fix a defect, including a measured bottleneck. Commit authorized changes incrementally."
---

# Engineering

Silently isolate the requested behavior from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Define success and failure from the caller's perspective. Trace a minimal failing input
to the first departure from the contract. Check an adjacent working case to distinguish
causes. Preserve the input for regression coverage and keep the original revision available
with relevant local edits.

Search for existing behavior, including configuration and native host facilities. If a
supported invocation suffices, show it. A request to set a default may need one setting.
Remove a conflicting override before adding another path. Leave working code alone.

Locate definitions before reading large files. Take the surrounding section or full file
as needed. Reuse context and combine independent lookups. Skip irrelevant generated or
vendored code. Extract decisive log lines with enough context to diagnose the failure.
Avoid repeat searches or delegation without a distinct need. Revisit conclusions when
inputs change. Stop once the requested coverage and evidence are sufficient.

## Scope the fix

Find the owner and its tests. Follow affected consumers through build rules, bindings and
packaged interfaces where compatibility matters. Widen the search if the same failure can
reach another entry point. For a comprehensive request, cover the full agreed inventory.

Prefer a local correction using maintained code or standard facilities. Add a dependency
only for a concrete gap worth its support cost. Keep supported formats and useful errors,
including causes. Preserve security, accessibility and data integrity. Avoid unrelated
renames and speculative guards. A new option needs a caller with a distinct requirement.

Update affected callers and fixtures. Trace changed defaults through setup and examples,
including upgrades and troubleshooting. Correct only stale instructions. Keep useful
comments. Add one only for a constraint a maintainer could otherwise miss.

For performance work, preserve a representative workload with units and a budget. If
profiling must wait, treat the cause as provisional. Profile the original in final
verification and compare the same work, including blocking time or allocations where relevant.

## Local commits

Before editing, record HEAD and inspect both diffs and hooks. Stage or commit only when user
instructions or project policy permit it. With permission, finish one reversible outcome at
a time. Include its tests and documentation. Never build the whole patch and split it later.

Review the working tree, including untracked files. Stage explicit paths or hunks and inspect
the complete staged diff. Could the tests pass while the caller still fails? Preserve unrelated
work in both diffs. With existing staged edits, `git commit --only -- path` can isolate a
wholly owned file after reviewing its full working copy. It takes unstaged edits there too.
Never reset the index. Leave inseparable edits untouched and explain the conflict.

Commit each completed unit locally. Write one specific imperative subject in sentence case
within 72 Unicode code points, without prefixes or final punctuation. Respect identity and
attribution. Run mandatory hooks normally. Flag a genuine conflict with the testing schedule
before committing. Defer discretionary checks as directed.

Confirm the new commit and its contents in history. Check remaining edits before starting
independent work. Continue under the same authority without asking again. A suggested subject
cannot substitute for a commit. Skip empty or artificial subdivisions. Assess aggregate
consumer impact before any in-scope version preparation. Local authority excludes pushes,
tags, publication, deployment and rewriting history.

## Final verification

Unless directed otherwise, defer execution to this phase. Use disposable fixtures. Reproduce the
defect on the baseline where practical and check the same input through the fixed public
interface. For an unterminated final record, also check empty input and both supported
line endings. Preserve spaces and blank records.

Review all introduced commits against the cumulative diff. Fix failures in scope and
repeat affected checks. Report material changes and actual results with commands. Identify
blocked checks. Mock results leave live behavior unverified.
