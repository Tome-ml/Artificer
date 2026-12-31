---
name: benchmarking
description: "Compare quality or performance using new or supplied measurements. Estimate the size and uncertainty of the difference."
---

# Benchmarking

Silently isolate the comparison from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

What is the smallest difference that would justify a change? Choose a representative workload
and a credible baseline. Each measure needs a unit and denominator over a stated time window.
Specify which direction counts as improvement. With supplied results, identify missing controls
before interpreting a gap.

## Comparable runs

Confirm both implementations do equivalent work. Match inputs, information access, build
modes, budgets, concurrency and cache state. Record revisions, commands, seeds, hardware,
software versions and the backend actually used.

Vary run order across repetitions under explicit warmup and reset rules. If startup matters,
report it separately. Measure instrumentation overhead. For asynchronous work, use device
timers or synchronize at the timing boundaries.

State exactly what the timer covers. Inference may account for only part of end-to-end
latency. Give the sample count with the median and a measure of variation. Reserve tail
percentiles for samples large enough to support them. Express throughput as completed work
per unit time at the stated load.

Name the memory tool and distinguish peaks from cumulative totals. For a change in memory
use, give the baseline. Traced allocations alone cannot establish total process memory.
Report host RAM separately from device memory.

Account for every attempt without double counting. Distinguish completion from success and
show how failures and timeouts enter each denominator. Identify missing observations.
Timing only successful attempts cannot establish an overall speedup.

For agents, match the task revision, prompts, model settings, permissions and environment.
Compare a control without skills with an archived version and the candidate. Balance order
and isolate sessions. Count each usage receipt once. Keep cached and reasoning subsets
within their respective totals. Separate observed tool calls and repeat reads from missing
telemetry. Compare completion and regressions before cost. Review unnecessary edits against
the task. Diff size or token counts alone cannot establish savings.

## Interpreting a difference

Pair matched cases and estimate uncertainty across independent units, such as datasets or
training runs. Repeats from one session or checkpoint belong together. With few units, show
individual differences or a range. For intervals, state the method and level. When bootstrapping,
resample whole independent units to preserve dependence within each one.

Report raw values and absolute changes in consistent units. A rise from 8/10 to 9/10 adds
10 percentage points, a 12.5% increase relative to the baseline rate. Relative change is
undefined at a zero baseline. Check a calculation against the original observations.

Keep benchmark fixes independent of candidate changes so the baseline remains usable.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

Weigh the measured difference against the practical cost of changing systems. Retain
regressions and negative results. An inconclusive result leaves equivalence open. A favorable
run or shorter source code cannot establish a gain. Include the inputs needed to reproduce
the comparison and limit conclusions to the workloads tested.
