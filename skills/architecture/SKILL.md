---
name: architecture
description: "Decide which module owns state or behavior and define how callers depend on its public interface."
---

# Architecture

Trace a real request from entry point to result, including what happens on failure and who
cleans up. Compare the public exports with the way downstream clients use them. Tests and
build targets can reveal dependencies that callers take for granted, such as a particular
source of configuration or a guarantee about how long a value stays valid.

Extend the current module if its owner can meet the requirement through the existing contract.
Split off a responsibility when it needs to vary independently. If an offline simulator imports
an engine SDK just to read the clock, passing in the time may be enough. When several host
operations need translation, put them in an adapter that depends on the public core.

## Ownership and dependencies

Keep domain rules independent of platform code and optional dependencies. Expose only the
operations callers need. Storage details belong inside the module.

Trace configuration to its source and validate it on entry. Immutable settings can be shared.
Mutable state needs one owner from initialization through teardown. Which threads may update
it, and what survives reset or failure? Make the lifetime of borrowed data explicit.

Across languages, specify common inputs with units and defaults. Agree on ordering and error
behavior. Native bindings manage handle lifetimes and translate values and exceptions. The host
decides when to call the component and how to apply its result. Preserve independent reference
implementations used to check the shared rules.

In a hot loop, locate copies and blocking calls. Measure how often the loop crosses the boundary
and what that costs before introducing batching or shared buffers. Let tests substitute for
external effects at the narrowest existing boundary.

## Explain the choice

A new layer needs a current consumer. For a factory or registry, which caller must choose
among implementations? Before introducing a framework such as an event bus or plugin system,
explain why direct calls would fail. Apply the same test to a new package or service.

Show a caller using the proposed interface, including how it receives errors. If dependencies
change, explain the impact on existing clients and any migration they need. Which checks can
run in isolation and which require the host?
