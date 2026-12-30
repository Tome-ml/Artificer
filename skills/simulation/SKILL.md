---
name: simulation
description: "Build an offline simulation or event replay and check whether resets and restored snapshots reproduce the expected behavior."
---

# Simulation

The scenario should run without live host callbacks. Use the project's runner or a small
fixture. A framework adapter needs a real consumer.

## What changes on each step?

Each state variable needs an owner and an initial value. Define the inputs and outputs of
reset and step, including allowed actions and stop conditions. Facts known only to the
evaluator must stay out of the simulated observations.

Define time units and event order within a tick, including how to handle late or repeated
events. An event may become observable long after it occurred. Apply delayed feedback to the
decision that produced it.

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

During final verification, run the same trace twice with an unrelated trial in between.
Reset before every trial. As a separate check, change one input that should affect the
result. Distinguish completion, timeout, crash and missing records.

Where snapshots are supported, compare the next transitions after restore with an uninterrupted
run. Include historical snapshots and invalid versions. A failed restore must preserve the
previous state.

Compare runtimes on identical inputs and retain independent reference implementations.
Discrete decisions and event order should agree exactly. Numerical tolerances depend on the
model's precision and units. For stochastic claims, compare distributions across trials.

Include the scenario version and settings with the replay command. Report expected and
observed outcomes, noting unrun checks. If results differ, show the first divergence in a
short anonymized trace. A repeatable replay still needs independent observations to establish
how well it represents real behavior. Label synthetic data and explain which assumptions
limit transfer.
