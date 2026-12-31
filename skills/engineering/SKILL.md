---
name: engineering
description: "Implement a feature or fix a defect, including a measured bottleneck. Commit authorized changes incrementally."
---

# Engineering

Describe the change from the caller's perspective. What should happen on success or failure?
Which behavior must stay compatible? Read the project instructions and nearby code with its
tests. Follow the build rules to find consumers you might miss in a source search, including
packaged clients and bindings for other languages.

## Scope the work

Check the working tree and index before editing. Trace the change to the instructions a user
or contributor follows. Check for affected defaults and examples as well as setup, upgrade
and troubleshooting steps. Correct the implementation if it violates a supported contract.
Update affected documentation with the change. Leave accurate material alone.

Choose the smallest fix that handles the expected failures. Set provisional boundaries
around independently reversible outcomes. Revise them as coupling becomes clear. Keep an
API change with required callers, regression coverage and docs. Separate an unrelated cleanup
or release preparation. File counts tell you little about whether two changes belong together.

## Implementation

For a defect, trace a minimal input to the first point where the result goes wrong. That input
becomes the regression case. Preserve useful errors and stack traces. For comparison, keep
the original revision accessible with any relevant local changes, using a disposable copy
if necessary.

Fix the cause in the code that owns the behavior. Extend the existing implementation where
practical. A new dependency needs a concrete use that available libraries cannot reasonably
support. Update affected callers along with their fixtures and documentation. When removing
obsolete code, preserve existing checks and public contracts unless the request authorizes
a change.

For performance work, define a representative workload and a budget with units. Treat a
suspected bottleneck as a hypothesis. If profiling must wait, save the unchanged baseline and
its inputs. Profile that version in final verification before relying on the diagnosis.
Compare the same workload after the change. Include costs such as allocations or time blocked
on I/O when they affect the caller's latency.

## Local commits

Record HEAD and inspect hooks before editing. Only stage or commit when user instructions
or applicable project policy permit it. With permission, finish one reversible outcome at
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

Unless instructed otherwise, defer execution to final verification. Use disposable fixtures
to protect persistent data. When practical, demonstrate the failure on the original and run
the same case against the fix. Exercise the public interface beyond the reported case. For
a reader that drops an unterminated last record, check empty input and supported line endings.
Make sure spaces and blank records survive.

Correct any failures within scope and repeat affected checks. The caller needs to know what
changed and how to reproduce it. Give the command with its actual result. If a prerequisite
is missing, say what remains unverified. A mock cannot establish how a live host behaves.
