---
name: simplification
description: "Remove unnecessary complexity or dependencies from an implementation or repository while preserving behavior."
---

# Simplification

Establish what callers rely on before deleting anything. Check tests against the public
contract, including ordering and side effects. Account for failures and saved formats.
For a focused cleanup, trace one path through its consumers. For a repository-wide pass,
inventory maintained modules, entry points, build modes and dependencies. Keep changes
small enough to check independently.

## What can go

A branch or option is dead only if no supported path reaches it. Look beyond direct calls
before removing a dependency. Dynamic imports and registration can hide uses, especially
in build scripts or on optional platforms. Public names may have external callers. Remove
stale documentation along with the behavior it described.

When instructions repeat, keep the complete procedure near its owner and link to it.
Check standalone distributions before removing context a reader would otherwise lose.

Inline a pass-through function if it adds no meaning. Keep it when it preserves an API,
translates errors, isolates a dependency or provides an extension point in use.

Simplify repeated conditions without compressing the normal path into a dense expression.
A guard is redundant only if an earlier check guarantees the same invariant on every path.
Preserve validation at trust boundaries and keep useful diagnostics.

Trace a value from input to use. Keeping it in one representation can eliminate conversions
and temporary allocations. Check ownership before dropping a copy. It may protect a snapshot
from later mutation.

Combine fragments that implement one rule and change together. Duplication can be clearer
when sharing would add branches or couple unrelated decisions. Preserve independent reference
implementations and experimental controls even when their outputs match.

Review whether the new path is easier to follow, regardless of line count. Remove leftovers
and keep existing assertions. During final verification, compare representative outputs and
failures with the original. Explain any uncertain cases left in place. Claim a performance
gain only after measuring both versions under comparable conditions.
