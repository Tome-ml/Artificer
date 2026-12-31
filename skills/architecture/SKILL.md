---
name: architecture
description: "Decide which module owns state or behavior and define how callers depend on its public interface."
---

# Architecture

Silently isolate the boundary decision from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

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

For an authorized implementation, keep a contract migration with its required callers.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

Show an actual call and its failure path. Compare migration cost with leaving the contract
intact. Account for clients upgrading at different times and how to roll back persisted
changes. Identify checks that need a live host.
