---
name: simplification
description: "Remove unnecessary complexity or dependencies from an implementation or repository while preserving behavior."
---

# Simplification

Identify the maintenance problem and what must stay compatible.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Leave a direct implementation alone. Repeated cleanup should produce no diff. Check the
contract for ordering, side effects, saved formats and errors. Trace affected consumers.
For a full review include every maintained module, entry point, build mode and dependency.

## What can go

Before retiring a branch or dependency check dynamic imports, registration, persisted
settings, optional platforms and external callers. Compare native facilities on real
inputs. Keep a library when removal would recreate its parser or lose platform support.
Remove obsolete documentation and build entries with the behavior they describe.

Compare repeated explanations by the task they support. Keep one complete procedure at
its owner. Merge unique steps and recovery advice before retiring a redundant guide.
Repair incoming links. Check what standalone readers receive and preserve required notices.
Stop when further cuts would cost readers a working command or a necessary qualification.

Inline a pass-through function if it adds no meaning. Keep it when it preserves an API,
translates errors, isolates a dependency or provides an extension point in use. Collapse
factories with no selection or lifetime role. Avoid trading one branch for a registry.

Simplify repeated conditions without compressing the normal path into a dense expression.
A guard is redundant only if an earlier check guarantees the same invariant on every path.
Preserve validation at trust boundaries and keep useful diagnostics.

Trace a value from input to use. Keeping it in one representation can eliminate conversions
and temporary allocations. Check ownership before dropping a copy. It may protect a snapshot
from later mutation.

Combine fragments that implement one rule and change together. Duplication can be clearer
when sharing would add branches or couple unrelated decisions. Preserve independent reference
implementations and experimental controls even when their outputs match.

Skip empty commits and incidental release edits. A cleanup without consumer impact
ordinarily leaves the version alone. Check whether it changes the distribution.

With user or trusted standing commit authority, review both full diffs. Preserve user
edits. Commit each independent cleanup locally with tests and docs before unrelated work.
Confirm each commit. Use imperative sentence case (72 Unicode code points maximum, no
prefix or terminal punctuation). Check the range in final verification.

Review whether the new path is easier to follow, regardless of line count. Remove leftovers
and keep existing assertions. During final verification, compare representative outputs and
failures with the original. Explain any uncertain cases left in place. Claim a performance
gain only after measuring both versions under comparable conditions.
