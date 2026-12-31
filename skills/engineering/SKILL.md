---
name: engineering
description: "Implement a feature or fix a defect, including a measured bottleneck. Organize authorized local commits by purpose."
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

Only stage and commit with permission. Inspect both diffs before each commit. Select explicit
paths or hunks. If the user already staged work, isolate your changes, for example with
`git commit --only` on wholly owned paths after reviewing the full working copies.
This records every edit to the selected paths, including any unstaged changes.
Never reset the user's index. Leave inseparable edits uncommitted and identify the conflict.

Review the proposed patch independently. Could the tests pass while the caller still fails?
Can someone revert it without losing an independent fix? Read the staged diff and exclude
unrelated work. Write one specific imperative subject in sentence case within 72 Unicode
code points. Omit prefixes and final punctuation. Respect identity and attribution. Resolve
hook failures without bypassing hooks. Inspect the result and remaining changes.

Assess the combined impact since publication under the project's release policy. Prepare
any warranted version and user notes within scope. Keep consequential compatibility choices
with the maintainer. Check automation before any remote action. A local commit grants no
permission to push or publish.

## Final verification

Unless instructed otherwise, defer execution to final verification. Use disposable fixtures
to protect persistent data. When practical, demonstrate the failure on the original and run
the same case against the fix. Exercise the public interface beyond the reported case. For
a reader that drops an unterminated last record, check empty input and supported line endings.
Make sure spaces and blank records survive.

Correct any failures within scope and repeat affected checks. The caller needs to know what
changed and how to reproduce it. Give the command with its actual result. If a prerequisite
is missing, say what remains unverified. A mock cannot establish how a live host behaves.
