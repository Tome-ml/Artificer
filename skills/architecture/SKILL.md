---
name: architecture
description: "Decide which module owns state or behavior and define how callers depend on its public interface."
---

# Architecture

Identify the decision facing the caller before proposing a boundary.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Follow a real caller through failure and cleanup. Check exports against consumers, tests
and build targets for implicit guarantees such as borrowed lifetimes. If the owner can meet
the need through the existing contract, leave the boundary intact.

Split responsibilities that vary independently. Passing in time may remove an offline
simulator's SDK dependency. Put translation for multiple host operations on the host side
of the public core.

## Ownership and dependencies

Keep domain rules independent of platform code and optional dependencies. Expose only the
operations callers need. Storage details belong inside the module.

Trace configuration to its source and validate it on entry. Immutable settings can be shared.
Mutable state needs one owner from initialization through teardown. Which threads may update
it, and what survives reset or failure? When can readers see a complete update?
Check cancellation during initialization and callbacks that outlive their owner.
Contain partial failure so a retry cannot publish the same state twice.

Across languages, specify common inputs with units and defaults. Agree on ordering and error
behavior. Native bindings manage handle lifetimes and translate values and exceptions. The host
decides when to call the component and how to apply its result. Preserve independent reference
implementations used to check the shared rules.

In a hot loop, locate copies and blocking calls. Measure how often the loop crosses the boundary
and what that costs before introducing batching or shared buffers. Let tests substitute for
external effects at the narrowest existing boundary.

## Explain the choice

Require a current consumer for a new layer. Which caller selects implementations at runtime?
Prefer direct calls unless isolation or independent deployment justifies indirection.

With user or project commit authority, review full working and staged diffs. Preserve user
edits. Commit each migration locally with tests and docs before unrelated work.
Confirm each commit. Use imperative sentence case (72 Unicode code points maximum, no
prefix or terminal punctuation). Check the range in final verification.

Show an actual call and its failure path. Compare migration cost with leaving the contract
intact. Account for clients upgrading at different times and how to roll back persisted
changes. Identify checks that need a live host.
