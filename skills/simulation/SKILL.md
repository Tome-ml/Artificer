---
name: simulation
description: "Build an offline simulation or event replay and check whether resets and restored snapshots reproduce the expected behavior."
---

# Simulation

Identify what the requested replay must reproduce.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Model only effects that could change the requested outcome. Use the project's runner or
a small fixture independent of host callbacks. Document approximations that limit transfer.

## What changes on each step?

Each state variable needs an owner and an initial value. Define the inputs and outputs of
reset and step, including allowed actions and stop conditions. Facts known only to the
evaluator must stay out of the simulated observations.

Define time units and event order within a tick, including how to handle late or repeated
events. An event may become observable long after it occurred. Apply delayed feedback to the
decision that produced it. Break equal-time ties explicitly. Avoid relying on container
iteration order. Check that changing the step size cannot silently reverse an event.

State what a rejected action can change. Suppose a cooldown permits an action at or after
the ready tick. An attempt just before that tick must leave it unchanged. Try twice at the
ready tick to check whether the first success starts the next cooldown immediately.

## What must a replay preserve?

Control the clock while retaining intentional randomness. Record external inputs and random
state alongside seeds. If a choice would otherwise change future external events, use separate
random streams.

Define what survives reset. A snapshot must capture everything needed to resume, including
the clock, pending events and random streams. Version snapshots and event records. Validate
a restore before replacing live state.

With user or project commit authority, review full working and staged diffs. Preserve user
edits. Commit each transition change locally with tests and docs before unrelated work.
Confirm each commit. Use imperative sentence case (72 Unicode code points maximum, no
prefix or terminal punctuation). Check the range in final verification.

During final verification reset before each trial. Repeat the trace around an unrelated
trial and vary one influential input as a control. Distinguish completion, timeout, crash
and missing telemetry.

Compare continuation after restore with uninterrupted execution. Try historical snapshots
and reject invalid versions without mutation. Compare backends on identical inputs against
independent references. Require exact decisions and event order. Set tolerances by precision
and units. Investigate drift and nonfinite values. Compare stochastic distributions over
independent trials.

Report expected and actual results with version, settings and replay command. Identify
unrun checks or the first divergence in a short anonymized trace. Label synthetic data.
Realism requires independent observations.
