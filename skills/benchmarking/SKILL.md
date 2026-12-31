---
name: benchmarking
description: "Compare quality or performance using new or supplied measurements. Estimate the size and uncertainty of the difference."
---

# Benchmarking

Identify the decision the comparison must support.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Define a useful difference and its direction. Give units, observation window and denominator.
Choose a representative workload and credible baseline. Identify missing controls in supplied
results.

## Comparable runs

Match work, inputs, information, build modes, budgets, concurrency and cache state.
Record revisions, commands, seeds, hardware, software and actual backend.

Balance run order across repetitions. Define warmup, reset and timing boundaries. Separate
startup and inference from end-to-end cost where relevant. Measure instrumentation overhead.
Use device timers or synchronize asynchronous work.

Give sample count, median and variability. Reserve tail estimates for adequate samples.
Report throughput at the stated load. Count every attempt once. Show how missing results,
failures and timeouts affect denominators. Successful attempts alone cannot establish speedup.

For memory, identify tool and baseline. Separate peaks from cumulative allocations and
host RAM from device memory. Traced allocations cannot establish total process memory.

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

With user or project commit authority, review full working and staged diffs. Preserve user
edits. Commit each benchmark change locally with tests and docs before unrelated work.
Confirm each commit. Use imperative sentence case (72 Unicode code points maximum, no
prefix or terminal punctuation). Check the range in final verification.

Weigh the measured difference against the practical cost of changing systems. Retain
regressions and negative results. An inconclusive result leaves equivalence open. A favorable
run or shorter source code cannot establish a gain. Include the inputs needed to reproduce
the comparison and limit conclusions to the workloads tested.
