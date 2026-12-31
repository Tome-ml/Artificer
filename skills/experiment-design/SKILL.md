---
name: experiment-design
description: "Design a study before examining outcomes. Specify how to test a prediction and what evidence would change the decision."
---

# Experiment design

Silently isolate the study decision from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Predict the size of a change for a defined population or workload. What observation would
count against the hypothesis? Narrow the question if the available sample or budget cannot
answer it.

## What would count as a useful effect?

Choose one primary outcome with units and a denominator. Over what observation window would
a change count as improvement, and in which direction? Set the smallest useful effect and the
cost or failure rate that would outweigh it. State the decision rule in advance, including
which results would leave the prediction unresolved.

Compare with current practice and a credible simpler alternative. To isolate a mechanism,
remove it in an ablation while holding other inputs and budgets fixed. Identify likely
confounders and choose the simplest controls that distinguish their effects.

## Which observations are independent?

Define the sampling frame and eligibility rules, including exclusions. Identify the unit
assigned to each condition and any dependence among observations. For paired comparisons,
match comparable cases. Use random assignment or balance run order as appropriate, recording
what resets between runs and what carries over. Human studies require consent. Collect only
the data the study needs.

Choose a split that matches the claim. For instance, estimating performance on new participants
requires keeping their data out of development. Use time or scenario boundaries where those
define the unseen cases. Count independent training runs separately from episodes evaluated
on one checkpoint.

With four maps and a budget of eight planner executions, run each of two planners once per
map under the same search budget. Let each planner go first on two maps and reset between
runs. The four paired maps can expose feasibility problems but tell you little about other maps.

## Before collecting results

Use expected variation among independent units to estimate what effect the available sample
can detect. If unknown, pilot first. A fixed budget may support only a feasibility claim.
Use the simplest design that separates competing causes. Specify when to stop, including
how interim looks affect inference. Never extend sampling just to obtain a favorable result.

If maintaining a protocol, keep each amendment with affected checks.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

Define retries and handling of missing data and timeouts. Account for pairing and clustering.
Record versions, assignments, seeds, input provenance, steps and observation fields. Freeze
confirmatory choices before inspecting results. Retain null and adverse findings. Date
deviations and label later analyses exploratory until tested on fresh evidence.
