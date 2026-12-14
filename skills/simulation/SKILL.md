---
name: simulation
description: "Build a repeatable offline simulation, test environment, or event replay. Use to control state and reproduce behavior; connecting to a running application requires runtime integration."
---

# Simulation

Use the project's runner to build the smallest scenario that reproduces the behavior. Without a suitable runner, a short Python fixture may be enough; add a framework adapter only when a consuming tool requires it.

## Scenario contract

Define initial state, observations, allowed actions, event order, time units, and stop conditions. Make reset/step outputs explicit. Keep evaluator-only facts separate from observations available to the system under test. Translate application-specific events at the boundary and state which assumptions limit transfer to a running application.

Specify what resets between trials and what persists between sessions. Control the clock and random choices where possible. Use separate random streams for external events and system choices if consuming one could change the other.

## Replay checks

1. Record the scenario version, settings, and starting random state. Version the event schema and retain external inputs and action order; a seed alone can't reproduce nondeterministic external events.
2. Log enough to locate the first meaningful difference: simulation step, component, observation, action, and outcome. Use anonymous identifiers and bound trace size. Distinguish completion, time limit, crash, and missing records.
3. Replay twice from a clean start, with an unrelated trial between replays to expose leftover state. Change an input that should change the result. If exact replay is impossible, define a tolerance and identify what varies.

Return the runnable scenario with a replay command and expected versus observed output. Preserve a minimal failing trace. Mark steps not run and any live-application behavior left untested.

A cooldown based on wall time may expire at different simulation steps on replay. Supply a tick-based clock or record the external timing input, then verify the same action sequence from a clean reset.
