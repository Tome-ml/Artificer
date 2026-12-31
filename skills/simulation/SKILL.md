---
name: simulation
description: "Build an offline simulation or event replay and check whether resets and restored snapshots reproduce the expected behavior."
---

# Simulation

Silently isolate the replay requirements from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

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

Keep a state change with its format migration and replay cases.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

During final verification, run the same trace twice with an unrelated trial in between.
Reset before every trial. As a separate check, change one input that should affect the
result. Distinguish completion, timeout, crash and missing records.

Where snapshots are supported, compare the next transitions after restore with an uninterrupted
run. Include historical snapshots and invalid versions. A failed restore must preserve the
previous state.

Compare runtimes on identical inputs and retain independent reference implementations.
Discrete decisions and event order should agree exactly. Numerical tolerances depend on the
model's precision and units. Check accumulated drift and nonfinite values on long runs.
A small error that flips a discrete decision needs investigation. For stochastic claims,
compare distributions across trials.

Include the scenario version and settings with the replay command. Report expected and
observed outcomes, noting unrun checks. If results differ, show the first divergence in a
short anonymized trace. A repeatable replay still needs independent observations to establish
how well it represents real behavior. Label synthetic data and explain which assumptions
limit transfer.
