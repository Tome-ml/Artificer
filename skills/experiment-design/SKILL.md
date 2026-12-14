---
name: experiment-design
description: "Design a test before collecting results, including its controls, sampling, and decision rule. Use for an unrun study; analyzing completed measurements belongs to benchmarking."
---

# Experiment design

Write a prediction the test could reject. Identify the change, baseline, and outcome relevant to the decision. If the available observations or resources can't answer the question, narrow it.

Settle these decisions before running the study:

- Use the simplest credible baseline. Disable or replace one mechanism while preserving inputs, budget, and other behavior. Name an alternative explanation and a control that could expose it.
- Define what contributes a separate observation, such as a participant or training run. Match comparable cases, randomize assignments or vary order as appropriate, and specify resets and state carried between trials. Prevent one trial from contaminating another.
- Choose a primary measure with units and a denominator. Set the smallest useful effect and a cost or failure rate that could outweigh it. Define timeouts and exclusions; distinguish missing observations from confirmed failures.
- Justify the number of independent units and when to stop. If variability is unknown, use a pilot to estimate it. For learned policies, repeat training as well as evaluation: many episodes from one checkpoint do not measure training variability.
- Budget wall time, RAM, and device memory. Explain how to compare results and express uncertainty. Reserve unfamiliar settings before claiming generalization. Name outcomes that would weaken the prediction or leave it unresolved.

Record the primary comparison before execution; label later comparisons exploratory. Keep tuning separate from the final test. For human studies, obtain consent and collect only necessary data.

Provide runnable steps, recorded fields, and a decision rule. Mark assumptions and proposed thresholds, including missing details that could change the design. Even a feasible pilot needs further evidence to confirm the prediction.

When comparing two path planners on four maps under the same search budget, pair runs by map and vary planner order. Eight executions can expose feasibility problems; they can't establish performance across a broad population of maps.
